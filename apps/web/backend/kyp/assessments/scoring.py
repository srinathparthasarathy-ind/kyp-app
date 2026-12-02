"""
Assessment scoring + seed question selection — Daily Routine parameter.
Needs: Structure / Freedom / Rest / Predictability
Mindset: Optimistic / Pessimistic
Belief: Open / Limiting
Traits: Inclusive / Exclusive
Outlook: Hopeful / GiveUp
"""
from __future__ import annotations

import random
from collections import defaultdict
from typing import Any

from kyp.assessments.question_bank import QUESTION_BANK

_QB_INDEX: dict[str, dict] = {q["id"]: q for q in QUESTION_BANK}

# ─── Descriptions ──────────────────────────────────────────────────────────────

_NEED_DESCRIPTIONS = {
    "Structure":     "You work best with a clear plan — routines give you focus and start your day right.",
    "Freedom":       "Flexibility is your fuel — you thrive when the day is open and unscripted.",
    "Rest":          "Rest is not optional for you — you recharge deeply and need protected downtime to feel your best.",
    "Predictability":"Consistency keeps you calm — familiar rhythms and reliable days make you feel grounded and secure.",
}

_MINDSET_LABELS = {"Optimistic": "Optimistic", "Pessimistic": "Pessimistic"}
_BELIEF_LABELS  = {"Open": "Open", "Limiting": "Limiting"}
_TRAIT_LABELS   = {"Inclusive": "Inclusive", "Exclusive": "Exclusive"}
_OUTLOOK_LABELS = {"Hopeful": "Hopeful", "GiveUp": "Give-up"}


# ─── Demographic filtering ─────────────────────────────────────────────────────

def _matches_demographics(question: dict, demographics: dict) -> bool:
    rules = question.get("targeting_rules", {})
    if not rules:
        return True
    age = demographics.get("age")
    gender = demographics.get("gender")
    if "age_min" in rules and age is not None and age < rules["age_min"]:
        return False
    if "age_max" in rules and age is not None and age > rules["age_max"]:
        return False
    if "gender" in rules and gender is not None and gender not in rules["gender"]:
        return False
    return True


# ─── Seed question selection ───────────────────────────────────────────────────

def select_seed_question(demographics: dict) -> dict | None:
    candidates = [
        q for q in QUESTION_BANK
        if q.get("is_active", True) and _matches_demographics(q, demographics)
    ]
    return random.choice(candidates) if candidates else None


# ─── Profile scoring ───────────────────────────────────────────────────────────

def compute_profile(
    question_sequence: list[str],
    answers: dict[str, int],
    generated_questions: dict[str, dict] | None = None,
) -> dict[str, Any]:
    gq = generated_questions or {}
    aspect_coverage: list[str] = []

    need_tally:    dict[str, int] = defaultdict(int)
    mindset_tally: dict[str, int] = defaultdict(int)
    belief_tally:  dict[str, int] = defaultdict(int)
    traits_tally:  dict[str, int] = defaultdict(int)
    outlook_tally: dict[str, int] = defaultdict(int)

    for qid in question_sequence:
        q = _QB_INDEX.get(qid) or gq.get(qid)
        if not q:
            continue
        aspect_coverage.append(q["aspect"])

        opt_idx = answers.get(qid)
        if opt_idx is None or opt_idx >= len(q["options"]):
            continue

        weights = q["options"][opt_idx].get("parameter_weights", {})
        for need, wt in weights.get("routine_need", {}).items():
            need_tally[need] += wt
        for label, wt in weights.get("mindset", {}).items():
            mindset_tally[label] += wt
        for label, wt in weights.get("belief", {}).items():
            belief_tally[label] += wt
        for label, wt in weights.get("traits", {}).items():
            traits_tally[label] += wt
        for label, wt in weights.get("outlook", {}).items():
            outlook_tally[label] += wt

    dominant_need    = max(need_tally,    key=need_tally.get)    if need_tally    else "Predictability"
    dominant_mindset = max(mindset_tally, key=mindset_tally.get) if mindset_tally else "Optimistic"
    dominant_belief  = max(belief_tally,  key=belief_tally.get)  if belief_tally  else "Open"
    dominant_trait   = max(traits_tally,  key=traits_tally.get)  if traits_tally  else "Inclusive"
    dominant_outlook = max(outlook_tally, key=outlook_tally.get) if outlook_tally else "Hopeful"

    routine_summary = _NEED_DESCRIPTIONS.get(dominant_need, "Your daily routine style is unique.")

    return {
        # Primary
        "dominant_need":    dominant_need,
        "need_breakdown":   dict(need_tally),
        "routine_summary":  routine_summary,
        # Secondary parameters
        "mindset":  dominant_mindset,
        "belief":   dominant_belief,
        "dominant_trait":  dominant_trait,
        "outlook":  dominant_outlook,
        # Detail tallies (for compatibility)
        "mindset_detail":  dict(mindset_tally),
        "belief_detail":   dict(belief_tally),
        "traits_detail":   dict(traits_tally),
        "outlook_detail":  dict(outlook_tally),
        # Common
        "aspect_coverage": list(dict.fromkeys(aspect_coverage)),
        # Legacy aliases so existing schemas don't break
        "dominant_mindset": dominant_need,
        "top_needs": [],
        "top_traits": [],
        "dominant_tendency": dominant_need,
        "tendency_breakdown": dict(need_tally),
        "finance_summary": routine_summary,
    }


def get_seed_questions() -> list[dict]:
    return QUESTION_BANK
