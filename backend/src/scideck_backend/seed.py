"""Create a small demo dataset on first start."""

from sqlalchemy.orm import sessionmaker

from scideck_backend.models import Dataset

DEMO_DATASET = {
    "name": "示例实验数据",
    "description": "用于演示数据集登记与预测流程的示例记录",
    "columns": [
        {"name": "temperature", "type": "number"},
        {"name": "time", "type": "number"},
        {"name": "outcome", "type": "number"},
    ],
    "records": [
        {"temperature": 100, "time": 10, "outcome": 105.0},
        {"temperature": 120, "time": 8, "outcome": 114.0},
        {"temperature": 90, "time": 12, "outcome": 102.0},
    ],
}


def seed_demo_dataset(session_factory: sessionmaker) -> bool:
    with session_factory() as session:
        if session.query(Dataset).count() > 0:
            return False
        session.add(
            Dataset(
                name=DEMO_DATASET["name"],
                description=DEMO_DATASET["description"],
                schema_columns=DEMO_DATASET["columns"],
                records=DEMO_DATASET["records"],
            )
        )
        session.commit()
        return True
