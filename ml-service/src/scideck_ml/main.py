"""FastAPI application factory for the ML service with an MCP endpoint."""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastmcp import FastMCP

from scideck_ml import __version__
from scideck_ml.config import Settings, get_settings
from scideck_ml.predictors import PredictionError, predict_linear
from scideck_ml.registry import ModelNotFoundError, ModelRegistry
from scideck_ml.schemas import BatchPredictRequest, PredictRequest


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

    registry = ModelRegistry(settings.model_dir)

    mcp = FastMCP(name="SciDeck ML")

    @mcp.tool
    def list_models() -> list[dict]:
        """列出模型目录中已注册的模型。"""
        return registry.list_models()

    @mcp.tool
    def predict(model_name: str, input: dict[str, float], version: str | None = None) -> dict:
        """对指定模型执行一次预测，返回模型、版本与预测值。"""
        return predict_linear(registry.get(model_name, version), input)

    mcp_app = mcp.http_app(path="/mcp")

    app = FastAPI(title=settings.app_name, version=__version__, lifespan=mcp_app.lifespan)
    app.state.settings = settings
    app.state.registry = registry
    app.state.mcp = mcp

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "scideck-ml", "version": __version__}

    @app.get("/models")
    def list_models_endpoint(request: Request) -> dict:
        return {"models": request.app.state.registry.list_models()}

    @app.post("/predict")
    def predict_endpoint(payload: PredictRequest, request: Request):
        registry: ModelRegistry = request.app.state.registry
        try:
            spec = registry.get(payload.model_name, payload.version)
        except ModelNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        try:
            return predict_linear(spec, payload.input)
        except PredictionError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.post("/predict/batch")
    def predict_batch(payload: BatchPredictRequest, request: Request):
        registry: ModelRegistry = request.app.state.registry
        try:
            spec = registry.get(payload.model_name, payload.version)
        except ModelNotFoundError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

        results = []
        for index, item in enumerate(payload.inputs):
            try:
                results.append(
                    {
                        "index": index,
                        "status": "success",
                        "output": predict_linear(spec, item),
                    }
                )
            except PredictionError as exc:
                results.append({"index": index, "status": "failed", "error": str(exc)})

        return {
            "model": spec.name,
            "version": spec.version,
            "count": len(results),
            "results": results,
        }

    # MCP 端点最终位于 /mcp（streamable-http 传输），供 LLM 客户端直接调用预测能力。
    app.mount("/", mcp_app)
    return app
