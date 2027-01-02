from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select
from sqlalchemy.dialects import postgresql

from app.backend.models.point import Point
from app.backend.services.point_lifecycle import EVENT_LIFETIME, point_lifecycle, visible_points

NOW = datetime(2026, 1, 1, tzinfo=timezone.utc)


def test_event_boundaries_and_permanent():
    assert point_lifecycle("event", NOW + timedelta(seconds=1), NOW) == "scheduled"
    assert point_lifecycle("event", NOW, NOW) == "active"
    assert point_lifecycle("event", NOW - EVENT_LIFETIME + timedelta(microseconds=1), NOW) == "active"
    assert point_lifecycle("event", NOW - EVENT_LIFETIME, NOW) == "expired"
    assert point_lifecycle("permanent", None, NOW) == "active"


def test_invalid_dates_and_type():
    with pytest.raises(ValueError):
        point_lifecycle("event", None, NOW)
    with pytest.raises(ValueError):
        point_lifecycle("event", NOW.replace(tzinfo=None), NOW)
    with pytest.raises(ValueError):
        point_lifecycle("permanent", None, NOW.replace(tzinfo=None))
    with pytest.raises(ValueError):
        point_lifecycle("unknown", None, NOW)
    with pytest.raises(ValueError):
        visible_points(NOW.replace(tzinfo=None))


def test_visibility_sql_uses_same_expiry_boundary():
    compiled = select(Point.id).where(visible_points(NOW)).compile(dialect=postgresql.dialect())
    assert "event_at >" in str(compiled)
    assert NOW - EVENT_LIFETIME in compiled.params.values()
