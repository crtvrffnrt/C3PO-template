#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

echo "[*] Removing generated runtime artifacts"
find "$OUTPUT_DIR" -type f -delete 2>/dev/null || true
find "$LOG_DIR" -type f -delete 2>/dev/null || true
find "$RUNTIME_DIR" -type f -delete 2>/dev/null || true

echo "[*] Scanning repository for likely secrets or personal identifiers"
if rg -n --hidden -S \
  "(BEGIN [A-Z ]+PRIVATE KEY|authorization:[[:space:]]*bearer[[:space:]]+[A-Za-z0-9._-]{20,}|bearer[[:space:]]+[A-Za-z0-9._-]{20,}|(api[_-]?key|token|secret|password|client[_-]?secret)[[:space:]]*[:=][[:space:]]*[\"']?[A-Za-z0-9._/+:-]{12,}|(tenant[_-]?id|subscription[_-]?id)[[:space:]]*[:=][[:space:]]*[\"']?[A-Fa-f0-9-]{16,})" \
  "$PROJECT_ROOT" \
  -g '!.env.example' \
  -g '!README.md' \
  -g '!scripts/prepare-public.sh' \
  -g '!app/providers/http.py' \
  -g '!app/engine.py' \
  -g '!app/workflows/incident_response.py' \
  -g '!examples/**' \
  -g '!logs/**' \
  -g '!output/**' \
  -g '!runtime/**' \
  -g '!web/node_modules/**'; then
  echo "[!] Review the matches above before publishing."
  exit 1
fi

echo "[*] Public release scrub completed"
