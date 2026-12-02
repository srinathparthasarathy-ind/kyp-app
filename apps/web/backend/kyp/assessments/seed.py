"""Seed the question bank into the DB — upserts all questions from question_bank.py."""
from sqlalchemy import delete

from kyp.assessments.database import AsyncSessionLocal
from kyp.assessments.models.assessment import Question
from kyp.assessments.question_bank import QUESTION_BANK


async def seed_questions():
    """
    Upsert the full question bank:
      - Delete questions no longer in the bank
      - Insert or update all current questions
    """
    current_ids = {q["id"] for q in QUESTION_BANK}

    async with AsyncSessionLocal() as db:
        # Remove stale questions not in the current bank
        await db.execute(
            delete(Question).where(Question.id.not_in(list(current_ids)))
        )

        # Upsert every question in the bank
        for q_data in QUESTION_BANK:
            existing = await db.get(Question, q_data["id"])
            if existing:
                existing.aspect = q_data["aspect"]
                existing.text = q_data["text"]
                existing.position = q_data.get("position", 0)
                existing.options = q_data["options"]
                existing.targeting_rules = q_data.get("targeting_rules", {})
                existing.is_active = True
            else:
                q = Question(
                    id=q_data["id"],
                    aspect=q_data["aspect"],
                    text=q_data["text"],
                    position=q_data.get("position", 0),
                    options=q_data["options"],
                    targeting_rules=q_data.get("targeting_rules", {}),
                    is_active=True,
                )
                db.add(q)

        await db.commit()
