"""API schemas."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class ColumnSpec(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    type: str = Field(default="number", max_length=20)


class DatasetCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    description: str = ""
    columns: list[ColumnSpec] = Field(default_factory=list)
    records: list[dict[str, Any]] = Field(default_factory=list)


class DatasetSummary(BaseModel):
    id: int
    name: str
    description: str
    columns: list[ColumnSpec]
    record_count: int
    created_at: datetime
    updated_at: datetime


class DatasetDetail(DatasetSummary):
    records: list[dict[str, Any]]


class PredictionRequest(BaseModel):
    model_name: str = Field(min_length=1, max_length=120)
    version: str | None = None
    input: dict[str, Any] = Field(default_factory=dict)


class PredictionOut(BaseModel):
    id: int
    model_name: str
    model_version: str | None
    input: dict[str, Any]
    output: dict[str, Any] | None
    status: str
    error: str | None
    created_at: datetime


class DashboardSummary(BaseModel):
    datasets: int
    models: int
    predictions: int
    success_rate: float
    ml_service_online: bool
    recent_predictions: list[PredictionOut]
