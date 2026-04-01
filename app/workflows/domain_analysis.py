from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class DomainAnalysisInput:
    target: str


def summarize_target(target: str) -> dict[str, str]:
    t = target.strip().lower()
    kind = "domain"
    if "/" in t or "://" in t:
        kind = "url"
    elif " " in t:
        kind = "descriptor"
    return {"target": t, "kind": kind, "summary": f"Prepared analysis plan for {kind}: {t}"}
