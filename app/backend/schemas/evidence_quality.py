from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class EvidenceQualityRead(BaseModel):
    model_config = ConfigDict(extra="forbid")
    vote_count: int = Field(ge=0)
    freshness_weight: float = Field(ge=0, le=1)
    temporal_effective_sample_size: float = Field(ge=0)
    temporal_effective_sample_size_ratio: float = Field(ge=0, le=1)
    independence_status: Literal["unverified"]
