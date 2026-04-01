# Migration Notes

## From C3PO-Osinter

- Prompt-first execution model
- Versioned markdown prompts
- Context bootstrap concept via an init/fetch workflow
- Operator-focused orchestration language

## From C3PO-shodan

- Deterministic local collection and rendering pattern
- Structured JSON outputs
- HTML report generation as a first-class artifact
- Root-centric path handling and best-effort tool detection

## Improvements

- Unified Python application core
- Explicit provider adapter interface
- Retry policy abstraction
- Typed error taxonomy
- Secure local session artifact storage
- Multi-mode workflow scaffold
- Cleaner separation between bootstrap, business logic, and reporting

## Intentional Changes

- No hard dependency on remote context refresh
- No fixed offensive workflow
- No monolithic shell orchestration
- No silent fallback behavior
