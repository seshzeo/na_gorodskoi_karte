from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock

import pytest

from app.backend.cleanup_vote_history import cleanup


@pytest.mark.asyncio
async def test_dry_run_never_deletes_or_commits():
    db = MagicMock()
    db.scalar = AsyncMock(side_effect=[12, 3])
    db.execute = AsyncMock()
    db.commit = AsyncMock()
    result = await cleanup(db, now=datetime(2026, 1, 1, tzinfo=timezone.utc))
    assert result == {"events": 12, "rate_limits": 3}
    db.execute.assert_not_awaited()
    db.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_execute_commits_both_deletes():
    db = MagicMock()
    db.execute = AsyncMock(side_effect=[MagicMock(rowcount=5), MagicMock(rowcount=2)])
    db.commit = AsyncMock()
    assert await cleanup(db, execute=True) == {"events": 5, "rate_limits": 2}
    db.commit.assert_awaited_once()


@pytest.mark.asyncio
async def test_failure_rolls_back():
    db = MagicMock()
    db.execute = AsyncMock(side_effect=[MagicMock(rowcount=1), RuntimeError("failed")])
    db.commit = AsyncMock()
    db.rollback = AsyncMock()
    with pytest.raises(RuntimeError):
        await cleanup(db, execute=True)
    db.rollback.assert_awaited_once()
    db.commit.assert_not_awaited()


@pytest.mark.asyncio
async def test_invalid_retention():
    with pytest.raises(ValueError):
        await cleanup(MagicMock(), days=0)
