"""Review signals, not proof of abuse. Never modifies trust or votes."""
from sqlalchemy import case, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.models.point import Point
from app.backend.models.point_vote import PointVote

WINDOW_MINUTES = 10
MIN_VOTES = 10
MIN_AGREEMENT = 0.9


def is_suspicious(positive: int, negative: int) -> bool:
    total = positive + negative
    return total >= MIN_VOTES and max(positive, negative) / total >= MIN_AGREEMENT


async def recent_vote_anomalies(db: AsyncSession, limit: int = 100):
    # Current votes only: deleted votes and earlier changes are not an event log.
    positive = func.sum(case((PointVote.value == 1, 1), else_=0))
    negative = func.sum(case((PointVote.value == -1, 1), else_=0))
    total = func.count()
    stmt = (
        select(PointVote.point_id, positive.label("positive"), negative.label("negative"),
               total.label("total"))
        .join(Point, Point.id == PointVote.point_id)
        .where(Point.is_active.is_(True),
               PointVote.voted_at >= func.now() - text("interval '10 minutes'"),
               PointVote.voted_at <= func.now())
        .group_by(PointVote.point_id)
        .having(total >= MIN_VOTES)
        .having(func.greatest(positive, negative) >= total * MIN_AGREEMENT)
        .order_by(total.desc(), PointVote.point_id)
        .limit(limit)
    )
    rows = (await db.execute(stmt)).all()
    return [{"point_id": r.point_id, "positive": r.positive, "negative": r.negative,
             "total": r.total, "agreement": max(r.positive, r.negative) / r.total,
             "direction": "positive" if r.positive > r.negative else "negative"}
            for r in rows]
