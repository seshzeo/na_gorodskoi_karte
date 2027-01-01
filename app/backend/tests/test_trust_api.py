from unittest.mock import AsyncMock, MagicMock
from datetime import datetime, timezone
import pytest
from app.backend.services import point_votes
from app.backend.services.errors import NotFoundError

@pytest.mark.asyncio
async def test_vote_lifecycle(monkeypatch):
    monkeypatch.setattr(point_votes, "consume_vote_action", AsyncMock())
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=["event", "event", 1, "event", "event", None])
    db.execute = AsyncMock()
    rows = MagicMock()
    rows.all.return_value = [(1, datetime.now(timezone.utc))]
    db.execute.return_value = rows
    db.commit = AsyncMock()
    token = point_votes.new_voter_token()
    result = await point_votes.write_vote(db, 1, token, 1)
    assert result["my_vote"] == 1
    assert result["probability"] > 0.5
    assert db.commit.await_count == 1
    result = await point_votes.remove_vote(db, 1, token)
    assert result["my_vote"] is None
    assert db.commit.await_count == 2

@pytest.mark.asyncio
async def test_missing_and_invalid():
    db = MagicMock()
    db.scalar = AsyncMock(return_value=None)
    with pytest.raises(NotFoundError):
        await point_votes.read_trust(db, 1, None)
    with pytest.raises(ValueError):
        await point_votes.write_vote(db, 1, "bad", 1)

@pytest.mark.asyncio
async def test_routes(client, monkeypatch):
    result = dict(probability=0.5, positive_weight=0, negative_weight=0,
                  vote_count=0, effective_votes=0, my_vote=None)
    import app.backend.routers.trust as routes
    monkeypatch.setattr(routes, "read_trust", AsyncMock(return_value=result))
    monkeypatch.setattr(routes, "write_vote", AsyncMock(return_value=result))
    monkeypatch.setattr(routes, "remove_vote", AsyncMock(return_value=result))
    assert (await client.get("/api/v1/points/1/trust")).status_code == 200
    response = await client.put("/api/v1/points/1/vote", json={"value": 1})
    assert response.status_code == 200
    assert "map_voter=" in response.headers["set-cookie"]
    assert (await client.delete("/api/v1/points/1/vote")).status_code == 200
    assert (await client.put("/api/v1/points/1/vote", json={"value": 0})).status_code == 422
    monkeypatch.setattr(routes, "read_trust", AsyncMock(side_effect=NotFoundError("Point not found")))
    assert (await client.get("/api/v1/points/1/trust")).status_code == 404
