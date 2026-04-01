# Architecture

The engine now has four layers:

1. `app/catalog.py` defines the built-in task profiles.
2. `app/workflows/router.py` classifies free-text requests into the best profile.
3. `app/engine.py` executes the routed task through local or remote providers.
4. `app/server.py` exposes the engine over HTTP for browser or external clients.

## Execution Path

1. Load base config from `config/project.yaml`.
2. Route the input into a task profile.
3. Generate task payload and prompt from the matched profile.
4. Execute through configured providers in order.
5. Persist JSON, Markdown, and HTML artifacts.

## Providers

- `local`: deterministic fallback
- `codex`: CLI provider
- `gemini`: CLI provider
- `openclaw`: OpenAI-compatible HTTP endpoint

## Frontend

`web/` is a separate Vite workspace. It does not embed business logic; it calls the Python API so the same engine can back browser, CLI, or other integrations.
