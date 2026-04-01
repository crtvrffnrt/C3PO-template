from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from app.catalog import TASK_PROFILES, TaskProfile, get_profile


LEGACY_MODE_MAP = {
    "generic": "generic",
    "incident_response": "incident_response",
    "domain_analysis": "domain_analysis",
}


@dataclass(slots=True)
class RoutingDecision:
    selected_profile: str
    confidence: float
    matched_terms: list[str]
    reason: str


def _normalize_tokens(text: str) -> list[str]:
    return re.findall(r"[a-z0-9_+-]+", text.lower())


def _score_profile(tokens: set[str], profile: TaskProfile) -> tuple[int, list[str]]:
    matched = [tag for tag in profile.tags if any(part in tokens for part in tag.lower().split())]
    score = len(matched)
    return score, matched


def route_request(user_input: str, explicit_mode: str | None = None, input_paths: Iterable[Path] | None = None) -> RoutingDecision:
    if explicit_mode in LEGACY_MODE_MAP:
        key = LEGACY_MODE_MAP[explicit_mode]
        return RoutingDecision(selected_profile=key, confidence=1.0, matched_terms=[explicit_mode], reason="Explicit mode selected.")

    input_paths = list(input_paths or [])
    if input_paths and any(path.suffix.lower() in {".log", ".json", ".csv", ".txt"} for path in input_paths):
        return RoutingDecision(
            selected_profile="incident_response",
            confidence=0.86,
            matched_terms=["log files"],
            reason="Detected local log-like inputs.",
        )

    text = user_input.strip()
    if not text:
        return RoutingDecision(selected_profile="generic", confidence=0.2, matched_terms=[], reason="No input provided.")

    tokens = set(_normalize_tokens(text))
    if any(token in tokens for token in {"http", "https", "domain", "url", "host"}):
        best = get_profile("domain_analysis")
        return RoutingDecision(selected_profile=best.key, confidence=0.72, matched_terms=["target"], reason="Detected target-analysis language.")

    scored: list[tuple[int, TaskProfile, list[str]]] = []
    for profile in TASK_PROFILES.values():
        score, matched = _score_profile(tokens, profile)
        scored.append((score, profile, matched))
    scored.sort(key=lambda item: item[0], reverse=True)
    top_score, top_profile, matched_terms = scored[0]
    if top_score <= 0:
        return RoutingDecision(selected_profile="generic", confidence=0.25, matched_terms=[], reason="No strong keyword match.")

    confidence = min(0.95, 0.35 + (0.12 * top_score))
    return RoutingDecision(
        selected_profile=top_profile.key,
        confidence=confidence,
        matched_terms=matched_terms,
        reason=f"Matched {top_profile.title} keywords.",
    )


def load_prompt(profile_key: str) -> str:
    profile = get_profile(profile_key)
    if profile.prompt_path.exists():
        return profile.prompt_path.read_text(encoding="utf-8").strip()
    return TASK_PROFILES["generic"].prompt_path.read_text(encoding="utf-8").strip()

