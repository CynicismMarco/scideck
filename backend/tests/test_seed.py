from fastapi.testclient import TestClient

from scideck_backend.config import Settings
from scideck_backend.main import create_app


def test_seed_creates_demo_dataset(tmp_path):
    database_url = f"sqlite:///{(tmp_path / 'seed.db').as_posix()}"
    settings = Settings(
        _env_file=None,
        database_url=database_url,
        seed_demo_data=True,
    )

    with TestClient(create_app(settings)) as client:
        datasets = client.get("/api/datasets").json()

    assert len(datasets) == 1
    assert datasets[0]["name"] == "示例实验数据"
    assert datasets[0]["record_count"] == 3
