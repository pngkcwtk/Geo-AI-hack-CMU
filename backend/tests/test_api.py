from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def geometry():
    return {
        "type": "Polygon",
        "coordinates": [[[98.9, 18.7], [99.0, 18.7], [99.0, 18.8], [98.9, 18.8], [98.9, 18.7]]],
    }


def test_datasets_endpoint_returns_inventory_shape():
    response = client.get("/api/datasets")

    assert response.status_code == 200
    assert "datasets" in response.json()


def test_analysis_endpoint_returns_scores_and_recommendations():
    response = client.post("/api/analysis", json={"geometry": geometry()})

    body = response.json()
    assert response.status_code == 200
    assert 0 <= body["green_coverage_score"] <= 100
    assert 0 <= body["urban_heat_score"] <= 100
    assert body["recommended_trees"]
    assert body["data_quality"] in {"local-real", "local", "local-derived", "derived", "demo"}
    assert body["analysis_method"]


def test_simulations_endpoint_returns_fixed_demo_scenarios():
    response = client.post("/api/simulations", json={"geometry": geometry(), "tree_count": 1000})

    body = response.json()
    assert response.status_code == 200
    assert [item["tree_count"] for item in body["scenarios"]] == [0, 500, 1000, 5000]
