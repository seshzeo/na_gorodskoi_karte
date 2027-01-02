"""Bounded retention for vote audit events and expired rate-limit windows.

Run explicitly: python -m app.backend.cleanup_vote_history --help
Dry run by default. Current votes and moderator audit logs are never deleted.
"""
import argparse
import asyncio
from datetime import datetime, timedelta, timezone

from sqlalchemy import delete, func, select

from app.backend.core.database import AsyncSessionLocal
from app.backend.models.vote_event import VoteEvent
from app.backend.models.vote_rate_limit import VoteRateLimit


async def cleanup(db, *, days: int = 30, execute: bool = False, now=None):
    if days < 1:
        raise ValueError("days must be at least 1")
    now = now or datetime.now(timezone.utc)
    cutoff = now - timedelta(days=days)
    # Never remove a live rate-limit window, even if policy changes later.
    limit_cutoff = min(cutoff, now - timedelta(minutes=1))
    events = VoteEvent.created_at < cutoff
    limits = VoteRateLimit.window_start < limit_cutoff
    if not execute:
        return {
            "events": await db.scalar(select(func.count()).select_from(VoteEvent).where(events)),
            "rate_limits": await db.scalar(select(func.count()).select_from(VoteRateLimit).where(limits)),
        }
    try:
        event_result = await db.execute(delete(VoteEvent).where(events))
        limit_result = await db.execute(delete(VoteRateLimit).where(limits))
        await db.commit()
        return {"events": event_result.rowcount, "rate_limits": limit_result.rowcount}
    except Exception:
        await db.rollback()
        raise


async def main():
    parser = argparse.ArgumentParser(description="Clean old vote history; dry run by default")
    parser.add_argument("--days", type=int, default=30)
    parser.add_argument("--execute", action="store_true", help="Permanently delete eligible rows")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be at least 1")
    async with AsyncSessionLocal() as db:
        result = await cleanup(db, days=args.days, execute=args.execute)
    print(("Deleted" if args.execute else "Would delete"), result)


if __name__ == "__main__":
    asyncio.run(main())
