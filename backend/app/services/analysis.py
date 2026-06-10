from __future__ import annotations

from pathlib import Path

from app.schemas.geo import AnalysisRequest, AnalysisResponse, DataQuality, PriorityArea
from app.services.datasets import scan_datasets
from app.services.raster_analysis import analyze_green_coverage_from_rasters
from app.services.trees import average_absorption_rate, recommend_trees


def _clamp_score(value: float) -> int:
    return max(0, min(100, round(value)))


def _polygon_complexity(request: AnalysisRequest) -> int:
    raw = str(request.geometry.coordinates)
    return max(1, min(40, raw.count("[") // 2))


def _derive_scores(dataset_count: int, raster_count: int, vector_count: int, complexity: int) -> tuple[int, int, DataQuality]:
    if dataset_count == 0:
        return 38, 76, "demo"
    green = _clamp_score(42 + min(raster_count, 6) * 6 + min(vector_count, 5) * 2 - complexity * 0.4)
    heat = _clamp_score(86 - green * 0.45 + min(dataset_count, 12) * 1.2)
    quality: DataQuality = "local" if raster_count > 0 else "derived"
    return green, heat, quality


def analyze_area(request: AnalysisRequest, data_roots: list[Path]) -> AnalysisResponse:
    datasets = scan_datasets(data_roots)
    raster_count = sum(1 for item in datasets if item.format == "GeoTIFF")
    vector_count = sum(1 for item in datasets if item.format in {"Shapefile", "GeoJSON", "CSV"})
    raster_green = analyze_green_coverage_from_rasters(request, data_roots)
    if raster_green:
        green_score = raster_green.green_coverage_score
        green_percent = raster_green.green_coverage_percent
        quality = raster_green.data_quality
        analysis_method = raster_green.analysis_method
        used_datasets = raster_green.used_datasets
        heat_score = _clamp_score(92 - green_score * 0.55 + min(vector_count, 5) * 2)
    else:
        green_score, heat_score, quality = _derive_scores(len(datasets), raster_count, vector_count, _polygon_complexity(request))
        green_percent = round(green_score * 0.86, 1)
        analysis_method = "MVP derived score from local dataset inventory; no overlapping readable raster pixels were found"
        used_datasets = []
    base_tree_count = 1000
    carbon = round(base_tree_count * average_absorption_rate(), 1)

    priority = "High" if heat_score >= 70 or green_score < 45 else "Medium" if heat_score >= 45 else "Low"
    priority_areas = [
        PriorityArea(
            id="uhi-01",
            label="Heat exposed blocks",
            priority=priority,
            reason="Prioritize open paved areas and corridors with low canopy continuity.",
        ),
        PriorityArea(
            id="canopy-01",
            label="Canopy gap zones",
            priority="High" if green_score < 50 else "Medium",
            reason="Green coverage is below the target level for climate-resilient urban districts.",
        ),
    ]

    return AnalysisResponse(
        green_coverage_percent=green_percent,
        green_coverage_score=green_score,
        urban_heat_score=heat_score,
        carbon_potential_kg_co2_per_year=carbon,
        priority_areas=priority_areas,
        recommended_trees=recommend_trees(),
        data_quality=quality,
        analysis_method=analysis_method,
        used_datasets=used_datasets,
        summary=f"Detected {len(datasets)} local GIS datasets. Green score {green_score}/100 and heat score {heat_score}/100 were produced with {quality} analysis.",
    )
