# QuantForge App

This folder will contain the interactive QuantForge application: dashboard views, trading controls, configuration screens, and eventually paper-trading workflows.

The application technology and detailed product design are intentionally undecided. Keep this scaffold framework-neutral until the dashboard requirements and interaction model are discussed.

## Planned areas

- `frontend/` — dashboard UI and user interactions
- `backend/` — app-facing API and orchestration layer
- `shared/` — shared schemas, contracts, and configuration types
- `assets/` — app-specific static assets
- `tests/` — application-level tests

The app must default to simulation or paper trading. Any future live-trading capability should be isolated behind explicit configuration and safety checks.
