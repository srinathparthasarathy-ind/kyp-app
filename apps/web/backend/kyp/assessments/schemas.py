from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel


# ─── Questions ────────────────────────────────────────────────────────────────

class QuestionOption(BaseModel):
    label: str
    # parameter_weights intentionally omitted from public response


class QuestionOut(BaseModel):
    id: str
    aspect: str
    text: str
    options: list[QuestionOption]
    question_index: int      # 0-based, for progress bar
    total_questions: int


class QuestionAdminOut(BaseModel):
    id: str
    aspect: str
    text: str
    position: int
    options: list[dict]      # full including parameter_weights
    targeting_rules: dict
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class QuestionCreate(BaseModel):
    id: str
    aspect: str
    text: str
    position: int = 0
    options: list[dict]
    targeting_rules: dict = {}


class QuestionUpdate(BaseModel):
    text: str | None = None
    position: int | None = None
    options: list[dict] | None = None
    targeting_rules: dict | None = None
    is_active: bool | None = None


# ─── Sessions ─────────────────────────────────────────────────────────────────

class StartSessionResponse(BaseModel):
    session_id: uuid.UUID
    first_question: QuestionOut


class AnswerSubmit(BaseModel):
    question_id: str
    option_index: int     # 0, 1, or 2


class NextQuestionResponse(BaseModel):
    question: QuestionOut | None
    done: bool


class ParameterProfile(BaseModel):
    top_needs: list[str]
    dominant_mindset: str
    belief: str
    outlook: str | None
    top_traits: list[str]
    aspect_coverage: list[str]
    needs_detail: dict
    mindset_detail: dict
    traits_detail: dict


class SessionOut(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID
    status: str
    demographics_snapshot: dict
    question_sequence: list[str]
    answers: dict
    parameter_profile: dict | None
    started_at: datetime
    completed_at: datetime | None

    model_config = {"from_attributes": True}


class SessionSummary(BaseModel):
    id: uuid.UUID
    status: str
    started_at: datetime
    completed_at: datetime | None
    parameter_profile: dict | None
    question_count: int

    model_config = {"from_attributes": True}


# ─── Config ───────────────────────────────────────────────────────────────────

class ConfigUpdate(BaseModel):
    question_count: int


# ─── Q&A detail ───────────────────────────────────────────────────────────────

class QAItem(BaseModel):
    question_id: str
    aspect: str
    question_text: str
    options: list[str]
    chosen_index: int | None
    chosen_text: str | None


class SessionQAOut(BaseModel):
    session_id: uuid.UUID
    status: str
    parameter_profile: dict | None
    qa: list[QAItem]


# ─── Compatibility ────────────────────────────────────────────────────────────

class CompatibilityRequest(BaseModel):
    user_id_a: uuid.UUID
    user_id_b: uuid.UUID
