"""ORM to API schema conversions."""

from scideck_backend.models import Dataset, PredictionRecord
from scideck_backend.schemas import (
    ColumnSpec,
    DatasetDetail,
    DatasetSummary,
    PredictionOut,
)


def dataset_to_summary(dataset: Dataset) -> DatasetSummary:
    return DatasetSummary(
        id=dataset.id,
        name=dataset.name,
        description=dataset.description,
        columns=[ColumnSpec(**column) for column in (dataset.schema_columns or [])],
        record_count=len(dataset.records or []),
        created_at=dataset.created_at,
        updated_at=dataset.updated_at,
    )


def dataset_to_detail(dataset: Dataset) -> DatasetDetail:
    summary = dataset_to_summary(dataset)
    return DatasetDetail(**summary.model_dump(), records=dataset.records or [])


def prediction_to_out(record: PredictionRecord) -> PredictionOut:
    return PredictionOut(
        id=record.id,
        model_name=record.model_name,
        model_version=record.model_version,
        input=record.input_payload or {},
        output=record.output_payload,
        status=record.status,
        error=record.error,
        created_at=record.created_at,
    )
