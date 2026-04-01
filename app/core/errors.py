from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class EngineError(Exception):
    code: str
    message: str
    recoverable: bool = False
    retryable: bool = False
    provider: str | None = None

    def __str__(self) -> str:
        return self.message


class ConfigError(EngineError):
    pass


class ProviderError(EngineError):
    pass


class InputError(EngineError):
    pass
