from __future__ import annotations

import uuid
from datetime import date, datetime
from typing import Optional

from sqlalchemy import Date, DateTime, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from app.database import Base


class UserProfile(Base):
    __tablename__ = "user_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(native_uuid=False), primary_key=True, default=uuid.uuid4
    )
    # Matches the user id from auth-service
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(native_uuid=False), unique=True, nullable=False, index=True
    )
    # Demographics — all mandatory for assessment
    full_name: Mapped[Optional[str]] = mapped_column(String(200), index=True)
    age: Mapped[Optional[int]] = mapped_column(Integer)
    gender: Mapped[Optional[str]] = mapped_column(String(30), index=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    country: Mapped[Optional[str]] = mapped_column(String(100), index=True)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500))
    # Optional additional fields
    bio: Mapped[Optional[str]] = mapped_column(Text)
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date)
    # Partner link
    partner_id: Mapped[Optional[uuid.UUID]] = mapped_column(Uuid(native_uuid=False), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )
