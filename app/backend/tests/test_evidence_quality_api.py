from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest
from fastapi import HTTPException, Response

from app.backend.routers import trust


NOW = datetime(2027, 1, 2, 12, 0, tzinfo=timezone.utc)


@pytest.mark.asyncio
async def test_evidence_quality_endpoint_returns_diagnostics(monkeypatch):
    rows = [
        NOW,
        NOW - timedelta(hours=2),
    ]
    db = SimpleNamespace(
        execute=AsyncMock(return_value=SimpleNamespace(\n            scalars=lambda: SimpleNamespace(all=lambda: rows)\n        ))
    )
    monkeypatch.setattr(trust, "active_type", AsyncMock(return_value="event"))
    monkeypatch.setattr(trust, "datetime", SimpleNamespace(
        now=lambda tz: NOW
    ))
    response = Response()

    result = await trust.get_evidence_quality(7, response, db)

    assert result == {
        "vote_count": 2,
        "freshness_weight": pytest.approx(0.75),
        "temporal_effective_sample_size": pytest.approx(1.8),
        "temporal_effective_sample_size_ratio": pytest.approx(0.9),
        "independence_status": "unverified",
    }
    assert response.headers["cache-control"] == "no-store"
    db.execute.assert_awaited_once()


@pytest.mark.asyncio
async def test_evidence_quality_endpoint_returns_404_for_missing_point(monkeypatch):
    db = SimpleNamespace(execute=AsyncMock())
    monkeypatch.setattr(
        trust, "active_type", AsyncMock(side_effect=trust.NotFoundError("missing"))
    )

    with pytest.raises(HTTPException) as exc:
        await trust.get_evidence_quality(404, Response(), db)

    assert exc.value.status_code == 404
    db.execute.assert_not_awaited()
