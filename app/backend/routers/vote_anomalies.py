from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Literal
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.core.database import get_db
from app.backend.core.security import require_moderator
from app.backend.services.vote_anomalies import recent_vote_anomalies, WINDOW_MINUTES

router = APIRouter(prefix="/moderator/vote-anomalies", tags=["moderator vote anomalies"])


class VoteAnomaly(BaseModel):
    point_id: int
    positive: int
    negative: int
    total: int
    agreement: float
    direction: Literal["positive", "negative"]


class VoteAnomalyPage(BaseModel):
    window_minutes: int
    items: list[VoteAnomaly]


@router.get("", response_model=VoteAnomalyPage)
async def list_vote_anomalies(limit: int = Query(default=100, ge=1, le=200),
                              db: AsyncSession = Depends(get_db),
                              moderator_id: str = Depends(require_moderator)):
    return {"window_minutes": WINDOW_MINUTES, "items": await recent_vote_anomalies(db, limit)}
