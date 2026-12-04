"""Dataset endpoints."""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from scideck_backend.api.converters import dataset_to_detail, dataset_to_summary
from scideck_backend.deps import get_db
from scideck_backend.models import Dataset
from scideck_backend.schemas import DatasetCreate, DatasetDetail, DatasetSummary

router = APIRouter(prefix="/datasets", tags=["datasets"])


@router.get("", response_model=list[DatasetSummary])
def list_datasets(db: Session = Depends(get_db)):
    datasets = db.query(Dataset).order_by(Dataset.created_at.desc()).all()
    return [dataset_to_summary(dataset) for dataset in datasets]


@router.post("", response_model=DatasetDetail, status_code=201)
def create_dataset(payload: DatasetCreate, db: Session = Depends(get_db)):
    if db.query(Dataset).filter(Dataset.name == payload.name).first():
        raise HTTPException(status_code=409, detail="数据集名称已存在")

    dataset = Dataset(
        name=payload.name,
        description=payload.description,
        schema_columns=[column.model_dump() for column in payload.columns],
        records=payload.records,
    )
    db.add(dataset)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="数据集名称已存在") from exc
    db.refresh(dataset)
    return dataset_to_detail(dataset)


@router.get("/{dataset_id}", response_model=DatasetDetail)
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    dataset = db.get(Dataset, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="数据集不存在")
    return dataset_to_detail(dataset)


@router.delete("/{dataset_id}", status_code=204)
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    dataset = db.get(Dataset, dataset_id)
    if dataset is None:
        raise HTTPException(status_code=404, detail="数据集不存在")
    db.delete(dataset)
    db.commit()
