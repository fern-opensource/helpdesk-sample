# AGENTS.md

Instructions for any coding agent (Open SWE, Claude Code, Cursor, etc.) working on this repo.

## Project

Helpdesk — a support-ticket SaaS. FastAPI + SQLAlchemy + Postgres (SQLite in tests).

## How to run

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

## How to test

```bash
uv run pytest
```

CI runs `uv run pytest -q` plus `ruff check app tests`. Your PR needs both to be green.

## Conventions

- **Formatting / lint:** `ruff`. Config in `pyproject.toml`. Do not reformat unrelated code.
- **Types:** new code should have type hints. We do not run mypy in CI yet.
- **Imports:** absolute, from `app.…`. No relative imports.
- **Async:** route handlers are `async def`. Database calls go through `AsyncSession` from `app.db`.
- **Tests:** one file per module under test. Use the `client` and `session` fixtures from `conftest.py`.
- **Migrations:** any model change needs an Alembic migration. Do not edit existing migrations; add a new one.

## Non-obvious things

- `app/models.py` is oversized. A split into one-file-per-model is on the backlog; **do not split it incidentally** as part of an unrelated change.
- `app/services/sla.py` is the only module that still uses the SQLAlchemy 1.x `Query` API. A migration to 2.0 `select()` is also on the backlog; same rule — don't do it incidentally.
- `app/services/notifier.py` is a deliberate stub. Email is log-only. Do not pull in `smtplib` or an email provider without opening an issue first.
- All timestamps stored as UTC. Surface-layer formatting is the caller's job.
- Admin-only routes go through `Depends(require_admin)` from `app/auth.py`. If you add an admin-looking route, use that dep.

## Scope guardrails

- Keep PRs tight. Prefer 2 small PRs over 1 big one.
- Do not touch CI config (`.github/workflows/`) unless the task explicitly asks.
- Do not add dependencies without a line in the PR description justifying it.

## Out of scope

- Frontend work — a React frontend is on the backlog but not in this repo yet.
- Deployment / Terraform — there's a placeholder doc, no real infra.
