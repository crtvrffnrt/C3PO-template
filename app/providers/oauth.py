from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class OAuthArtifact:
    provider: str
    callback_url: str = ""
    token: str = ""


class OAuthCopyPasteFlow:
    def __init__(self, provider: str, auth_dir: Path):
        self.provider = provider
        self.auth_dir = auth_dir

    def prompt(self, login_url: str) -> str:
        print(f"[auth] Open this URL in a browser:\n{login_url}")
        return input("[auth] Paste returned callback URL or code: ").strip()

    def store(self, artifact: OAuthArtifact) -> Path:
        self.auth_dir.mkdir(parents=True, exist_ok=True)
        path = self.auth_dir / f"{self.provider}.token"
        path.write_text(artifact.token or artifact.callback_url, encoding="utf-8")
        path.chmod(0o600)
        return path
