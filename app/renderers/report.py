from __future__ import annotations

import json
from html import escape
from pathlib import Path
from typing import Any


def render_markdown(result: dict[str, Any]) -> str:
    lines = [
        f"# {result.get('project_name', 'Unified Engine Run')}",
        "",
        f"- Status: {result.get('status', 'unknown')}",
        f"- Mode: {result.get('selected_mode', 'unknown')}",
        f"- Route Reason: {result.get('routing', {}).get('reason', 'n/a')}",
        f"- Providers: {', '.join(result.get('enabled_providers', [])) or 'none'}",
        f"- Tools: {', '.join(result.get('enabled_tools', [])) or 'none'}",
        "",
        "## Task Profile",
        result.get("profile", {}).get("summary", ""),
        "",
        "## Summary",
        result.get("final_summary", ""),
        "",
    ]
    return "\n".join(lines)


def render_html(result: dict[str, Any]) -> str:
    body = escape(json.dumps(result, indent=2))
    title = escape(result.get("project_name", "Unified Engine"))
    summary = escape(result.get("final_summary", ""))
    return (
        "<!doctype html>"
        "<html><head><meta charset='utf-8'>"
        f"<title>{title}</title>"
        "<style>"
        ":root{color-scheme:light;background:#f5efe5;color:#1d1b16;font-family:Georgia,serif;}"
        "body{margin:0;padding:2rem;background:radial-gradient(circle at top,#fff8ee,#efe4d1 65%);}"
        ".shell{max-width:1080px;margin:0 auto;background:rgba(255,255,255,0.82);border:1px solid #d9c7ac;border-radius:24px;padding:2rem;box-shadow:0 24px 60px rgba(60,45,20,0.12);}"
        "h1{font-size:2.2rem;margin:0 0 1rem;}"
        ".meta{display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:1.5rem;}"
        ".pill{padding:0.4rem 0.8rem;border-radius:999px;background:#f1e2c7;border:1px solid #d1b88e;font:600 0.9rem/1.2 sans-serif;}"
        "pre{overflow:auto;padding:1rem;border-radius:16px;background:#201a12;color:#f9f1e4;}"
        "section{margin-top:1.5rem;}"
        "</style></head><body><main class='shell'>"
        f"<h1>{title}</h1>"
        "<div class='meta'>"
        f"<span class='pill'>{escape(result.get('status', 'unknown'))}</span>"
        f"<span class='pill'>{escape(result.get('selected_mode', 'unknown'))}</span>"
        "</div>"
        f"<section><h2>Summary</h2><p>{summary}</p></section>"
        f"<section><h2>Raw Result</h2><pre>{body}</pre></section>"
        "</main></body></html>"
    )
