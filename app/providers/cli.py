from __future__ import annotations

import json
import shutil
import subprocess

from app.core.errors import ProviderError
from .base import ProviderResponse


class CliProvider:
    def __init__(self, name: str, command: str, model_flag: str = "--model", extra_args: list[str] | None = None):
        self.name = name
        self.command = command
        self.model_flag = model_flag
        self.extra_args = extra_args or []

    def available(self) -> bool:
        return shutil.which(self.command) is not None

    def auth_hint(self) -> str:
        return f"Run `{self.command} auth` or complete the provider login flow if prompted."

    def execute(self, prompt: str, input_text: str, debug: bool = False) -> ProviderResponse:
        if not self.available():
            raise ProviderError("provider_missing", f"{self.command} is not installed", recoverable=True, retryable=False, provider=self.name)
        cmd = [self.command, *self.extra_args, self.model_flag, "default"]
        payload = prompt if not input_text else f"{prompt}\n\nINPUT:\n{input_text}"
        try:
            proc = subprocess.run(cmd, input=payload, text=True, capture_output=True, check=False)
        except FileNotFoundError as exc:
            raise ProviderError("provider_missing", str(exc), recoverable=True, provider=self.name) from exc
        if proc.returncode != 0:
            stderr = (proc.stderr or "").strip()
            code = "provider_failed"
            if any(token in stderr.lower() for token in ("429", "rate limit", "quota")):
                code = "provider_rate_limited"
            raise ProviderError(code, stderr or f"{self.command} failed with exit code {proc.returncode}", recoverable=True, retryable=True, provider=self.name)
        return ProviderResponse(provider=self.name, content=proc.stdout, raw=proc.stdout)
