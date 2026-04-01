from __future__ import annotations

import json
from pathlib import Path


def analyze_logs(input_paths: list[Path]) -> dict:
    hits = []
    expanded: list[Path] = []
    for path in input_paths:
        if path.is_dir():
            expanded.extend(sorted(p for p in path.glob("*") if p.is_file()))
        elif path.exists():
            expanded.append(path)

    for path in expanded:
        text = path.read_text(errors="ignore")
        for marker in ("failed password", "unauthorized", "error", "denied", "token", "suspicious"):
            count = text.lower().count(marker)
            if count:
                hits.append({"file": str(path), "marker": marker, "count": count})
    verdict = "inconclusive"
    if any(h["marker"] in {"unauthorized", "denied", "token"} for h in hits):
        verdict = "likely_compromise"
    elif hits:
        verdict = "suspicious_activity"
    return {"verdict": verdict, "evidence": hits}
