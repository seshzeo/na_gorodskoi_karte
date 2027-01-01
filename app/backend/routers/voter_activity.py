from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.core.database import get_db
from app.backend.core.security import require_moderator
from app.backend.services.voter_activity import busy_voters

router = APIRouter(prefix="/moderator/voter-activity", tags=["moderator voter activity"])


class VoterActivity(BaseModel):
    voter_hash: str
    points: int
    actions: int


class VoterActivityPage(BaseModel):
    window_minutes: int
    items: list[VoterActivity]


@router.get("", response_model=VoterActivityPage)
async def list_voter_activity(limit: int = Query(default=100, ge=1, le=200),
                              db: AsyncSession = Depends(get_db),
                              moderator_id: str = Depends(require_moderator)):
    return {"window_minutes": 10, "items": await busy_voters(db, limit)}
