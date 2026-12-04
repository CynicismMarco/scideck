"""Model registry backed by JSON model definitions."""

import json
from pathlib import Path

from pydantic import ValidationError

from scideck_ml.schemas import LinearModelSpec


class RegistryError(RuntimeError):
    """Raised when the model directory cannot be loaded."""


class ModelNotFoundError(LookupError):
    """Raised when a requested model or version is not registered."""


class ModelRegistry:
    def __init__(self, model_dir: Path) -> None:
        self._models: dict[str, dict[str, LinearModelSpec]] = {}
        self._load(Path(model_dir))

    def _load(self, model_dir: Path) -> None:
        if not model_dir.is_dir():
            raise RegistryError(f"模型目录不存在: {model_dir}")

        for path in sorted(model_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                raise RegistryError(f"模型文件 JSON 无效: {path.name}") from exc
            except OSError as exc:
                raise RegistryError(f"模型文件无法读取: {path.name}") from exc

            try:
                spec = LinearModelSpec.model_validate(data)
            except ValidationError as exc:
                raise RegistryError(f"模型定义无效: {path.name}: {exc}") from exc

            versions = self._models.setdefault(spec.name, {})
            if spec.version in versions:
                raise RegistryError(f"模型版本重复: {spec.name}@{spec.version}")
            versions[spec.version] = spec

    def list_models(self) -> list[dict]:
        specs = [
            spec for versions in self._models.values() for spec in versions.values()
        ]
        specs.sort(key=lambda spec: (spec.name, spec.version))
        return [
            {
                "name": spec.name,
                "version": spec.version,
                "description": spec.description,
                "type": spec.type,
                "features": spec.features,
                "task": "regression",
            }
            for spec in specs
        ]

    def get(self, name: str, version: str | None = None) -> LinearModelSpec:
        versions = self._models.get(name)
        if not versions:
            raise ModelNotFoundError(f"模型不存在: {name}")

        if version:
            spec = versions.get(version)
            if spec is None:
                raise ModelNotFoundError(f"模型版本不存在: {name}@{version}")
            return spec

        return versions[max(versions)]
