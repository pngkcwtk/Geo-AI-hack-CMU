from fastapi import APIRouter, Response

from app.core.config import get_settings
from app.schemas.geo import AnalysisRequest, SimulationRequest
from app.services.analysis import analyze_area
from app.services.datasets import scan_datasets
from app.services.simulations import run_simulation
from app.services.trees import recommend_trees

router = APIRouter()


@router.get("/datasets")
def datasets():
    return {"datasets": scan_datasets(get_settings().data_paths)}


@router.post("/analysis")
def analysis(payload: AnalysisRequest):
    return analyze_area(payload, get_settings().data_paths)


@router.get("/recommendations/trees")
def tree_recommendations():
    return {"trees": recommend_trees(), "data_quality": "derived"}


@router.post("/simulations")
def simulations(payload: SimulationRequest):
    return run_simulation(payload)


@router.get("/tiles/{layer}/{z}/{x}/{y}")
def tiles(layer: str, z: int, x: int, y: int):
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="256" height="256">
<rect width="256" height="256" fill="#0b1220"/>
<circle cx="{(x * 37) % 256}" cy="{(y * 53) % 256}" r="{24 + z % 18}" fill="#22c55e" fill-opacity="0.35"/>
<text x="18" y="238" fill="#9ca3af" font-size="18">{layer}</text>
</svg>"""
    return Response(content=svg, media_type="image/svg+xml")
