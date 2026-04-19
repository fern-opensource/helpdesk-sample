import pytest
from sqlalchemy import func, select

from app.models import Ticket
from app.services.importer import import_tickets_csv

GOOD_CSV = """title,body,priority
printer jammed,floor 3,P2
wifi slow,conference room,P3
vpn broken,remote,P1
"""


@pytest.mark.asyncio
async def test_import_basic(session):
    res = await import_tickets_csv(session, GOOD_CSV)
    assert res.imported == 3
    count = await session.execute(select(func.count(Ticket.id)))
    assert count.scalar() == 3


@pytest.mark.asyncio
async def test_import_handles_blank_lines(session):
    csv = GOOD_CSV + "\n\n"
    res = await import_tickets_csv(session, csv)
    # Blank rows are counted as skipped, not imported.
    assert res.imported == 3
