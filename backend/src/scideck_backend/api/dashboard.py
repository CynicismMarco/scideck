"""Dashboard summary endpoint."""

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from scideck_backend.api.converters import prediction_to_out
from scideck_backend.deps import get_db, get_ml_client
from scideck_backend.models import Dataset, PredictionRecord
from scideck_backend.schemas import DashboardSummary
from scideck_backend.services.ml_client import MLServiceClient, MLServiceError

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/summary", response_model=DashboardSummary)
def summary(
    db: Session = Depends(get_db),
    ml_client: MLServiceClient = Depends(get_ml_client),
):
    dataset_count = db.query(func.count(Dataset.id)).scalar() or 0
    prediction_count = db.query(func.count(PredictionRecord.id)).scalar() or 0
    success_count = (
        db.query(func.count(PredictionRecord.id))
        .filter(PredictionRecord.status == "success")
        .scalar()
        or 0
    )

    ml_service_online = True
    try:
        model_count = len(ml_client.list_models())
    except MLServiceError:
        model_count = 0
        ml_service_online = False

    recent = (
        db.query(PredictionRecord)
        .order_by(PredictionRecord.created_at.desc())
        .limit(5)
        .all()
    )
    return DashboardSummary(
        datasets=dataset_count,
        models=model_count,
        predictions=prediction_count,
        success_rate=round(success_count / prediction_count, 4) if prediction_count else 0.0,
        ml_service_online=ml_service_online,
        recent_predictions=[prediction_to_out(record) for record in recent],
    )
