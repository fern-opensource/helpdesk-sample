import pytest


@pytest.mark.asyncio
async def test_create_and_get_ticket(client):
    resp = await client.post("/tickets", json={"title": "printer broken", "body": "it's broken"})
    assert resp.status_code == 201
    tid = resp.json()["id"]

    got = await client.get(f"/tickets/{tid}")
    assert got.status_code == 200
    assert got.json()["title"] == "printer broken"


@pytest.mark.asyncio
async def test_list_tickets_filters_by_status(client):
    await client.post("/tickets", json={"title": "one"})
    await client.post("/tickets", json={"title": "two"})
    resp = await client.get("/tickets?status=open")
    assert resp.status_code == 200
    assert len(resp.json()) == 2


@pytest.mark.asyncio
async def test_resolve_ticket(client):
    resp = await client.post("/tickets", json={"title": "resolve me"})
    tid = resp.json()["id"]
    r = await client.post(f"/tickets/{tid}/resolve")
    assert r.status_code == 200
    assert r.json()["status"] == "resolved"
