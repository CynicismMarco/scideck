"""Predictor implementations."""

from typing import Any

from scideck_ml.schemas import LinearModelSpec


class PredictionError(ValueError):
    """Raised when an input cannot be scored by a model."""


def predict_linear(spec: LinearModelSpec, payload: dict[str, Any]) -> dict[str, Any]:
    missing = [feature for feature in spec.features if feature not in payload]
    if missing:
        raise PredictionError(f"缺少特征: {', '.join(missing)}")

    values: dict[str, float] = {}
    for feature in spec.features:
        try:
            values[feature] = float(payload[feature])
        except (TypeError, ValueError) as exc:
            raise PredictionError(f"特征 {feature} 必须是数值") from exc

    score = spec.intercept + sum(
        spec.coefficients[feature] * values[feature] for feature in spec.features
    )
    return {
        "model": spec.name,
        "version": spec.version,
        "prediction": round(score, 6),
        "inputs": values,
    }
