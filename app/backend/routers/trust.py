from dataclasses import asdict
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.backend.models.point_vote import PointVote
from app.backend.core.config import settings
from app.backend.core.database import get_db
from app.backend.schemas.trust import TrustRead, VoteWrite
from app.backend.schemas.evidence_quality import EvidenceQualityRead
from app.backend.services.errors import NotFoundError
from app.backend.services.point_votes import active_type, new_voter_token, read_trust, remove_vote, voter_hash, write_vote
from app.backend.services.evidence_quality import calculate_evidence_quality

router = APIRouter(prefix="/points", tags=["point trust"])
COOKIE = "map_voter"

@router.get("/{point_id}/trust", response_model=TrustRead)
async def get_trust(point_id: int, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"
    try:
        return await read_trust(db, point_id, request.cookies.get(COOKIE))
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

@router.get("/{point_id}/evidence-quality", response_model=EvidenceQualityRead)
async def get_evidence_quality(point_id: int, response: Response,
                               db: AsyncSession = Depends(get_db)):
    """Return descriptive evidence diagnostics, not a probability or abuse verdict."""
    response.headers["Cache-Control"] = "no-store"
    try:
        point_type = await active_type(db, point_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    rows = (await db.execute(select(PointVote.voter_hash, PointVote.voted_at).where(
        PointVote.point_id == point_id))).all()
    result = calculate_evidence_quality(
        rows, point_type=point_type, now=datetime.now(timezone.utc))
    return asdict(result)


@router.put("/{point_id}/vote", response_model=TrustRead)
async def vote(point_id: int, payload: VoteWrite, request: Request, response: Response,
               db: AsyncSession = Depends(get_db)):
    token = request.cookies.get(COOKIE)
    if voter_hash(token) is None:
        token = new_voter_token()
    try:
        result = await write_vote(db, point_id, token, payload.value)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    response.headers["Cache-Control"] = "no-store"
    response.set_cookie(COOKIE, token, max_age=365 * 86400, httponly=True,
                        secure=settings.session_cookie_secure, samesite="lax", path="/")
    return result

@router.delete("/{point_id}/vote", response_model=TrustRead)
async def unvote(point_id: int, request: Request, response: Response, db: AsyncSession = Depends(get_db)):
    response.headers["Cache-Control"] = "no-store"
    try:
        return await remove_vote(db, point_id, request.cookies.get(COOKIE))
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
