from fastapi import FastAPI

from app.db import Base, engine
from app.routes import admin, tickets, users


def create_app() -> FastAPI:
    app = FastAPI(title="Helpdesk", version="0.1.0")
    app.include_router(tickets.router)
    app.include_router(users.router)
    app.include_router(admin.router)

    @app.on_event("startup")
    async def _create_all() -> None:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
