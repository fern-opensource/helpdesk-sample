# Helpdesk

A small support-ticket SaaS. FastAPI backend, SQLAlchemy, Postgres, pytest. Intentionally mid-sized and a little crusty — a realistic surface area for coding agents to work on.

## Stack

- Python 3.12
- FastAPI + Uvicorn
- SQLAlchemy 2.x (mostly — one module is still on the old `Query` API, see `AGENTS.md`)
- Postgres 15 (SQLite in tests)
- pytest + pytest-asyncio
- GitHub Actions CI

## Quick start

```bash
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Run tests:

```bash
uv run pytest
```

## Layout

```
app/
  main.py              FastAPI app factory, middleware wiring
  db.py                engine + session
  models.py            ORM models (oversized — split is on the backlog)
  auth.py              token + admin guard
  routes/
    tickets.py         CRUD + list + search
    users.py
    admin.py           admin-only stats
  services/
    importer.py        CSV → tickets
    sla.py             SLA calculation
    notifier.py        stub — logs only (no SMTP)
tests/
  conftest.py          DB fixtures, test client
  test_*.py
```

## Issues

Open issues on this repo describe known feature requests and bugs. They are intentionally varied in quality — some are precise, some are vague.

## Contributing

See `AGENTS.md` for conventions (that file is also what coding agents read at startup).
