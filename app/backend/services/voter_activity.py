"""Cross-point activity signals for moderator review, not identity verification."""
from sqlalchemy import func, select, text
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.models.vote_event import VoteEvent


async def busy_voters(db: AsyncSession, limit: int = 100):
    points = func.count(func.distinct(VoteEvent.point_id))
    actions = func.count()
    stmt = (select(VoteEvent.voter_hash, points.label("points"), actions.label("actions"))
            .where(VoteEvent.created_at >= func.now() - text("interval '10 minutes'"),
                   VoteEvent.created_at <= func.now())
            .group_by(VoteEvent.voter_hash)
            .having(points >= 10)
            .order_by(points.desc(), actions.desc(), VoteEvent.voter_hash)
            .limit(limit))
    rows = (await db.execute(stmt)).all()
    return [{"voter_hash": r.voter_hash, "points": r.points, "actions": r.actions} for r in rows]
