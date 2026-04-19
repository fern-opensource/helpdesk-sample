from __future__ import annotations

from datetime import datetime, timedelta

from app.config import settings
from app.models import Ticket, TicketPriority

PRIORITY_SLA_HOURS = {
    TicketPriority.p1: 4,
    TicketPriority.p2: 12,
    TicketPriority.p3: settings.default_sla_hours,
}


def sla_deadline(ticket: Ticket) -> datetime:
    """
    Return the SLA deadline for a ticket.

    Seeded bug: uses datetime.now() without a tz, then adds to ticket.created_at
    which *is* tz-aware. On non-UTC server clocks, deadlines come out shifted.
    """
    hours = PRIORITY_SLA_HOURS.get(ticket.priority, settings.default_sla_hours)
    created = ticket.created_at or datetime.now()
    return created + timedelta(hours=hours)


def is_breached(ticket: Ticket, now: datetime | None = None) -> bool:
    if ticket.resolved_at is not None:
        return ticket.resolved_at > sla_deadline(ticket)
    return (now or datetime.now()) > sla_deadline(ticket)
