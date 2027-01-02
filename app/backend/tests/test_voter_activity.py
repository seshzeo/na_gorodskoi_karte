from unittest.mock import AsyncMock, MagicMock
import pytest
from app.backend.services.voter_activity import busy_voters


@pytest.mark.asyncio
async def test_busy_voters_result():
    db = MagicMock()
    row = MagicMock(voter_hash="a" * 64, points=12, actions=15)
    db.execute = AsyncMock(return_value=MagicMock(all=MagicMock(return_value=[row])))
    assert await busy_voters(db) == [{"voter_hash": "a" * 64, "points": 12, "actions": 15}]


@pytest.mark.asyncio
async def test_activity_endpoint(client, monkeypatch):
    import app.backend.routers.voter_activity as routes
    monkeypatch.setattr(routes, "busy_voters", AsyncMock(return_value=[]))
    response = await client.get("/api/v1/moderator/voter-activity")
    assert response.status_code == 200
    assert response.json() == {"window_minutes": 10, "items": []}
    assert (await client.get("/api/v1/moderator/voter-activity?limit=0")).status_code == 422


@pytest.mark.asyncio
async def test_activity_requires_moderator(anonymous_client):
    assert (await anonymous_client.get("/api/v1/moderator/voter-activity")).status_code in (401, 403)
