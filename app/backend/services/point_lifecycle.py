"""Public visibility policy for time-limited events.

event_at is the start time, not an end time. Expiry is derived, never
destructive: moderator archive state and historical records remain intact.
"""
from datetime import datetime, timedelta
from typing import Literal

from sqlalchemy import and_, or_

from app.backend.models.point import Point

EVENT_LIFETIME = timedelta(hours=24)


def point_lifecycle(point_type: str, event_at: datetime | None, now: datetime) -> Literal["scheduled", "active", "expired"]:
    if now.utcoffset() is None:
        raise ValueError("now must be timezone aware")
    if point_type == "permanent":
        return "active"
    if point_type != "event" or event_at is None or event_at.utcoffset() is None:
        raise ValueError("event requires a timezone-aware start")
    if now < event_at:
        return "scheduled"
    return "expired" if now >= event_at + EVENT_LIFETIME else "active"


def visible_points(now: datetime):
    """Include scheduled events; exclude expired events from public map lists."""
    if now.utcoffset() is None:
        raise ValueError("now must be timezone aware")
    return or_(
        Point.point_type == "permanent",
        and_(Point.point_type == "event", Point.event_at > now - EVENT_LIFETIME),
    )
