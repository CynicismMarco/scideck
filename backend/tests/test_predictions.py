def test_prediction_is_recorded(client):
    response = client.post(
        "/api/predictions",
        json={
            "model_name": "process-yield",
            "input": {"temperature": 100, "time": 10},
        },
    )

    assert response.status_code == 201
    prediction = response.json()
    assert prediction["status"] == "success"
    assert prediction["output"]["prediction"] == 105.0
    assert prediction["model_version"] == "1.0.0"

    history = client.get("/api/predictions")
    assert history.status_code == 200
    assert len(history.json()) == 1


def test_failed_prediction_is_recorded(client):
    client.app.state.ml_client.fail = True

    response = client.post(
        "/api/predictions",
        json={"model_name": "process-yield", "input": {"temperature": 100}},
    )

    assert response.status_code == 201
    prediction = response.json()
    assert prediction["status"] == "failed"
    assert prediction["output"] is None
    assert "ML service is down" in prediction["error"]


def test_dashboard_summary(client):
    client.post("/api/datasets", json={"name": "demo", "records": [{"x": 1}]})
    client.post(
        "/api/predictions",
        json={"model_name": "process-yield", "input": {"temperature": 100, "time": 10}},
    )

    summary = client.get("/api/dashboard/summary")

    assert summary.status_code == 200
    body = summary.json()
    assert body["datasets"] == 1
    assert body["models"] == 1
    assert body["predictions"] == 1
    assert body["success_rate"] == 1.0
    assert body["ml_service_online"] is True
    assert len(body["recent_predictions"]) == 1


def test_dashboard_marks_ml_service_offline(client):
    client.app.state.ml_client.fail = True

    body = client.get("/api/dashboard/summary").json()

    assert body["ml_service_online"] is False
    assert body["models"] == 0
