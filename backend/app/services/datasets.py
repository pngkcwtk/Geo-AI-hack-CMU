from __future__ import annotations

from hashlib import sha1
from pathlib import Path

from app.schemas.geo import DatasetInfo


FORMAT_BY_SUFFIX = {
    ".tif": "GeoTIFF",
    ".tiff": "GeoTIFF",
    ".shp": "Shapefile",
    ".geojson": "GeoJSON",
    ".json": "GeoJSON",
    ".csv": "CSV",
}


def infer_role(path: Path) -> str:
    text = path.as_posix().lower()
    if "burn" in text or "heat" in text:
        return "heat-risk"
    if "rubber" in text or "tree" in text:
        return "canopy-reference"
    if "agriculture" in text or "sentinel" in text or "s2" in text:
        return "vegetation-analysis"
    return "planning-context"


def scan_datasets(roots: list[Path]) -> list[DatasetInfo]:
    datasets: list[DatasetInfo] = []
    seen: set[Path] = set()
    for root in roots:
        if not root.exists():
            continue
        files = root.rglob("*") if root.is_dir() else [root]
        for path in files:
            if not path.is_file():
                continue
            suffix = path.suffix.lower()
            if suffix not in FORMAT_BY_SUFFIX:
                continue
            resolved = path.resolve()
            if resolved in seen:
                continue
            seen.add(resolved)
            digest = sha1(str(resolved).encode("utf-8")).hexdigest()[:12]
            datasets.append(
                DatasetInfo(
                    id=digest,
                    name=path.stem,
                    path=str(path),
                    format=FORMAT_BY_SUFFIX[suffix],  # type: ignore[arg-type]
                    size_mb=round(path.stat().st_size / (1024 * 1024), 2),
                    role=infer_role(path),
                )
            )
    return sorted(datasets, key=lambda item: (item.role, item.name))
