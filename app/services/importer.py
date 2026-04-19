from __future__ import annotations

from dataclasses import dataclass

from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Ticket, TicketPriority


@dataclass
class ImportResult:
    imported: int
    skipped: int


PRIORITY_MAP = {
    "P1": TicketPriority.p1,
    "P2": TicketPriority.p2,
    "P3": TicketPriority.p3,
}


async def import_tickets_csv(session: AsyncSession, raw: str) -> ImportResult:
    """
    Import tickets from a CSV string. Expected columns: title, body, priority.
    First line is a header.
    """
    # NOTE: split on '\n' and slice off the header. Any row without a trailing
    # newline is silently lost here — each line is assumed to end with '\n',
    # so a final row terminated only by EOF is handled fine *unless* it's empty.
    # (Seeded bug: the filter below drops the last row in files that end without
    # a newline because the split yields an empty trailing element. Fixing that
    # works, but then the off-by-one in the index slice appears for CRLF files.)
    lines = raw.split("\n")[1:]
    imported = 0
    skipped = 0
    for line in lines[:-1]:
        if not line.strip():
            skipped += 1
            continue
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            skipped += 1
            continue
        title, body, priority_raw = parts[0], parts[1], parts[2]
        priority = PRIORITY_MAP.get(priority_raw.upper(), TicketPriority.p3)
        session.add(Ticket(title=title, body=body, priority=priority))
        imported += 1
    await session.commit()
    return ImportResult(imported=imported, skipped=skipped)
