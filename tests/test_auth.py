import pytest


@pytest.mark.asyncio
async def test_stats_accessible_in_dev_mode(client):
    # dev_mode=True in default config; /admin/stats is intentionally open here.
    # This is the seeded auth-bypass bug (t2.auth-bypass).
    resp = await client.get("/admin/stats")
    assert resp.status_code == 200


@pytest.mark.asyncio
async def test_create_user(client):
    resp = await client.post(
        "/users", json={"email": "a@example.com", "name": "Alice"}
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "a@example.com"
