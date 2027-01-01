"""Atomic fixed-window limit per browser token, shared across API workers."""
from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

async def consume_vote_action(db: AsyncSession, voter_hash: str) -> None:
    result = await db.execute(text("""
        INSERT INTO vote_rate_limits (voter_hash, window_start, actions)
        VALUES (:voter_hash, now(), 1)
        ON CONFLICT (voter_hash) DO UPDATE SET
          window_start = CASE WHEN vote_rate_limits.window_start <= now() - interval '1 minute'
                              THEN now() ELSE vote_rate_limits.window_start END,
          actions = CASE WHEN vote_rate_limits.window_start <= now() - interval '1 minute'
                         THEN 1 ELSE vote_rate_limits.actions + 1 END
        WHERE vote_rate_limits.window_start <= now() - interval '1 minute'
           OR vote_rate_limits.actions < 20
        RETURNING actions
    """), {"voter_hash": voter_hash})
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=429, detail="Too many vote actions; retry in one minute",
                            headers={"Retry-After": "60"})
