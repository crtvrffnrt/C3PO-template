from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(slots=True)
class ProviderResponse:
    provider: str
    content: str
    raw: str = ""
    status: str = "ok"


class ProviderAdapter(Protocol):
    name: str

    def available(self) -> bool: ...
    def auth_hint(self) -> str: ...
    def execute(self, prompt: str, input_text: str, debug: bool = False) -> ProviderResponse: ...
