from app.schemas.geo import TreeRecommendation


TREE_CATALOG = [
    TreeRecommendation(
        species="Dipterocarpus alatus",
        thai_name="Yang Na",
        suitability=92,
        reasoning="Large native canopy tree suitable for long-term shade and carbon sequestration in public corridors.",
        co2_absorption_kg_per_year=24.0,
        heat_resilience="High",
    ),
    TreeRecommendation(
        species="Pterocarpus macrocarpus",
        thai_name="Pradu",
        suitability=88,
        reasoning="Durable urban shade species with strong drought tolerance and good roadside planting potential.",
        co2_absorption_kg_per_year=21.5,
        heat_resilience="High",
    ),
    TreeRecommendation(
        species="Afzelia xylocarpa",
        thai_name="Makha",
        suitability=82,
        reasoning="Resilient native tree for parks and institutional land where root space is available.",
        co2_absorption_kg_per_year=19.2,
        heat_resilience="Medium",
    ),
    TreeRecommendation(
        species="Lagerstroemia speciosa",
        thai_name="Inthanin",
        suitability=78,
        reasoning="Flowering shade tree suitable for streetscapes, campuses, canals, and public open space.",
        co2_absorption_kg_per_year=16.8,
        heat_resilience="Medium",
    ),
]


def recommend_trees() -> list[TreeRecommendation]:
    return TREE_CATALOG


def average_absorption_rate() -> float:
    return sum(tree.co2_absorption_kg_per_year for tree in TREE_CATALOG) / len(TREE_CATALOG)
