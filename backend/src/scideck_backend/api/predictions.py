"""Prediction endpoints."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from scideck_backend.api.converters import prediction_to_out
from scideck_backend.deps import get_db, get_ml_client
from scideck_backend.models import PredictionRecord
from scideck_backend.schemas import PredictionOut, PredictionRequest
from scideck_backend.services.ml_client import MLServiceClient, MLServiceError

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.post("", response_model=PredictionOut, status_code=201)
def create_prediction(
    payload: PredictionRequest,
    db: Session = Depends(get_db),
    ml_client: MLServiceClient = Depends(get_ml_client),
):
    status = "success"
    output = None
    error = None

    try:
        output = ml_client.predict(payload.model_name, payload.version, payload.input)
    except MLServiceError as exc:
        status = "failed"
        error = str(exc)

    record = PredictionRecord(
        model_name=payload.model_name,
        model_version=payload.version or (output or {}).get("version"),
        input_payload=payload.input,
        output_payload=output,
        status=status,
        error=error,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return prediction_to_out(record)


@router.get("", response_model=list[PredictionOut])
def list_predictions(
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    records = (
        db.query(PredictionRecord)
        .order_by(PredictionRecord.created_at.desc())
        .limit(limit)
        .all()
    )
    return [prediction_to_out(record) for record in records]
