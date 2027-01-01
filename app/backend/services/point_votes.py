"""One current vote per browser token and point."""
import hashlib
import secrets
from dataclasses import asdict
from datetime import datetime, timezone
from sqlalchemy import delete, func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.services.vote_events import record_vote_event
from app.backend.services.vote_limits import consume_vote_action
from app.backend.models.point import Point
from app.backend.models.point_vote import PointVote
from app.backend.services.errors import NotFoundError
from app.backend.services.trust import calculate_trust

def voter_hash(token: str | None) -> str | None:
    if not token or len(token) != 64 or any(c not in "0123456789abcdef" for c in token):
        return None
    return hashlib.sha256(token.encode("ascii")).hexdigest()

def new_voter_token() -> str:
    return secrets.token_hex(32)

async def active_type(db: AsyncSession, point_id: int) -> str:
    point_type = await db.scalar(select(Point.point_type).where(
        Point.id == point_id, Point.is_active.is_(True)))
    if point_type is None:
        raise NotFoundError("Point not found")
    return point_type

async def read_trust(db: AsyncSession, point_id: int, token: str | None):
    point_type = await active_type(db, point_id)
    rows = (await db.execute(select(PointVote.value, PointVote.voted_at).where(
        PointVote.point_id == point_id))).all()
    result = asdict(calculate_trust(rows, point_type=point_type, now=datetime.now(timezone.utc)))
    digest = voter_hash(token)
    result["my_vote"] = None
    if digest:
        result["my_vote"] = await db.scalar(select(PointVote.value).where(
            PointVote.point_id == point_id, PointVote.voter_hash == digest))
    return result

async def write_vote(db: AsyncSession, point_id: int, token: str, value: int):
    digest = voter_hash(token)
    if digest is None or value not in (-1, 1):
        raise ValueError("invalid vote")
    await active_type(db, point_id)
    stmt = insert(PointVote).values(point_id=point_id, voter_hash=digest, value=value)
    # Repeating the same vote must not refresh its age.
    stmt = stmt.on_conflict_do_update(
        index_elements=[PointVote.point_id, PointVote.voter_hash],
        set_={"value": value, "voted_at": func.now()}, where=PointVote.value != value)
    await consume_vote_action(db, digest)
    await db.execute(stmt)
    record_vote_event(db, point_id, digest, value)
    await db.commit()
    return await read_trust(db, point_id, token)

async def remove_vote(db: AsyncSession, point_id: int, token: str | None):
    await active_type(db, point_id)
    digest = voter_hash(token)
    if digest:
        await consume_vote_action(db, digest)
        await db.execute(delete(PointVote).where(
            PointVote.point_id == point_id, PointVote.voter_hash == digest))
        record_vote_event(db, point_id, digest, None)
        await db.commit()
    return await read_trust(db, point_id, token)
