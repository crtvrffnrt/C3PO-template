# Architecture

The unified template is organized around three responsibilities:

- bootstrap and operator setup in `scripts/`
- execution and resilience in `app/`
- report rendering and durable artifacts in `output/` and `runtime/`

The project merges two execution styles:

- prompt-driven stages from `C3PO-Osinter`
- deterministic local collection and HTML/report rendering from `C3PO-shodan`

Provider execution is mediated through adapters so the template can fall back from online CLIs to local-only analysis without changing workflow code.
