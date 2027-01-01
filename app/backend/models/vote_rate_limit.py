from datetime import datetime
from sqlalchemy import CheckConstraint, DateTime, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from app.backend.models.base import Base

class VoteRateLimit(Base):
    __tablename__ = "vote_rate_limits"
    __table_args__ = (
        CheckConstraint("actions > 0", name="ck_vote_rate_limits_actions"),
        Index("ix_vote_rate_limits_window_start", "window_start"),
    )
    voter_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    window_start: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    actions: Mapped[int] = mapped_column(Integer, nullable=False)
