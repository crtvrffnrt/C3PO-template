from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.catalog import get_profile, list_profiles
from app.core.config import dump_json, load_yaml_minimal
from app.core.logger import build_logger
from app.core.retry import RetryPolicy
from app.core.models import utc_now_iso
from app.providers.cli import CliProvider
from app.providers.http import OpenAICompatibleProvider
from app.providers.local import LocalProvider
from app.renderers.report import render_html, render_markdown
from app.tools.detector import detect_tools
from app.workflows.domain_analysis import summarize_target
from app.workflows.generic import generic_plan
from app.workflows.incident_response import analyze_logs
from app.workflows.router import load_prompt, route_request


ROOT = Path(__file__).resolve().parents[1]


def load_profile(config_path: Path | None = None) -> dict[str, Any]:
    return load_yaml_minimal(config_path or ROOT / "config" / "project.yaml")


def build_providers(selection: list[str]) -> list:
    providers = []
    mapping = {
        "codex": CliProvider("codex", "codex"),
        "gemini": CliProvider("gemini", "gemini", extra_args=["--yolo"]),
        "openclaw": OpenAICompatibleProvider(
            "openclaw",
            base_url_env="OPENCLAW_BASE_URL",
            model_env="OPENCLAW_MODEL",
            api_key_env="OPENCLAW_API_KEY",
            default_base_url="",
            default_model="openclaw",
        ),
        "local": LocalProvider(),
    }
    for name in selection:
        provider = mapping.get(name)
        if provider:
            providers.append(provider)
    if not providers:
        providers.append(LocalProvider())
    return providers


def _configured_tools(profile: dict[str, Any]) -> list[str]:
    raw = str(profile.get("tools", "curl,jq,python3")).split(",")
    return [item.strip() for item in raw if item.strip()]


def _build_task_payload(profile_key: str, profile_config: dict[str, Any], user_input: str, input_paths: list[Path]) -> dict[str, Any]:
    task_profile = get_profile(profile_key)
    if profile_key == "incident_response":
        task_data = analyze_logs(input_paths) if input_paths else {"verdict": "no_local_logs", "evidence": []}
    elif profile_key == "domain_analysis":
        task_data = summarize_target(user_input or "example.com")
    else:
        task_data = generic_plan(
            profile_config.get("context", ""),
            user_input or profile_config.get("problem", ""),
            profile_config.get("expected_output", ""),
        )
    return {
        "profile": task_profile.to_dict(),
        "task_data": task_data,
        "operator_context": {
            "project_name": profile_config.get("project_name", "template-unified-engine"),
            "goal": profile_config.get("goal", ""),
            "expected_output": profile_config.get("expected_output", ""),
        },
    }


def run_engine(
    mode: str | None = None,
    user_input: str = "",
    config_path: Path | None = None,
    debug: bool = False,
    output_dir: Path | None = None,
) -> dict[str, Any]:
    profile_config = load_profile(config_path)
    raw_inputs = [item.strip() for item in user_input.split(",") if item.strip()]
    input_paths = [Path(item) for item in raw_inputs if Path(item).exists()]
    routing = route_request(user_input, explicit_mode=mode, input_paths=input_paths)
    selected_profile = routing.selected_profile

    selected_providers = [p.strip() for p in str(profile_config.get("providers", "local")).split(",") if p.strip()]
    providers = build_providers(selected_providers)
    run_id = utc_now_iso().replace(":", "-")
    started = utc_now_iso()
    warnings: list[str] = []
    failures: list[dict[str, Any]] = []
    configured_tools = _configured_tools(profile_config)
    tools = detect_tools(configured_tools)
    logger = build_logger("unified-engine", ROOT / "logs" / f"run-{run_id}.log", debug=debug)

    if input_paths:
        inputs_processed = [str(path) for path in input_paths]
    else:
        inputs_processed = [user_input] if user_input else []

    prompt_payload = _build_task_payload(selected_profile, profile_config, user_input, input_paths)
    prompt_payload["routing"] = {
        "selected_profile": selected_profile,
        "confidence": routing.confidence,
        "matched_terms": routing.matched_terms,
        "reason": routing.reason,
    }
    prompt = f"{load_prompt(selected_profile)}\n\nTASK_PAYLOAD:\n{json.dumps(prompt_payload, indent=2)}"
    retry = RetryPolicy(attempts=2)
    response = None
    for provider in providers:
        if not provider.available():
            warnings.append(f"{provider.name} unavailable")
            continue
        for attempt in range(1, retry.attempts + 1):
            try:
                response = provider.execute(prompt, user_input, debug=debug)
                break
            except Exception as exc:
                failures.append({"provider": provider.name, "error": str(exc)})
                if attempt < retry.attempts:
                    retry.sleep(attempt)
        if response:
            break
    if response is None:
        response = LocalProvider().execute(prompt, user_input)
        warnings.append("Fell back to local mode")

    task_profile = get_profile(selected_profile)
    if task_profile.live_data_required:
        warnings.append(f"{selected_profile} benefits from current external data; validate outputs before acting.")

    output_root = output_dir or ROOT / "output"
    output_root.mkdir(parents=True, exist_ok=True)
    result_payload = {
        "run_id": run_id,
        "started_at": started,
        "ended_at": utc_now_iso(),
        "project_name": profile_config.get("project_name", "template-unified-engine"),
        "selected_mode": selected_profile,
        "routing": prompt_payload["routing"],
        "profile": task_profile.to_dict(),
        "enabled_tools": tools,
        "enabled_providers": [p.name for p in providers],
        "inputs_processed": inputs_processed,
        "warnings": warnings,
        "failures": failures,
        "final_summary": response.content[:4000],
        "status": "completed" if not failures else "degraded",
        "catalog": list_profiles(),
    }
    dump_json(output_root / f"run-{run_id}.json", result_payload)
    (output_root / f"run-{run_id}.md").write_text(render_markdown(result_payload), encoding="utf-8")
    (output_root / f"run-{run_id}.html").write_text(render_html(result_payload), encoding="utf-8")
    logger.info("run complete: %s", result_payload["status"])
    return result_payload
