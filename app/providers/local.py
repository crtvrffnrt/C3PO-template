from __future__ import annotations

import json

from .base import ProviderResponse


class LocalProvider:
    name = "local"

    def available(self) -> bool:
        return True

    def auth_hint(self) -> str:
        return "No login required."

    def execute(self, prompt: str, input_text: str, debug: bool = False) -> ProviderResponse:
        summary = {
            "provider": self.name,
            "mode": "degraded-local",
            "prompt_excerpt": prompt[:160],
            "input_excerpt": input_text[:160],
        }
        content = json.dumps(summary, indent=2)
        return ProviderResponse(provider=self.name, content=content, raw=content)
