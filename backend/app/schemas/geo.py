from typing import Any, Literal
from pydantic import BaseModel, Field, field_validator


DataQuality = Literal["local-real", "local", "local-derived", "derived", "demo"]


class DatasetInfo(BaseModel):
    id: str
    name: str
    path: str
    format: Literal["GeoTIFF", "Shapefile", "GeoJSON", "CSV"]
    size_mb: float
    role: str
    data_quality: DataQuality = "local"


class FeatureGeometry(BaseModel):
    type: Literal["Polygon", "MultiPolygon"]
    coordinates: list[Any]


class AnalysisRequest(BaseModel):
    geometry: FeatureGeometry

    @field_validator("geometry")
    @classmethod
    def require_coordinates(cls, value: FeatureGeometry) -> FeatureGeometry:
        if not value.coordinates:
            raise ValueError("geometry.coordinates is required")
        return value


class PriorityArea(BaseModel):
    id: str
    label: str
    priority: Literal["High", "Medium", "Low"]
    reason: str


class TreeRecommendation(BaseModel):
    species: str
    thai_name: str
    suitability: int = Field(ge=0, le=100)
    reasoning: str
    co2_absorption_kg_per_year: float
    heat_resilience: str


class AnalysisResponse(BaseModel):
    green_coverage_percent: float
    green_coverage_score: int = Field(ge=0, le=100)
    urban_heat_score: int = Field(ge=0, le=100)
    carbon_potential_kg_co2_per_year: float
    priority_areas: list[PriorityArea]
    recommended_trees: list[TreeRecommendation]
    data_quality: DataQuality
    analysis_method: str
    used_datasets: list[str] = Field(default_factory=list)
    summary: str


class SimulationRequest(AnalysisRequest):
    tree_count: int = Field(default=1000, ge=0, le=100000)


class ScenarioResult(BaseModel):
    scenario: str
    tree_count: int
    green_coverage_increase_percent: float
    carbon_absorption_kg_co2_per_year: float
    urban_heat_reduction_score: float
    recommendation: str


class SimulationResponse(BaseModel):
    scenarios: list[ScenarioResult]
    data_quality: DataQuality
