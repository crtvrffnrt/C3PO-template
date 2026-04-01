from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
PROMPTS_DIR = ROOT / "prompts"


@dataclass(slots=True)
class TaskProfile:
    key: str
    title: str
    summary: str
    prompt_file: str
    tags: tuple[str, ...]
    examples: tuple[str, ...]
    input_hint: str
    output_hint: str
    live_data_required: bool = False

    @property
    def prompt_path(self) -> Path:
        return PROMPTS_DIR / self.prompt_file

    def to_dict(self) -> dict[str, Any]:
        payload = asdict(self)
        payload["prompt_path"] = str(self.prompt_path)
        return payload


TASK_PROFILES: dict[str, TaskProfile] = {
    "generic": TaskProfile(
        key="generic",
        title="General Assistant",
        summary="Reusable prompt workflow for custom app building, research, and implementation planning.",
        prompt_file="generic.md",
        tags=("general", "custom app", "planning", "analysis"),
        examples=(
            "Create a reusable internal tool",
            "Turn this idea into a product brief",
        ),
        input_hint="Free-text prompt",
        output_hint="Structured brief, implementation steps, and next actions.",
    ),
    "incident_response": TaskProfile(
        key="incident_response",
        title="Incident Response",
        summary="Analyze authentication or system logs and assess whether a user or host is likely compromised.",
        prompt_file="incident-response.md",
        tags=("incident", "sign-in logs", "compromise", "forensics", "entra"),
        examples=(
            "Analyze these sign-in logs and tell me if the user is compromised",
            "Review auth logs for suspicious activity",
        ),
        input_hint="Path to one or more log files or a free-text incident description",
        output_hint="Verdict, evidence, confidence, and next containment steps.",
    ),
    "domain_analysis": TaskProfile(
        key="domain_analysis",
        title="Target Analysis",
        summary="Classify a domain, host, URL, or target descriptor and prepare a structured analysis plan.",
        prompt_file="domain-analysis.md",
        tags=("domain", "url", "host", "target"),
        examples=(
            "Summarize this domain for investigation",
            "Analyze this host or URL",
        ),
        input_hint="Domain, URL, host, or target descriptor",
        output_hint="Target classification, analysis plan, and suggested tooling.",
    ),
    "career_advisor": TaskProfile(
        key="career_advisor",
        title="Career Research",
        summary="Career-oriented prompt for job matching, role comparison, and region-specific guidance.",
        prompt_file="career-advisor.md",
        tags=("job", "career", "germany", "cybersecurity", "pentester"),
        examples=(
            "What is the best job for a cybersecurity pentester in Germany?",
            "Compare red team and detection engineering roles",
        ),
        input_hint="Career question with region, seniority, and constraints",
        output_hint="Role options, tradeoffs, and a recommended path.",
        live_data_required=True,
    ),
    "market_brief": TaskProfile(
        key="market_brief",
        title="Market Brief",
        summary="Market research prompt for watchlists, risk framing, and scenario analysis.",
        prompt_file="market-brief.md",
        tags=("stock", "short", "market", "finance", "tomorrow"),
        examples=(
            "What is tomorrow's likely stock fall I can short?",
            "Build a bearish watchlist with risk controls",
        ),
        input_hint="Asset universe, timeframe, thesis, and constraints",
        output_hint="Scenario-based watchlist with assumptions and risk notes.",
        live_data_required=True,
    ),
    "entra_mfa": TaskProfile(
        key="entra_mfa",
        title="Entra MFA Guide",
        summary="Implementation guidance for Microsoft Entra MFA, conditional access, and rollout planning.",
        prompt_file="entra-mfa.md",
        tags=("entra", "mfa", "conditional access", "microsoft"),
        examples=(
            "How do I implement MFA in Entra?",
            "Plan a staged conditional access rollout",
        ),
        input_hint="Tenant context, user groups, and deployment constraints",
        output_hint="Implementation plan, policy sequence, and rollout checks.",
    ),
    "web_app_builder": TaskProfile(
        key="web_app_builder",
        title="Web App Builder",
        summary="Scaffold or plan a JavaScript or TypeScript web app with architecture and delivery guidance.",
        prompt_file="web-app-builder.md",
        tags=("npm", "web app", "typescript", "javascript", "frontend"),
        examples=(
            "Make a nice npm web app with TypeScript and JavaScript",
            "Design a reusable admin dashboard starter",
        ),
        input_hint="Product idea, stack preference, and desired features",
        output_hint="Architecture, component plan, and build tasks.",
    ),
    "android_app_builder": TaskProfile(
        key="android_app_builder",
        title="Android App Builder",
        summary="Plan or scaffold a small Android app with build steps and packaging guidance.",
        prompt_file="android-app-builder.md",
        tags=("android", "apk", "mobile", "kotlin"),
        examples=(
            "Create a small Android app and send me the APK",
            "Plan a simple field app for analysts",
        ),
        input_hint="App idea, offline needs, and device constraints",
        output_hint="Feature scope, build plan, and release steps.",
    ),
}


def list_profiles() -> list[dict[str, Any]]:
    return [profile.to_dict() for profile in TASK_PROFILES.values()]


def get_profile(key: str) -> TaskProfile:
    return TASK_PROFILES.get(key, TASK_PROFILES["generic"])

