FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

COPY pyproject.toml LICENSE ./
COPY src ./src
COPY models ./models

RUN pip install .

EXPOSE 8100

CMD ["uvicorn", "scideck_ml.main:create_app", "--factory", "--host", "0.0.0.0", "--port", "8100"]
