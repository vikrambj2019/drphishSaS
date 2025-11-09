# Repository Guidelines

## Project Structure & Module Organization
- Core application code lives in `mvp/`. `mvp/api/main.py` boots the FastAPI app and mounts routers defined in `mvp/api/routes.py`.
- Domain logic sits in `mvp/engine`, where selector, scheduler, response, and assignment modules manage phishing drills, telemetry, and LLM feedback.
- LLM integrations and prompts are in `mvp/ai`, while user-facing markdown content lives in `mvp/templates/*.md` and `mvp/modules/*.md`.
- Persisted sample data (JSON) stays under `mvp/data/`, shared automation scripts under `mvp/scripts/`, and the static admin dashboard under `mvp/admin/`.

## Build, Test, and Development Commands
- `python -m mvp.api.main` — Run the API with uvicorn’s autoreload; defaults to `PORT=8080`.
- `uvicorn mvp.api.main:app --reload --port 8080` — Alternative explicit entrypoint helpful for container processes.
- `python -m mvp.scripts.test_flow --base-url http://localhost:8080` — Exercise the end-to-end phishing flow; add `--user '{"id":"u_001",...}'` to target a specific profile.

## Coding Style & Naming Conventions
- Target Python 3.11+ (current bytecode was built with 3.13); use 4-space indentation, snake_case for modules/functions, and CapWords for Pydantic models.
- Keep functions short and typed; follow the patterns in `mvp/engine/*.py` by returning dictionaries instead of mutating shared globals.
- Run `ruff check .` or `black .` if available; match existing formatting even when those tools are absent.

## Testing Guidelines
- Prefer `pytest` for new unit coverage (`test_*.py` under `mvp/tests/`); skip heavy fixtures inside scripts.
- The interactive regression script `python -m mvp.scripts.test_flow` should pass before submitting; capture any console anomalies in the PR.
- When adding LLM logic, stub responses via dependency injection so automated tests do not hit external APIs.

## Commit & Pull Request Guidelines
- Git history is not bundled here; emulate the established `area: imperative summary` style (e.g., `engine: tighten telemetry fallbacks`) and keep scope focused.
- For PRs, include: purpose overview, API/test evidence (`python -m mvp.scripts.test_flow` output or screenshots), and linked Linear/Jira issues.
- Request review from security+backend owners when touching `mvp/engine/` or `mvp/ai/`; include risk/rollback notes for production operators.

## Environment & Security Notes
- Copy `mvp/.env.example` to `.env` and fill secrets such as `OPENAI_API_KEY`, `OPENAI_MODEL`, and email providers; never commit populated files.
- The runtime expects the repo-level `.env` at `/Users/vikrambandugula/Desktop/dexter/DrPhishSaaS/.env`; align local paths or update `load_env()` before deployment.
- Avoid storing real phishing telemetry in `mvp/data/`; scrub or anonymize samples before sharing branches.
