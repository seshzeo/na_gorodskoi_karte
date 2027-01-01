from datetime import datetime
from enum import Enum
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.backend.schemas.common import ORMModel


class PointRequestStatusValue(str, Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"


def _normalize_required_text(value: str) -> str:
    if not isinstance(value, str):
        return value
    normalized = value.strip()
    if not normalized:
        raise ValueError("Value cannot be blank")
    return normalized


class PointRequestCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    author_name: str = Field(min_length=1, max_length=120)
    title: str = Field(min_length=1, max_length=200)
    description: str = Field(min_length=1)
    category_id: int = Field(gt=0)
    latitude: float = Field(ge=-90, le=90)
    longitude: float = Field(ge=-180, le=180)
    point_type: Literal["event", "permanent"] = "event"
    event_at: datetime | None = None

    @field_validator("author_name", "title", "description", mode="before")
    @classmethod
    def normalize_text(cls, value):
        return _normalize_required_text(value)

    @model_validator(mode="after")
    def validate_type_date(self):
        if self.point_type == "event":
            if self.event_at is None or self.event_at.utcoffset() is None:
                raise ValueError("Events require a timezone-aware event_at")
        elif self.event_at is not None:
            raise ValueError("Permanent places cannot have event_at")
        return self


class PointRequestUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    author_name: str | None = Field(default=None, min_length=1, max_length=120)
    title: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, min_length=1)
    category_id: int | None = Field(default=None, gt=0)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    event_at: datetime | None = None

    @field_validator("author_name", "title", "description", mode="before")
    @classmethod
    def normalize_text(cls, value):
        if value is None:
            return value
        return _normalize_required_text(value)

    @field_validator("event_at")
    @classmethod
    def event_at_must_be_timezone_aware(cls, value):
        if value is not None and value.utcoffset() is None:
            raise ValueError("event_at must include a timezone")
        return value

    @model_validator(mode="after")
    def validate_update(self):
        if not self.model_fields_set:
            raise ValueError("At least one field must be provided")
        for field in self.model_fields_set:
            if getattr(self, field) is None:
                raise ValueError(f"{field} cannot be null")
        if (self.latitude is None) != (self.longitude is None):
            raise ValueError("latitude and longitude must be supplied together")
        return self


class PointRequestRead(ORMModel):
    id: int
    author_name: str
    title: str
    description: str
    category_id: int
    latitude: float
    longitude: float
    point_type: Literal["event", "permanent"] = "event"
    event_at: datetime | None
    status: PointRequestStatusValue
    rejection_reason: str | None
    moderated_at: datetime | None
    point_id: int | None
    created_at: datetime


class PointRequestReject(BaseModel):
    model_config = ConfigDict(extra="forbid")
    reason: str = Field(min_length=1, max_length=500)

    @field_validator("reason", mode="before")
    @classmethod
    def normalize_reason(cls, value):
        return _normalize_required_text(value)


class PointRequestPage(BaseModel):
    items: list[PointRequestRead]
    total: int
    limit: int
    offset: int
