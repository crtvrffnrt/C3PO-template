from __future__ import annotations

import json
import os
import urllib.error
import urllib.request

from app.core.errors import ProviderError
from .base import ProviderResponse


class OpenAICompatibleProvider:
    def __init__(
        self,
        name: str,
        base_url_env: str,
        model_env: str,
        api_key_env: str | None = None,
        default_base_url: str = "",
        default_model: str = "default",
    ):
        self.name = name
        self.base_url_env = base_url_env
        self.model_env = model_env
        self.api_key_env = api_key_env
        self.default_base_url = default_base_url
        self.default_model = default_model

    def _base_url(self) -> str:
        return os.getenv(self.base_url_env, self.default_base_url).rstrip("/")

    def available(self) -> bool:
        return bool(self._base_url())

    def auth_hint(self) -> str:
        if self.api_key_env:
            return f"Set `{self.base_url_env}`, `{self.model_env}`, and optionally `{self.api_key_env}`."
        return f"Set `{self.base_url_env}` and `{self.model_env}`."

    def execute(self, prompt: str, input_text: str, debug: bool = False) -> ProviderResponse:
        base_url = self._base_url()
        if not base_url:
            raise ProviderError(
                "provider_missing",
                f"{self.base_url_env} is not configured",
                recoverable=True,
                retryable=False,
                provider=self.name,
            )

        model = os.getenv(self.model_env, self.default_model)
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": prompt},
                {"role": "user", "content": input_text or "No additional input provided."},
            ],
            "temperature": 0.2,
        }
        headers = {"Content-Type": "application/json"}
        if self.api_key_env and os.getenv(self.api_key_env):
            headers["Authorization"] = f"Bearer {os.getenv(self.api_key_env)}"

        request = urllib.request.Request(
            f"{base_url}/chat/completions",
            data=json.dumps(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw = response.read().decode("utf-8")
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="ignore")
            raise ProviderError(
                "provider_failed",
                body or str(exc),
                recoverable=True,
                retryable=exc.code >= 500,
                provider=self.name,
            ) from exc
        except urllib.error.URLError as exc:
            raise ProviderError(
                "provider_unreachable",
                str(exc.reason),
                recoverable=True,
                retryable=True,
                provider=self.name,
            ) from exc

        try:
            parsed = json.loads(raw)
            content = parsed["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError, json.JSONDecodeError) as exc:
            raise ProviderError(
                "provider_bad_response",
                f"Unexpected response from {self.name}",
                recoverable=True,
                retryable=False,
                provider=self.name,
            ) from exc
        return ProviderResponse(provider=self.name, content=content, raw=raw)

