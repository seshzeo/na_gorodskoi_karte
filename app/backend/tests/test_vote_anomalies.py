from unittest.mock import AsyncMock, MagicMock
import pytest
from app.backend.services.vote_anomalies import is_suspicious, recent_vote_anomalies


@pytest.mark.parametrize("positive,negative,expected", [
    (0, 0, False), (9, 0, False), (10, 0, True), (9, 1, True),
    (8, 2, False), (1, 9, True), (0, 10, True), (10, 10, False),
])
def test_threshold(positive, negative, expected):
    assert is_suspicious(positive, negative) is expected


@pytest.mark.asyncio
async def test_anomaly_results():
    db = MagicMock()
    row = MagicMock(point_id=7, positive=9, negative=1, total=10)
    db.execute = AsyncMock(return_value=MagicMock(all=MagicMock(return_value=[row])))
    assert await recent_vote_anomalies(db) == [
        {"point_id": 7, "positive": 9, "negative": 1, "total": 10,
         "agreement": 0.9, "direction": "positive"}]
    db.commit.assert_not_called()
