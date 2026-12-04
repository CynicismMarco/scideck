"""Model and prediction schemas."""

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class LinearModelSpec(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    version: str = Field(default="1.0.0", min_length=1, max_length=50)
    description: str = ""
    type: Literal["linear"] = "linear"
    features: list[str] = Field(min_length=1)
    coefficients: dict[str, float]
    intercept: float = 0.0

    @model_validator(mode="after")
    def check_coefficients(self) -> "LinearModelSpec":
        missing = [feature for feature in self.features if feature not in self.coefficients]
        if missing:
            raise ValueError(f"系数缺少特征: {', '.join(missing)}")
        return self


class PredictRequest(BaseModel):
    model_name: str = Field(min_length=1, max_length=120)
    version: str | None = None
    input: dict[str, Any] = Field(default_factory=dict)


class BatchPredictRequest(BaseModel):
    model_name: str = Field(min_length=1, max_length=120)
    version: str | None = None
    inputs: list[dict[str, Any]] = Field(min_length=1, max_length=1000)
