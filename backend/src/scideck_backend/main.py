"""FastAPI application factory."""

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from scideck_backend import __version__
from scideck_backend import models as _models  # noqa: F401 - registers SQLAlchemy models
from scideck_backend.api import router as api_router
from scideck_backend.config import Settings, get_settings
from scideck_backend.database import build_database
from scideck_backend.seed import seed_demo_dataset
from scideck_backend.services.ml_client import MLServiceClient


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s - %(message)s",
    )

    engine, session_factory = build_database(settings.database_url)
    if settings.seed_demo_data:
        seed_demo_dataset(session_factory)

    app = FastAPI(title=settings.app_name, version=__version__)
    app.state.settings = settings
    app.state.engine = engine
    app.state.session_factory = session_factory
    app.state.ml_client = MLServiceClient(
        settings.ml_service_url, timeout=settings.ml_timeout
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(api_router)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "scideck-backend", "version": __version__}

    return app
