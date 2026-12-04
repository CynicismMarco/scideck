from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from scideck_ml.config import Settings
from scideck_ml.main import create_app

MODELS_DIR = Path(__file__).resolve().parents[1] / "models"


@pytest.fixture
def client():
    app = create_app(Settings(_env_file=None, model_dir=MODELS_DIR))
    with TestClient(app) as test_client:
        yield test_client


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["service"] == "scideck-ml"


def test_list_models(client):
    response = client.get("/models")
    assert response.status_code == 200
    models = response.json()["models"]
    assert models[0]["name"] == "process-yield"
    assert models[0]["features"] == ["temperature", "time"]


def test_predict(client):
    response = client.post(
        "/predict",
        json={
            "model_name": "process-yield",
            "input": {"temperature": 100, "time": 10},
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["prediction"] == 105.0
    assert body["version"] == "1.0.0"


def test_predict_missing_feature(client):
    response = client.post(
        "/predict",
        json={"model_name": "process-yield", "input": {"temperature": 100}},
    )

    assert response.status_code == 400
    assert "time" in response.json()["detail"]


def test_predict_unknown_model(client):
    response = client.post(
        "/predict",
        json={"model_name": "missing", "input": {}},
    )

    assert response.status_code == 404


def test_predict_non_numeric_input(client):
    response = client.post(
        "/predict",
        json={
            "model_name": "process-yield",
            "input": {"temperature": "hot", "time": 10},
        },
    )

    assert response.status_code == 400
    assert "temperature" in response.json()["detail"]


def test_predict_batch(client):
    response = client.post(
        "/predict/batch",
        json={
            "model_name": "process-yield",
            "inputs": [
                {"temperature": 100, "time": 10},
                {"temperature": 120, "time": 8},
            ],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["count"] == 2
    assert body["model"] == "process-yield"
    assert body["results"][0]["status"] == "success"
    assert body["results"][0]["output"]["prediction"] == 105.0
    assert body["results"][1]["output"]["prediction"] == 114.0


def test_predict_batch_reports_row_failures(client):
    response = client.post(
        "/predict/batch",
        json={
            "model_name": "process-yield",
            "inputs": [
                {"temperature": 100, "time": 10},
                {"temperature": 1},
            ],
        },
    )

    assert response.status_code == 200
    results = response.json()["results"]
    assert results[0]["status"] == "success"
    assert results[1]["status"] == "failed"
    assert "time" in results[1]["error"]


def test_predict_batch_unknown_model(client):
    response = client.post(
        "/predict/batch",
        json={"model_name": "missing", "inputs": [{}]},
    )

    assert response.status_code == 404


def test_mcp_endpoint_is_mounted(client):
    response = client.get("/mcp")
    assert response.status_code != 404


def test_mcp_tools_expose_predictions(client):
    import asyncio

    from fastmcp import Client

    mcp = client.app.state.mcp

    async def call():
        async with Client(mcp) as session:
            tools = await session.list_tools()
            result = await session.call_tool(
                "predict",
                {"model_name": "process-yield", "input": {"temperature": 100, "time": 10}},
            )
            return tools, result

    tools, result = asyncio.run(call())

    names = {tool.name for tool in tools}
    assert {"list_models", "predict"} <= names
    data = result.data if hasattr(result, "data") else result
    assert data["prediction"] == 105.0
