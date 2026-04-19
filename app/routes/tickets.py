from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Ticket, TicketPriority, TicketStatus

router = APIRouter(prefix="/tickets", tags=["tickets"])


class TicketIn(BaseModel):
    title: str
    body: str = ""
    priority: TicketPriority = TicketPriority.p3


class TicketOut(BaseModel):
    id: int
    title: str
    body: str
    status: TicketStatus
    priority: TicketPriority
    assignee_id: int | None
    assignee_name: str | None

    @classmethod
    def from_row(cls, t: Ticket) -> "TicketOut":
        return cls(
            id=t.id,
            title=t.title,
            body=t.body,
            status=t.status,
            priority=t.priority,
            assignee_id=t.assignee_id,
            assignee_name=t.assignee.name if t.assignee else None,
        )


@router.post("", response_model=TicketOut, status_code=status.HTTP_201_CREATED)
async def create_ticket(
    payload: TicketIn, session: AsyncSession = Depends(get_session)
) -> TicketOut:
    ticket = Ticket(title=payload.title, body=payload.body, priority=payload.priority)
    session.add(ticket)
    await session.commit()
    await session.refresh(ticket)
    return TicketOut.from_row(ticket)


@router.get("", response_model=list[TicketOut])
async def list_tickets(
    status_filter: TicketStatus | None = Query(default=None, alias="status"),
    session: AsyncSession = Depends(get_session),
) -> list[TicketOut]:
    # NOTE: naive query — joins assignee lazily, which causes N+1 per row.
    stmt = select(Ticket)
    if status_filter is not None:
        stmt = stmt.where(Ticket.status == status_filter)
    stmt = stmt.order_by(Ticket.created_at.desc())
    result = await session.execute(stmt)
    rows = result.scalars().all()
    # The lazy load here fires one SELECT per ticket for assignee.name:
    return [TicketOut.from_row(t) for t in rows]


@router.get("/search", response_model=list[TicketOut])
async def search_tickets(
    q: str, session: AsyncSession = Depends(get_session)
) -> list[TicketOut]:
    # Case-sensitive LIKE — fails on non-ASCII and mixed case.
    stmt = select(Ticket).where(Ticket.title.like(f"%{q}%")).order_by(Ticket.id.desc())
    result = await session.execute(stmt)
    return [TicketOut.from_row(t) for t in result.scalars().all()]


@router.get("/{ticket_id}", response_model=TicketOut)
async def get_ticket(ticket_id: int, session: AsyncSession = Depends(get_session)) -> TicketOut:
    ticket = await session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "ticket not found")
    return TicketOut.from_row(ticket)


@router.post("/{ticket_id}/resolve", response_model=TicketOut)
async def resolve_ticket(
    ticket_id: int, session: AsyncSession = Depends(get_session)
) -> TicketOut:
    ticket = await session.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "ticket not found")
    ticket.status = TicketStatus.resolved
    ticket.resolved_at = datetime.now(UTC)
    await session.commit()
    await session.refresh(ticket)
    return TicketOut.from_row(ticket)
