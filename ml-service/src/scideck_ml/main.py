"""FastAPI application factory for the ML service."""

import logging

from fastapi import FastAPI, HTTPException, Request

from scideck_ml import __version__
from scideck_ml.config import Settings, get_settings
from scideck_ml.predictors import PredictionError, predict_linear
from scideck_ml.registry import ModelNotFoundError, ModelRegistry
from scideck_ml.schemas import PredictRequest


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

    registry = ModelRegistry(settings.model_dir)

    app = FastAPI(title=settings.app_name, version=__version__)
    app.state.settings = settings
    app.state.registry = registry

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "scideck-ml", "version": __version__}

    @app.get("/models")
    def list_models(request: Request) -> dict:
        return {"models": request.app.state.registry.list_models()}

    @app.post("/predict")
    def predict(payload: PredictRequest, request: Request):
        registry: ModelRegistry = request.app.state.registry
        try:
            spec = registry.get(payload.model_name, payload.version)
        except ModelNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        try:
            return predict_linear(spec, payload.input)
        except PredictionError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    return app
