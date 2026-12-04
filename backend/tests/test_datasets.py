def make_dataset(name="实验数据"):
    return {
        "name": name,
        "description": "demo dataset",
        "columns": [
            {"name": "temperature", "type": "number"},
            {"name": "time", "type": "number"},
        ],
        "records": [
            {"temperature": 100, "time": 10},
            {"temperature": 120, "time": 8},
        ],
    }


def test_dataset_crud(client):
    created = client.post("/api/datasets", json=make_dataset())
    assert created.status_code == 201
    dataset = created.json()
    assert dataset["record_count"] == 2
    assert dataset["records"][0]["temperature"] == 100

    listing = client.get("/api/datasets")
    assert listing.status_code == 200
    assert len(listing.json()) == 1
    assert listing.json()[0]["record_count"] == 2

    detail = client.get(f"/api/datasets/{dataset['id']}")
    assert detail.status_code == 200
    assert detail.json()["name"] == "实验数据"

    deleted = client.delete(f"/api/datasets/{dataset['id']}")
    assert deleted.status_code == 204
    assert client.get(f"/api/datasets/{dataset['id']}").status_code == 404


def test_duplicate_dataset_name_is_rejected(client):
    assert client.post("/api/datasets", json=make_dataset()).status_code == 201
    duplicate = client.post("/api/datasets", json=make_dataset())

    assert duplicate.status_code == 409


def test_missing_dataset_returns_404(client):
    assert client.get("/api/datasets/999").status_code == 404
    assert client.delete("/api/datasets/999").status_code == 404
