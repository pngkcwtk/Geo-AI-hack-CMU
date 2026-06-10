from app.schemas.geo import ScenarioResult, SimulationRequest, SimulationResponse
from app.services.trees import average_absorption_rate


SCENARIOS = [
    ("Do Nothing", 0),
    ("Plant 500 Trees", 500),
    ("Plant 1000 Trees", 1000),
    ("Plant 5000 Trees", 5000),
]


def _scenario(tree_count: int, label: str) -> ScenarioResult:
    carbon = round(tree_count * average_absorption_rate(), 1)
    green_increase = round(min(30.0, tree_count / 5000 * 18.0), 1)
    heat_reduction = round(min(28.0, (tree_count / 5000) ** 0.72 * 22.0), 1) if tree_count else 0.0
    if tree_count == 0:
        recommendation = "Maintain monitoring; heat risk remains unchanged without added canopy."
    elif tree_count < 1000:
        recommendation = "Good pilot scale for priority streets and school zones."
    elif tree_count < 5000:
        recommendation = "Strong district intervention with measurable carbon and cooling benefits."
    else:
        recommendation = "City-scale intervention; phase planting by land ownership and maintenance capacity."
    return ScenarioResult(
        scenario=label,
        tree_count=tree_count,
        green_coverage_increase_percent=green_increase,
        carbon_absorption_kg_co2_per_year=carbon,
        urban_heat_reduction_score=heat_reduction,
        recommendation=recommendation,
    )


def run_simulation(_: SimulationRequest) -> SimulationResponse:
    return SimulationResponse(
        scenarios=[_scenario(tree_count, label) for label, tree_count in SCENARIOS],
        data_quality="derived",
    )
