from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import BaseModel, field_validator


class DemographicsCreate(BaseModel):
    full_name: str
    age: int
    gender: str
    city: str
    country: str
    photo_url: str
    date_of_birth: date | None = None
    bio: str | None = None

    @field_validator("full_name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("full_name cannot be empty")
        return v.strip()

    @field_validator("age")
    @classmethod
    def age_valid(cls, v: int) -> int:
        if v < 16 or v > 100:
            raise ValueError("age must be between 16 and 100")
        return v

    @field_validator("gender")
    @classmethod
    def gender_valid(cls, v: str) -> str:
        allowed = {"Male", "Female", "Non-binary", "Other", "Prefer not to say"}
        if v not in allowed:
            raise ValueError(f"gender must be one of {allowed}")
        return v


class DemographicsUpdate(BaseModel):
    full_name: str | None = None
    age: int | None = None
    gender: str | None = None
    city: str | None = None
    country: str | None = None
    photo_url: str | None = None
    bio: str | None = None
    date_of_birth: date | None = None


class DemographicsResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    full_name: str | None
    age: int | None
    gender: str | None
    city: str | None
    country: str | None
    photo_url: str | None
    bio: str | None
    date_of_birth: date | None
    partner_id: uuid.UUID | None
    created_at: datetime
    updated_at: datetime
    demographics_complete: bool = False

    model_config = {"from_attributes": True}

    @classmethod
    def from_orm_with_flags(cls, profile: object) -> "DemographicsResponse":
        obj = cls.model_validate(profile)
        obj.demographics_complete = all([
            profile.full_name,
            profile.age,
            profile.gender,
            profile.city,
            profile.country,
            profile.photo_url,
        ])
        return obj


class UserSearchResult(BaseModel):
    user_id: uuid.UUID
    full_name: str | None
    age: int | None
    gender: str | None
    city: str | None
    country: str | None
    photo_url: str | None
    created_at: datetime

    model_config = {"from_attributes": True}
