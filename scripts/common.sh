#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
export PROJECT_ROOT
export CONFIG_DIR="$PROJECT_ROOT/config"
export OUTPUT_DIR="$PROJECT_ROOT/output"
export LOG_DIR="$PROJECT_ROOT/logs"
export RUNTIME_DIR="$PROJECT_ROOT/runtime"
export SESSION_DIR="$RUNTIME_DIR/sessions"
mkdir -p "$OUTPUT_DIR" "$LOG_DIR" "$SESSION_DIR"
