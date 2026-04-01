# Unified Template Engine

This project is now a reusable all-rounder base for custom apps. It routes different request types into task profiles, supports local and remote providers, exposes an HTTP API, and includes a separate npm frontend workspace.

## What It Can Be Built Into

- Incident-response assistant for sign-in and auth log review
- Entra and Microsoft implementation helper
- Career and research assistant
- Market and watchlist research tool
- Web app planning and scaffolding assistant
- Android app planning assistant
- General custom-app starter for local or OpenClaw-backed deployments

## Core Features

- Profile catalog for reusable workflows
- Automatic task routing from free-text input
- Local CLI providers plus OpenClaw/OpenAI-compatible HTTP provider
- JSON, Markdown, and HTML output artifacts
- HTTP API for UI integrations
- Vite-based frontend workspace in `web/`

## Quick Start

```bash
./scripts/init.sh
./scripts/run.sh --input "How do I implement MFA in Entra for contractors?"
python3 -m app.server --host 127.0.0.1 --port 8787
```

## OpenClaw Compatibility

Set the engine to use an OpenAI-compatible endpoint:

```bash
cp .env.example .env
export OPENCLAW_BASE_URL="http://127.0.0.1:8000/v1"
export OPENCLAW_MODEL="openclaw"
export OPENCLAW_API_KEY=""
./scripts/run.sh --input "Analyze these sign-in logs and tell me if the user is compromised"
```

The provider name in `config/project.yaml` is `openclaw`.

## API

- `GET /health`
- `GET /api/catalog`
- `POST /api/run`

Example:

```bash
curl -s http://127.0.0.1:8787/api/catalog | jq
curl -s http://127.0.0.1:8787/api/run \
  -H 'content-type: application/json' \
  -d '{"input":"Make a nice npm web app with TypeScript and JavaScript"}' | jq
```

## Public Git Upload Checklist

Before publishing the repository:

```bash
chmod +x scripts/prepare-public.sh
./scripts/prepare-public.sh
```

This removes generated logs, output artifacts, and runtime session files, then scans the repo for common secret patterns. Keep real credentials only in local `.env` files or external secret stores, never in tracked config.

## Frontend Workspace

The `web/` directory contains a Vite app that talks to the Python API.

```bash
cd web
npm install
npm run dev
```

## Outputs

- JSON run record in `output/`
- Markdown report in `output/`
- HTML report in `output/`
- Runtime session metadata in `runtime/sessions/`
