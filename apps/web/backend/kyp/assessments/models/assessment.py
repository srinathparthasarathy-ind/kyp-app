from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import JSON, Boolean, DateTime, Integer, String, Text, Uuid, func
from sqlalchemy.orm import Mapped, mapped_column

from kyp.assessments.database import Base


class AppConfig(Base):
    """Key-value config table — e.g. question_count."""

    __tablename__ = "app_config"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())


class Question(Base):
    """Question bank entry (admin-managed)."""

    __tablename__ = "questions"

    id: Mapped[str] = mapped_column(String(50), primary_key=True)
    aspect: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    position: Mapped[int] = mapped_column(Integer, default=0)
    options: Mapped[dict] = mapped_column(JSON, nullable=False, default=list)
    targeting_rules: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class AssessmentSession(Base):
    """One assessment attempt by a user."""

    __tablename__ = "assessment_sessions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid(native_uuid=False), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID] = mapped_column(Uuid(native_uuid=False), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), default="in_progress")
    demographics_snapshot: Mapped[dict] = mapped_column(JSON, default=dict)
    question_sequence: Mapped[list] = mapped_column(JSON, default=list)
    answers: Mapped[dict] = mapped_column(JSON, default=dict)
    # AI-generated questions stored inline: {question_id: {id, aspect, text, options}}
    generated_questions: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True, default=dict)
    parameter_profile: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)
