from datetime import UTC, datetime, timedelta

from app.models import Ticket, TicketPriority
from app.services.sla import is_breached, sla_deadline


def _ticket(priority=TicketPriority.p3, created=None):
    t = Ticket(title="t", body="", priority=priority)
    t.created_at = created or datetime(2026, 1, 1, 12, 0, tzinfo=UTC)
    return t


def test_deadline_p1():
    t = _ticket(priority=TicketPriority.p1)
    assert sla_deadline(t) == t.created_at + timedelta(hours=4)


def test_not_breached_just_created():
    t = _ticket()
    now = t.created_at + timedelta(minutes=5)
    assert not is_breached(t, now=now)


def test_breached_after_deadline():
    t = _ticket(priority=TicketPriority.p1)
    now = t.created_at + timedelta(hours=5)
    assert is_breached(t, now=now)
