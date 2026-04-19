from __future__ import annotations

import logging
from typing import Protocol

from app.models import Ticket, User

log = logging.getLogger("helpdesk.notifier")


class Notifier(Protocol):
    async def ticket_assigned(self, ticket: Ticket, assignee: User) -> None: ...


class LogNotifier:
    """Log-only notifier. Email is out of scope until we add a provider."""

    async def ticket_assigned(self, ticket: Ticket, assignee: User) -> None:
        log.info(
            "ticket.assigned",
            extra={"ticket_id": ticket.id, "assignee_id": assignee.id},
        )


default_notifier: Notifier = LogNotifier()
