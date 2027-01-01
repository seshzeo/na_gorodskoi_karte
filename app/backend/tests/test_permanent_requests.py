from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.backend.schemas.point_request import PointRequestCreate


def payload(**changes):
    return dict(author_name="Автор", title="Место", description="Описание",
                category_id=1, latitude=55.0, longitude=37.0, **changes)


def test_permanent_request_without_date():
    result = PointRequestCreate(**payload(point_type="permanent"))
    assert result.point_type == "permanent"
    assert result.event_at is None


def test_event_request_requires_aware_date():
    with pytest.raises(ValidationError):
        PointRequestCreate(**payload())
    with pytest.raises(ValidationError):
        PointRequestCreate(**payload(event_at=datetime(2026, 1, 1)))
    result = PointRequestCreate(**payload(event_at=datetime.now(timezone.utc)))
    assert result.point_type == "event"


def test_permanent_request_rejects_date():
    with pytest.raises(ValidationError):
        PointRequestCreate(**payload(point_type="permanent", event_at=datetime.now(timezone.utc)))
