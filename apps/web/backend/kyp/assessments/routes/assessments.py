from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from kyp.assessments.config import settings
from kyp.assessments.database import get_db
from kyp.assessments.dependencies import get_current_user_id, require_admin
from kyp.assessments.models.assessment import AppConfig, AssessmentSession, Question
from kyp.assessments.schemas import (
    AnswerSubmit,
    CompatibilityRequest,
    ConfigUpdate,
    NextQuestionResponse,
    QAItem,
    QuestionAdminOut,
    QuestionCreate,
    QuestionOut,
    QuestionOption,
    QuestionUpdate,
    SessionOut,
    SessionQAOut,
    SessionSummary,
    StartSessionResponse,
)
from kyp.assessments.scoring import compute_profile, select_seed_question, get_seed_questions
from kyp.assessments.compatibility import compute_compatibility, score_only, match_label
from kyp.assessments import story_engine
from kyp.assessments import aspect_engine
from kyp.assessments.question_bank import QUESTION_BANK

router = APIRouter(prefix="/assessments", tags=["assessments"])

DEFAULT_QUESTION_COUNT = 10

# Seed bank indexed by id — used by scoring and QA lookup
_SEED_INDEX: dict[str, dict] = {q["id"]: q for q in QUESTION_BANK}


# ─── Helpers ──────────────────────────────────────────────────────────────────

async def _get_question_count(db: AsyncSession) -> int:
    cfg = await db.get(AppConfig, "question_count")
    if cfg:
        try:
            return int(cfg.value)
        except ValueError:
            pass
    return DEFAULT_QUESTION_COUNT


def _fill_placeholders(text: str, demographics: dict) -> str:
    city = demographics.get("city") or "your city"
    country = demographics.get("country") or "your country"
    return text.replace("{city}", city).replace("{country}", country)


def _question_dict_to_out(q_dict: dict, index: int, total: int,
                           demographics: Optional[dict] = None) -> QuestionOut:
    """Convert a question dict (seed or generated) to the API response schema."""
    demo = demographics or {}
    text = _fill_placeholders(q_dict["text"], demo)
    options = [
        QuestionOption(label=_fill_placeholders(opt["label"], demo))
        for opt in q_dict["options"]
    ]
    return QuestionOut(
        id=q_dict["id"],
        aspect=q_dict["aspect"],
        text=text,
        options=options,
        question_index=index,
        total_questions=total,
    )


def _db_question_to_out(q: Question, index: int, total: int,
                         demographics: Optional[dict] = None) -> QuestionOut:
    """Convert a SQLAlchemy Question model row to the API response schema."""
    demo = demographics or {}
    text = _fill_placeholders(q.text, demo)
    options = [
        QuestionOption(label=_fill_placeholders(opt["label"], demo))
        for opt in q.options
    ]
    return QuestionOut(
        id=q.id,
        aspect=q.aspect,
        text=text,
        options=options,
        question_index=index,
        total_questions=total,
    )


def _merge_questions(session: AssessmentSession) -> dict[str, dict]:
    """Return a merged dict of {id: question_dict} for all questions in the session."""
    merged = dict(_SEED_INDEX)
    gq = session.generated_questions or {}
    merged.update(gq)
    return merged


# ─── Config (admin) ───────────────────────────────────────────────────────────

@router.get("/config/question-count")
async def get_question_count(db: AsyncSession = Depends(get_db)):
    count = await _get_question_count(db)
    return {"question_count": count}


@router.put("/config/question-count")
async def set_question_count(
    body: ConfigUpdate,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    if body.question_count < 1 or body.question_count > 30:
        raise HTTPException(status_code=400, detail="question_count must be between 1 and 30")
    cfg = await db.get(AppConfig, "question_count")
    if cfg:
        cfg.value = str(body.question_count)
    else:
        cfg = AppConfig(key="question_count", value=str(body.question_count))
        db.add(cfg)
    await db.commit()
    return {"question_count": body.question_count}


# ─── Seed question bank (admin) ───────────────────────────────────────────────

@router.get("/questions", response_model=list[QuestionAdminOut])
async def list_questions(
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Question).order_by(Question.aspect, Question.position))
    return result.scalars().all()


@router.post("/questions", response_model=QuestionAdminOut, status_code=status.HTTP_201_CREATED)
async def create_question(
    body: QuestionCreate,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    existing = await db.get(Question, body.id)
    if existing:
        raise HTTPException(status_code=409, detail="Question ID already exists")
    q = Question(**body.model_dump())
    db.add(q)
    await db.commit()
    await db.refresh(q)
    return q


@router.patch("/questions/{question_id}", response_model=QuestionAdminOut)
async def update_question(
    question_id: str,
    body: QuestionUpdate,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    q = await db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="Question not found")
    for field, value in body.model_dump(exclude_none=True).items():
        setattr(q, field, value)
    await db.commit()
    await db.refresh(q)
    return q


# ─── Sessions ─────────────────────────────────────────────────────────────────

@router.post("/sessions", response_model=StartSessionResponse, status_code=status.HTTP_201_CREATED)
async def start_session(
    demographics: dict,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    # Multi-aspect assessment: length is fixed by the aspect bank (2 per aspect).
    question_count = aspect_engine.total_questions()

    session = AssessmentSession(
        user_id=uuid.UUID(user_id),
        demographics_snapshot=demographics,
        question_sequence=[],
        answers={},
        generated_questions={},
    )
    db.add(session)
    await db.flush()  # assigns session.id, used to seed question variety

    # ── First question of the multi-aspect flow ──────────────────────────────
    first_q = aspect_engine.build_question(session.id, index=0, demographics=demographics)
    session.generated_questions = {first_q["id"]: first_q}
    session.question_sequence = [first_q["id"]]
    await db.commit()
    await db.refresh(session)

    return StartSessionResponse(
        session_id=session.id,
        first_question=_question_dict_to_out(first_q, 0, question_count, demographics),
    )


@router.post("/sessions/{session_id}/answer", response_model=NextQuestionResponse)
async def submit_answer(
    session_id: uuid.UUID,
    body: AnswerSubmit,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    session = await db.get(AssessmentSession, session_id)
    if not session or str(session.user_id) != user_id:
        raise HTTPException(status_code=404, detail="Session not found")
    if session.status == "completed":
        raise HTTPException(status_code=400, detail="Session already completed")

    if body.question_id not in session.question_sequence:
        raise HTTPException(status_code=400, detail="Question not in this session")
    if body.option_index not in (0, 1, 2, 3):
        raise HTTPException(status_code=400, detail="option_index must be 0, 1, 2 or 3")

    # Record answer
    new_answers = dict(session.answers)
    new_answers[body.question_id] = body.option_index
    session.answers = new_answers

    question_count = aspect_engine.total_questions()
    answered_count = len(new_answers)

    if answered_count >= question_count:
        # All questions answered — score per aspect + build kind summaries
        profile = aspect_engine.compute_profile(
            session.question_sequence, new_answers, session.generated_questions
        )
        session.parameter_profile = profile
        session.status = "completed"
        session.completed_at = datetime.now(timezone.utc).replace(tzinfo=None)
        await db.commit()
        return NextQuestionResponse(question=None, done=True)

    # ── Next question of the multi-aspect flow ───────────────────────────────
    next_q = aspect_engine.build_question(
        session.id, index=answered_count, demographics=session.demographics_snapshot,
    )

    new_gq = dict(session.generated_questions or {})
    new_gq[next_q["id"]] = next_q
    session.generated_questions = new_gq
    session.question_sequence = list(session.question_sequence) + [next_q["id"]]
    await db.commit()

    return NextQuestionResponse(
        question=_question_dict_to_out(
            next_q, answered_count, question_count, session.demographics_snapshot
        ),
        done=False,
    )


@router.get("/sessions/me", response_model=list[SessionSummary])
async def my_sessions(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(AssessmentSession)
        .where(AssessmentSession.user_id == uuid.UUID(user_id))
        .order_by(AssessmentSession.started_at.desc())
    )
    sessions = result.scalars().all()
    return [
        SessionSummary(
            id=s.id,
            status=s.status,
            started_at=s.started_at,
            completed_at=s.completed_at,
            parameter_profile=s.parameter_profile,
            question_count=len(s.question_sequence),
        )
        for s in sessions
    ]


@router.get("/sessions/{session_id}", response_model=SessionOut)
async def get_session(
    session_id: uuid.UUID,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    session = await db.get(AssessmentSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    if str(session.user_id) != user_id:
        raise HTTPException(status_code=403, detail="Forbidden")
    return session


@router.get("/sessions/user/{target_user_id}", response_model=list[SessionSummary])
async def user_sessions_admin(
    target_user_id: uuid.UUID,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(AssessmentSession)
        .where(AssessmentSession.user_id == target_user_id)
        .order_by(AssessmentSession.started_at.desc())
    )
    sessions = result.scalars().all()
    return [
        SessionSummary(
            id=s.id,
            status=s.status,
            started_at=s.started_at,
            completed_at=s.completed_at,
            parameter_profile=s.parameter_profile,
            question_count=len(s.question_sequence),
        )
        for s in sessions
    ]


# ─── Full Q&A for a session (admin) ──────────────────────────────────────────

@router.get("/sessions/{session_id}/qa", response_model=SessionQAOut)
async def get_session_qa(
    session_id: uuid.UUID,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    session = await db.get(AssessmentSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    all_qs = _merge_questions(session)
    qa: list[QAItem] = []

    for qid in session.question_sequence:
        q_dict = all_qs.get(qid)
        if not q_dict:
            # Try DB row (shouldn't be needed but defensive)
            q_row = await db.get(Question, qid)
            if not q_row:
                continue
            q_dict = {"id": q_row.id, "aspect": q_row.aspect,
                      "text": q_row.text, "options": q_row.options}

        chosen_idx = session.answers.get(qid)
        chosen_text = None
        opts = q_dict.get("options", [])
        if chosen_idx is not None and chosen_idx < len(opts):
            chosen_text = opts[chosen_idx]["label"]

        qa.append(QAItem(
            question_id=qid,
            aspect=q_dict["aspect"],
            question_text=q_dict["text"],
            options=[opt["label"] for opt in opts],
            chosen_index=chosen_idx,
            chosen_text=chosen_text,
        ))

    return SessionQAOut(
        session_id=session.id,
        status=session.status,
        parameter_profile=session.parameter_profile,
        qa=qa,
    )


# ─── Compatibility between two users (admin) ─────────────────────────────────

@router.post("/compatibility")
async def get_compatibility(
    body: CompatibilityRequest,
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    async def latest_completed(user_id: uuid.UUID) -> AssessmentSession | None:
        result = await db.execute(
            select(AssessmentSession)
            .where(
                AssessmentSession.user_id == user_id,
                AssessmentSession.status == "completed",
            )
            .order_by(AssessmentSession.started_at.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()

    async def build_qa(session: AssessmentSession) -> list[dict]:
        all_qs = _merge_questions(session)
        qa = []
        for qid in session.question_sequence:
            q_dict = all_qs.get(qid)
            if not q_dict:
                q_row = await db.get(Question, qid)
                if not q_row:
                    continue
                q_dict = {"id": q_row.id, "aspect": q_row.aspect,
                          "text": q_row.text, "options": q_row.options}
            chosen_idx = session.answers.get(qid)
            opts = q_dict.get("options", [])
            qa.append({
                "question_id": qid,
                "aspect": q_dict["aspect"],
                "question_text": q_dict["text"],
                "options": [opt["label"] for opt in opts],
                "chosen_index": chosen_idx,
                "chosen_text": opts[chosen_idx]["label"]
                    if chosen_idx is not None and chosen_idx < len(opts) else None,
            })
        return qa

    session_a = await latest_completed(body.user_id_a)
    session_b = await latest_completed(body.user_id_b)

    if not session_a or not session_a.parameter_profile:
        raise HTTPException(status_code=404, detail="Profile A has no completed assessment")
    if not session_b or not session_b.parameter_profile:
        raise HTTPException(status_code=404, detail="Profile B has no completed assessment")

    result = compute_compatibility(session_a.parameter_profile, session_b.parameter_profile)
    result["profile_a"] = {
        "user_id": str(session_a.user_id),
        "session_id": str(session_a.id),
        "parameter_profile": session_a.parameter_profile,
        "qa": await build_qa(session_a),
    }
    result["profile_b"] = {
        "user_id": str(session_b.user_id),
        "session_id": str(session_b.id),
        "parameter_profile": session_b.parameter_profile,
        "qa": await build_qa(session_b),
    }
    return result


# ─── Ranked compatibility matches across all users (admin) ───────────────────

# Age buckets used for the multi-select age filter.
AGE_BUCKETS: list[tuple[str, int, int]] = [
    ("18-25", 18, 25),
    ("26-35", 26, 35),
    ("36-45", 36, 45),
    ("46-60", 46, 60),
    ("60+",   61, 200),
]
# Safety bound: pairwise grows O(n^2). Beyond this many assessed users we rank a
# capped pool and flag it, rather than silently doing millions of comparisons.
MAX_PAIR_USERS = 1500


def _age_bucket(age: int | None) -> str | None:
    if age is None:
        return None
    for label, lo, hi in AGE_BUCKETS:
        if lo <= age <= hi:
            return label
    return None


@router.get("/matches")
async def list_matches(
    cities: list[str] = Query(default=[]),
    genders: list[str] = Query(default=[]),
    age_buckets: list[str] = Query(default=[]),
    sort: str = Query("desc", pattern="^(asc|desc)$"),
    limit: int = Query(50, ge=1, le=500),
    offset: int = Query(0, ge=0),
    _: str = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    """Rank every pair of assessed users by compatibility %.

    Filters (place/gender/age, each multi-select) narrow the pool first; a pair
    is included only when BOTH people match the active filters. Sortable asc/desc
    and paginated. Demographics come from each user's latest completed session.
    """
    # Latest completed session per user (most recent first → first seen wins).
    result = await db.execute(
        select(AssessmentSession)
        .where(AssessmentSession.status == "completed")
        .order_by(AssessmentSession.started_at.desc())
    )
    latest: dict[str, AssessmentSession] = {}
    for s in result.scalars().all():
        if not s.parameter_profile:
            continue
        uid = str(s.user_id)
        if uid not in latest:
            latest[uid] = s

    # Build lightweight user records from the session demographics snapshot.
    people = []
    for uid, s in latest.items():
        demo = s.demographics_snapshot or {}
        age = demo.get("age")
        people.append({
            "user_id": uid,
            "session_id": str(s.id),
            "name": demo.get("full_name") or "Unknown",
            "age": age,
            "gender": demo.get("gender"),
            "city": demo.get("city"),
            "country": demo.get("country"),
            "age_bucket": _age_bucket(age),
            "profile": s.parameter_profile,
        })

    # Filter options reflect the whole assessed pool (before filtering).
    filter_options = {
        "cities":  sorted({p["city"] for p in people if p["city"]}),
        "genders": sorted({p["gender"] for p in people if p["gender"]}),
        "age_buckets": [b[0] for b in AGE_BUCKETS
                        if any(p["age_bucket"] == b[0] for p in people)],
    }

    # Apply multi-select filters (OR within a category, AND across categories).
    city_set, gender_set, age_set = set(cities), set(genders), set(age_buckets)

    def passes(p) -> bool:
        if city_set and p["city"] not in city_set:
            return False
        if gender_set and p["gender"] not in gender_set:
            return False
        if age_set and p["age_bucket"] not in age_set:
            return False
        return True

    pool = [p for p in people if passes(p)]
    pool.sort(key=lambda p: (p["name"] or "", p["user_id"]))  # deterministic order

    capped = False
    if len(pool) > MAX_PAIR_USERS:
        capped = True
        pool = pool[:MAX_PAIR_USERS]

    # Score every unique pair.
    pairs = []
    for i in range(len(pool)):
        a = pool[i]
        for j in range(i + 1, len(pool)):
            b = pool[j]
            sc = score_only(a["profile"], b["profile"])
            pairs.append((sc, i, j))

    pairs.sort(key=lambda t: t[0], reverse=(sort == "desc"))

    total = len(pairs)
    window = pairs[offset:offset + limit]

    def slim(p):
        return {k: p[k] for k in ("user_id", "session_id", "name", "age", "gender", "city", "country")}

    matches = [
        {
            "rank": offset + idx + 1,
            "score": sc,
            "label": match_label(sc),
            "user_a": slim(pool[i]),
            "user_b": slim(pool[j]),
        }
        for idx, (sc, i, j) in enumerate(window)
    ]

    return {
        "total": total,
        "returned": len(matches),
        "offset": offset,
        "limit": limit,
        "sort": sort,
        "assessed_users": len(people),
        "pool_size": len(pool),
        "capped": capped,
        "max_pair_users": MAX_PAIR_USERS,
        "filter_options": filter_options,
        "matches": matches,
    }
