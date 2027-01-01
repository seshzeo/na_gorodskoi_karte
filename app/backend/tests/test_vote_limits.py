from unittest.mock import AsyncMock, MagicMock
import pytest
from fastapi import HTTPException
from app.backend.services.vote_limits import consume_vote_action

@pytest.mark.asyncio
async def test_vote_limit_allows_and_rejects():
    db = MagicMock()
    result = MagicMock()
    result.scalar_one_or_none.return_value = 1
    db.execute = AsyncMock(return_value=result)
    await consume_vote_action(db, "a" * 64)
    result.scalar_one_or_none.return_value = None
    with pytest.raises(HTTPException) as exc:
        await consume_vote_action(db, "a" * 64)
    assert exc.value.status_code == 429
    assert exc.value.headers["Retry-After"] == "60"
