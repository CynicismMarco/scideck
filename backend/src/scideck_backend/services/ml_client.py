"""HTTP client for the ML service."""

from typing import Any

import httpx


class MLServiceError(RuntimeError):
    """Raised when the ML service cannot return a usable response."""


class MLServiceClient:
    def __init__(
        self,
        base_url: str,
        timeout: float = 30.0,
        client: httpx.Client | None = None,
    ) -> None:
        self._client = client or httpx.Client(
            base_url=base_url.rstrip("/"), timeout=timeout
        )

    def list_models(self) -> list[dict[str, Any]]:
        try:
            response = self._client.get("/models")
        except httpx.HTTPError as exc:
            raise MLServiceError(f"ML 服务不可用: {exc}") from exc

        if response.status_code >= 400:
            raise MLServiceError(self._detail(response))
        return response.json().get("models", [])

    def predict(
        self,
        model_name: str,
        version: str | None,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        body: dict[str, Any] = {"model_name": model_name, "input": payload}
        if version:
            body["version"] = version

        try:
            response = self._client.post("/predict", json=body)
        except httpx.HTTPError as exc:
            raise MLServiceError(f"ML 服务不可用: {exc}") from exc

        if response.status_code >= 400:
            raise MLServiceError(self._detail(response))
        return response.json()

    @staticmethod
    def _detail(response: httpx.Response) -> str:
        try:
            payload = response.json()
        except ValueError:
            return f"ML 服务返回 HTTP {response.status_code}"
        detail = payload.get("detail", payload)
        return f"ML 服务返回 HTTP {response.status_code}: {detail}"
