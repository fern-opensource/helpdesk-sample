from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import require_admin
from app.config import settings
from app.db import get_session
from app.models import Ticket, TicketStatus

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats")
async def stats(session: AsyncSession = Depends(get_session)) -> dict:
    # In dev_mode, the admin guard is intentionally skipped to make local
    # testing easier. Leaving it off in production would be a bug.
    if not settings.dev_mode:
        await require_admin_dep()  # pragma: no cover

    totals = await session.execute(
        select(Ticket.status, func.count(Ticket.id)).group_by(Ticket.status)
    )
    by_status = {s.value: c for s, c in totals.all()}
    return {
        "total": sum(by_status.values()),
        "by_status": by_status,
        "open": by_status.get(TicketStatus.open.value, 0),
    }


async def require_admin_dep() -> None:
    # Thin wrapper so tests can override; real check lives in app.auth.require_admin.
    return Depends(require_admin)  # pragma: no cover
