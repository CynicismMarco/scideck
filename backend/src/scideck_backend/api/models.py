"""Model catalog proxy endpoints."""

from fastapi import APIRouter, Depends, HTTPException

from scideck_backend.deps import get_ml_client
from scideck_backend.services.ml_client import MLServiceClient, MLServiceError

router = APIRouter(prefix="/models", tags=["models"])


@router.get("")
def list_models(ml_client: MLServiceClient = Depends(get_ml_client)):
    try:
        return ml_client.list_models()
    except MLServiceError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
