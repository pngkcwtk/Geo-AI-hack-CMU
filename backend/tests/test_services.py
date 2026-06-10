from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

from app.schemas.geo import AnalysisRequest, FeatureGeometry, SimulationRequest
from app.services.analysis import analyze_area
from app.services.datasets import scan_datasets
from app.services.simulations import run_simulation


def polygon():
    return FeatureGeometry(
        type="Polygon",
        coordinates=[[[98.9, 18.7], [99.0, 18.7], [99.0, 18.8], [98.9, 18.8], [98.9, 18.7]]],
    )


def test_scan_datasets_without_hardcoded_filenames(tmp_path: Path):
    (tmp_path / "city-canopy.tif").write_bytes(b"raster")
    (tmp_path / "zones.shp").write_bytes(b"shape")

    datasets = scan_datasets([tmp_path])

    assert {item.format for item in datasets} == {"GeoTIFF", "Shapefile"}
    assert all(item.id for item in datasets)


def test_analysis_scores_are_bounded(tmp_path: Path):
    (tmp_path / "sentinel-green.tif").write_bytes(b"raster")
    request = AnalysisRequest(geometry=polygon())

    result = analyze_area(request, [tmp_path])

    assert 0 <= result.green_coverage_score <= 100
    assert 0 <= result.urban_heat_score <= 100
    assert result.data_quality in {"local", "local-real", "local-derived"}
    assert result.recommended_trees


def test_analysis_uses_overlapping_geotiff_pixels_for_green_coverage(tmp_path: Path):
    raster_path = tmp_path / "two-band-vegetation.tif"
    red = np.array(
        [
            [20, 20, 80, 80],
            [20, 20, 80, 80],
            [80, 80, 80, 80],
            [80, 80, 80, 80],
        ],
        dtype=np.float32,
    )
    nir = np.array(
        [
            [90, 90, 70, 70],
            [90, 90, 70, 70],
            [70, 70, 70, 70],
            [70, 70, 70, 70],
        ],
        dtype=np.float32,
    )
    with rasterio.open(
        raster_path,
        "w",
        driver="GTiff",
        height=4,
        width=4,
        count=2,
        dtype="float32",
        crs="EPSG:4326",
        transform=from_origin(98.9, 18.8, 0.025, 0.025),
    ) as dataset:
        dataset.write(red, 1)
        dataset.write(nir, 2)

    result = analyze_area(AnalysisRequest(geometry=polygon()), [tmp_path])

    assert result.data_quality == "local-real"
    assert result.green_coverage_percent == 25.0
    assert result.green_coverage_score == 25


def test_analysis_falls_back_to_demo_without_data(tmp_path: Path):
    request = AnalysisRequest(geometry=polygon())

    result = analyze_area(request, [tmp_path / "missing"])

    assert result.data_quality == "demo"
    assert result.green_coverage_score == 38


def test_simulation_returns_required_scenarios():
    result = run_simulation(SimulationRequest(geometry=polygon(), tree_count=500))

    assert [scenario.tree_count for scenario in result.scenarios] == [0, 500, 1000, 5000]
    assert result.scenarios[-1].carbon_absorption_kg_co2_per_year > result.scenarios[1].carbon_absorption_kg_co2_per_year
