#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/common.sh"

prompt() {
  local label="$1"
  local default_value="${2:-}"
  local answer=""
  if [ -n "$default_value" ]; then
    read -r -p "$label [$default_value]: " answer
    echo "${answer:-$default_value}"
  else
    read -r -p "$label: " answer
    echo "$answer"
  fi
}

project_name="$(prompt 'Project/use-case name' 'unified-analysis')"
context="$(prompt 'Context description' '')"
problem="$(prompt 'Problem statement' '')"
expected_output="$(prompt 'Expected final result' 'structured summary')"
goal="$(prompt 'Workflow goal' 'assist analysis')"
input_mode="$(prompt 'Input mode (domain|single file|multiple log files in current path|directory|free-text prompt|custom)' 'free-text prompt')"
provider_choice="$(prompt 'Providers (codex|gemini|both|local)' 'local')"
tool_choice="$(prompt 'Tools to enable comma-separated (curl,jq,python3,nmap,nuclei)' 'curl,jq,python3')"
oauth_needed="$(prompt 'OAuth/copy-paste login needed? (y/n)' 'n')"

providers="local"
case "$provider_choice" in
  codex) providers="codex" ;;
  gemini) providers="gemini" ;;
  both) providers="codex,gemini" ;;
  local) providers="local" ;;
esac

cat > "$CONFIG_DIR/project.yaml" <<EOF
project_name: "$project_name"
default_mode: "generic"
context: "$context"
problem: "$problem"
expected_output: "$expected_output"
goal: "$goal"
input_mode: "$input_mode"
providers: "$providers"
tools: "$tool_choice"
oauth_needed: "$oauth_needed"
EOF

cat > "$RUNTIME_DIR/sessions/operator-session.json" <<EOF
{
  "project_name": "$(printf %s "$project_name")",
  "context": "$(printf %s "$context")",
  "problem": "$(printf %s "$problem")",
  "expected_output": "$(printf %s "$expected_output")",
  "goal": "$(printf %s "$goal")",
  "input_mode": "$(printf %s "$input_mode")",
  "providers": "$(printf %s "$providers")",
  "tools": "$(printf %s "$tool_choice")"
}
EOF
chmod 600 "$RUNTIME_DIR/sessions/operator-session.json"

echo "[*] Saved configuration to $CONFIG_DIR/project.yaml"
echo "[*] Saved session to $RUNTIME_DIR/sessions/operator-session.json"
echo "[*] Summary:"
echo "    project=$project_name"
echo "    mode=$input_mode"
echo "    providers=$providers"
echo "    tools=$tool_choice"
if [ "$oauth_needed" = "y" ]; then
  echo "[*] OAuth flow is provider-specific and should be completed by the matching CLI."
  echo "[*] Store callback material under runtime/sessions only after validating it."
fi
