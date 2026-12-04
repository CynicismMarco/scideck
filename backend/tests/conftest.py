import pytest
from fastapi.testclient import TestClient

from scideck_backend.config import Settings
from scideck_backend.main import create_app
from scideck_backend.services.ml_client import MLServiceError


class FakeMLClient:
    def __init__(self) -> None:
        self.fail = False
        self.models = [
            {
                "name": "process-yield",
                "version": "1.0.0",
                "description": "demo",
                "type": "linear",
                "features": ["temperature", "time"],
                "task": "regression",
            }
        ]

    def list_models(self):
        if self.fail:
            raise MLServiceError("ML service is down")
        return self.models

    def predict(self, model_name, version, payload):
        if self.fail:
            raise MLServiceError("ML service is down")
        return {
            "model": model_name,
            "version": version or "1.0.0",
            "prediction": 105.0,
            "inputs": payload,
        }


@pytest.fixture
def app(tmp_path):
    database_url = f"sqlite:///{(tmp_path / 'test.db').as_posix()}"
    settings = Settings(
        _env_file=None,
        database_url=database_url,
        seed_demo_data=False,
    )
    application = create_app(settings)
    application.state.ml_client = FakeMLClient()
    return application


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client
