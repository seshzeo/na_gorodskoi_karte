"""Accepted action history, written in the same transaction as the vote."""
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.models.vote_event import VoteEvent


def record_vote_event(db: AsyncSession, point_id: int, voter_hash: str, value: int | None) -> None:
    db.add(VoteEvent(point_id=point_id, voter_hash=voter_hash, value=value))
