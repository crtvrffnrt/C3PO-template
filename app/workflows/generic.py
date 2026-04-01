from __future__ import annotations


def generic_plan(context: str, problem: str, expected_output: str) -> dict[str, str]:
    return {
        "context": context,
        "problem": problem,
        "expected_output": expected_output,
        "summary": "Prepared a prompt-driven workflow scaffold with structured outputs and provider fallback.",
    }
