from typing import Literal
from pydantic import BaseModel, ConfigDict

class VoteWrite(BaseModel):
    model_config = ConfigDict(extra="forbid")
    value: Literal[-1, 1]

class TrustRead(BaseModel):
    probability: float
    positive_weight: float
    negative_weight: float
    vote_count: int
    effective_votes: float
    my_vote: Literal[-1, 1] | None = None
