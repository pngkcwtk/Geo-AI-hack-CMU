from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from rasterio.errors import RasterioIOError
from rasterio.mask import mask
from rasterio.warp import transform_geom
from shapely.geometry import box, shape

from app.schemas.geo import AnalysisRequest, DataQuality
from app.services.datasets import FORMAT_BY_SUFFIX


@dataclass(frozen=True)
class RasterGreenResult:
    green_coverage_percent: float
    green_coverage_score: int
    data_quality: DataQuality
    analysis_method: str
    used_datasets: list[str]


def _clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))


def _iter_geotiffs(roots: list[Path]) -> list[Path]:
    paths: list[Path] = []
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        files = root.rglob("*") if root.is_dir() else [root]
        for path in files:
            if not path.is_file() or FORMAT_BY_SUFFIX.get(path.suffix.lower()) != "GeoTIFF":
                continue
            resolved = path.resolve()
            if resolved not in seen:
                seen.add(resolved)
                paths.append(path)
    return paths


def _geometry_mapping(request: AnalysisRequest) -> dict[str, Any]:
    return {"type": request.geometry.type, "coordinates": request.geometry.coordinates}


def _geometry_for_raster(src: rasterio.io.DatasetReader, geometry: dict[str, Any]) -> dict[str, Any]:
    if src.crs and src.crs.to_epsg() != 4326:
        return transform_geom("EPSG:4326", src.crs, geometry)
    return geometry


def _has_overlap(src: rasterio.io.DatasetReader, geometry: dict[str, Any]) -> bool:
    raster_bounds = box(*src.bounds)
    return raster_bounds.intersects(shape(geometry))


def _ndvi_from_masked(data: np.ma.MaskedArray) -> tuple[float, str] | None:
    if data.shape[0] < 2:
        return None
    red_band = 3 if data.shape[0] >= 4 else 1
    nir_band = 4 if data.shape[0] >= 4 else 2
    red = data[red_band - 1].astype("float32")
    nir = data[nir_band - 1].astype("float32")
    denominator = nir + red
    valid = (~np.ma.getmaskarray(red)) & (~np.ma.getmaskarray(nir)) & (np.abs(denominator) > 0.0001)
    if not np.any(valid):
        return None
    ndvi = (nir - red) / denominator
    green = np.asarray((ndvi > 0.3) & valid)
    percent = float(green.sum() / valid.sum() * 100)
    return percent, f"NDVI from raster bands red={red_band}, nir={nir_band}, threshold=0.30"


def _visible_green_proxy(data: np.ma.MaskedArray) -> tuple[float, str] | None:
    if data.shape[0] < 3:
        return None
    red = data[0].astype("float32")
    green = data[1].astype("float32")
    blue = data[2].astype("float32")
    valid = (~np.ma.getmaskarray(red)) & (~np.ma.getmaskarray(green)) & (~np.ma.getmaskarray(blue))
    if not np.any(valid):
        return None
    vegetation = np.asarray((green > red * 1.05) & (green > blue * 1.05) & valid)
    percent = float(vegetation.sum() / valid.sum() * 100)
    return percent, "Visible green pixel proxy from RGB bands; no NIR band was confirmed"


def analyze_green_coverage_from_rasters(request: AnalysisRequest, data_roots: list[Path]) -> RasterGreenResult | None:
    geometry = _geometry_mapping(request)
    measurements: list[tuple[float, DataQuality, str, str]] = []

    for path in _iter_geotiffs(data_roots):
        try:
            with rasterio.open(path) as src:
                raster_geometry = _geometry_for_raster(src, geometry)
                if not _has_overlap(src, raster_geometry):
                    continue
                indexes = list(range(1, min(src.count, 4) + 1))
                clipped, _ = mask(src, [raster_geometry], crop=True, indexes=indexes, filled=False)
                data = np.ma.masked_invalid(clipped)
                ndvi_result = _ndvi_from_masked(data)
                if ndvi_result:
                    percent, method = ndvi_result
                    measurements.append((percent, "local-real", method, str(path)))
                    continue
                proxy_result = _visible_green_proxy(data)
                if proxy_result:
                    percent, method = proxy_result
                    measurements.append((percent, "local-derived", method, str(path)))
        except (RasterioIOError, ValueError, OSError):
            continue

    if not measurements:
        return None

    real_measurements = [item for item in measurements if item[1] == "local-real"]
    selected = real_measurements or measurements
    percent = round(float(sum(item[0] for item in selected) / len(selected)), 1)
    quality: DataQuality = "local-real" if real_measurements else "local-derived"
    methods = sorted({item[2] for item in selected})
    used_datasets = [item[3] for item in selected]
    return RasterGreenResult(
        green_coverage_percent=percent,
        green_coverage_score=_clamp_score(percent),
        data_quality=quality,
        analysis_method="; ".join(methods),
        used_datasets=used_datasets,
    )
