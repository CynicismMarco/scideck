import json

import pytest

from scideck_ml.registry import ModelNotFoundError, ModelRegistry, RegistryError


def write_model(directory, filename, **overrides):
    payload = {
        "name": "demo",
        "version": "1.0.0",
        "features": ["x"],
        "coefficients": {"x": 2.0},
        "intercept": 1.0,
    }
    payload.update(overrides)
    (directory / filename).write_text(json.dumps(payload), encoding="utf-8")


def test_registry_loads_and_selects_latest_version(tmp_path):
    write_model(tmp_path, "v1.json", version="1.0.0")
    write_model(tmp_path, "v2.json", version="2.0.0")
    registry = ModelRegistry(tmp_path)

    assert [item["version"] for item in registry.list_models()] == ["1.0.0", "2.0.0"]
    assert registry.get("demo").version == "2.0.0"
    assert registry.get("demo", "1.0.0").version == "1.0.0"


def test_registry_rejects_duplicate_versions(tmp_path):
    write_model(tmp_path, "a.json")
    write_model(tmp_path, "b.json")

    with pytest.raises(RegistryError):
        ModelRegistry(tmp_path)


def test_registry_rejects_missing_coefficient(tmp_path):
    write_model(tmp_path, "broken.json", coefficients={})

    with pytest.raises(RegistryError):
        ModelRegistry(tmp_path)


def test_registry_rejects_missing_directory(tmp_path):
    with pytest.raises(RegistryError):
        ModelRegistry(tmp_path / "missing")


def test_unknown_model_is_rejected(tmp_path):
    write_model(tmp_path, "a.json")
    registry = ModelRegistry(tmp_path)

    with pytest.raises(ModelNotFoundError):
        registry.get("unknown")
    with pytest.raises(ModelNotFoundError):
        registry.get("demo", "9.9.9")
