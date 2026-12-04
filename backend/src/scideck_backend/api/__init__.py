"""API router aggregation."""

from fastapi import APIRouter

from scideck_backend.api import dashboard, datasets, models, predictions

router = APIRouter(prefix="/api")
router.include_router(datasets.router)
router.include_router(models.router)
router.include_router(predictions.router)
router.include_router(dashboard.router)

__all__ = ["router"]
