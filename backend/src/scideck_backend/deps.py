"""Shared FastAPI dependencies."""

from collections.abc import Generator

from fastapi import Request
from sqlalchemy.orm import Session

from scideck_backend.services.ml_client import MLServiceClient


def get_db(request: Request) -> Generator[Session, None, None]:
    session = request.app.state.session_factory()
    try:
        yield session
    finally:
        session.close()


def get_ml_client(request: Request) -> MLServiceClient:
    return request.app.state.ml_client
