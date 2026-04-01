from __future__ import annotations

import shutil


def detect_tools(candidates: list[str]) -> list[str]:
    return [tool for tool in candidates if shutil.which(tool)]
