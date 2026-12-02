"""
Multi-aspect assessment engine.

Sequences the aspect bank into one flow (2 questions per aspect), generates each
question on demand (deterministic per session, option order shuffled so two
people don't see the same layout), scores per aspect, and produces a kind,
affirming summary for every aspect.
"""
from __future__ import annotations

import random
import uuid

from kyp.assessments.aspect_bank import ASPECTS

# Flattened running order: (aspect_index, question_index_within_aspect).
_PLAN: list[tuple[int, int]] = [
    (ai, qi) for ai, a in enumerate(ASPECTS) for qi in range(len(a["questions"]))
]

# Parameter label shown to users per aspect card.
PARAM_TITLE = {
    "needs": "What you need", "mindset": "Mindset",
    "belief": "Belief", "traits": "How you show up", "outlook": "Outlook",
}

# Warm, non-judgmental phrasing for each value. Even "harder" values are framed
# with kindness — the summary should feel like a caring friend, never a verdict.
KIND_PHRASES: dict[str, str] = {
    # ── needs ──
    "freedom":            "you thrive on freedom and room to breathe",
    "Structure":          "you feel most steady when things have a clear shape",
    "spontaneity":        "you come alive when there's room for spontaneity",
    "Relaxation":         "you honour your need for rest and ease",
    "self-care":          "you understand the quiet power of gentle self-care",
    "movement/exercise":  "movement is part of how you feel truly alive",
    "rest/sleep":         "you respect your body's need for real rest",
    "safety":             "you seek calm and safety, and that is a wise kind of strength",
    "comfort":            "you find real meaning in comfort and the feeling of home",
    "Joy":                "you let yourself reach for joy and delight",
    "Connection":         "connection with others is what your heart reaches for",
    "WELL-BEING":         "you care, thoughtfully, about your own well-being",
    "balance":            "you long for balance, and you know its worth",
    "space":              "you honour your need for space to be your own",
    "dignity":            "you carry a quiet wish to feel your own worth and dignity",
    "beauty":             "you're drawn to beauty and the lift it brings",
    "Adventure":          "your spirit reaches for adventure and the new",
    "PEACE":              "you seek a calm, peaceful life, and that's a gentle strength",
    "Power in my world":  "you want your life to reflect what you've built — and that's worth being proud of",
    "belonging":          "belonging matters deeply to you",
    "To be heard":        "you long to be truly heard, and you deserve to be",
    "Fun & Play":         "you make room for fun and play, and it keeps you light",
    "Excitement":         "you're drawn to excitement and aliveness",
    "nurturing":          "you have a nurturing, caring heart",
    "Protection":         "your instinct to protect those you love runs deep",
    "acceptance":         "you long to be accepted as you truly are — and you should be",
    "respect/self-respect": "you value respect, for others and for yourself",
    "closeness":          "you reach for closeness and real warmth",
    "peace-of-mind":      "you long for peace of mind, and that's a tender, human wish",
    "Touch":              "affection and warmth matter to you",
    "to know and be known": "you long to be truly known — and that's a beautiful thing to want",
    # ── mindset ──
    "Abundance":          "you carry a warm sense that there is always enough",
    "Scarcity":           "you're careful and protective with what you have — it comes from wanting to feel secure",
    "Growth":             "you believe you can keep learning and growing",
    "Conservative":       "you value steadiness and protecting what matters",
    "Fixed":              "you can be a little hard on yourself here — and it's worth remembering growth is always within reach",
    "Focused":            "you bring real focus and resolve",
    "Compromising":       "you have a gift for finding gentle middle paths",
    "Optimistic":         "you tend to expect good things",
    "Pessimistic":        "you brace yourself for the worst — often because you care so much how things turn out",
    "Neutral":            "you take an even, balanced view of things",
    # ── traits ──
    "Disciplined":        "you bring admirable discipline to how you live",
    "creative":           "you meet life with creativity and imagination",
    "Co-operative":       "you naturally work things through together with others",
    "collaborative":      "you shine when you're side by side with others",
    "empathetic":         "you feel for others with genuine warmth",
    "sympathetic":        "you feel with others tenderly",
    "fearful":            "some things here can feel unsettling for you — and that simply shows how much they matter to you",
    "Controlling":        "you like to keep a firm hand on things, out of a wish for them to go well",
    "sporty":             "you bring energy and vitality to how you live",
    "exclusive":          "you hold your inner circle close, and there's real loyalty in that",
    "inclusive":          "you have a warm, welcoming way of drawing people in",
    "Forgiving":          "you carry a forgiving, generous heart",
    "grudgeful":          "hurts can linger with you — a sign of how deeply you feel things",
    "Analytical":         "you have a thoughtful, analytical mind",
    "hopeful":            "your thoughts lean toward hope",
    "self-centered":      "you're learning to honour your own needs first, and that takes courage",
    # ── outlook ──
    "GoGetter":           "you back yourself and go after what you want",
    "Trusting":           "you move forward trusting the people and life around you",
    "Hopeful":            "you carry hope into what's next",
    "Undeserving":        "you're humble — and you deserve good things far more than you may feel",
    "Givingup":           "when things feel hard you can lose heart, which only shows how deeply you care",
    # ── belief ──
    "Open":               "you stay open to new possibilities",
    "Limiting":           "some things can feel fixed or closed to you — and gently, they may be more open than they seem",
}


def _rng(session_id, salt: int) -> random.Random:
    base = session_id.int if isinstance(session_id, uuid.UUID) else int(str(session_id).replace("-", ""), 16)
    return random.Random(base ^ (salt * 0x9E3779B1))


# Story openers (index 0) — set the scene once, then the narrative carries on.
_OPENERS = [
    "{name}, let's wander through your life as it is these days — a few honest moments across "
    "the things that fill it. There are no right answers here, only what's true for you.\n\n",
    "Come with me through a chapter of your life, {name} — some ordinary moments across the "
    "things that matter. Just answer as honestly as feels natural.\n\n",
]
_OPENERS_NO_NAME = [
    "Let's wander through your life as it is these days — a few honest moments across the "
    "things that fill it. There are no right answers here, only what's true for you.\n\n",
    "Come with me through a chapter of your life — some ordinary moments across the things "
    "that matter. Just answer as honestly as feels natural.\n\n",
]


def _opener(session_id, demographics: dict | None) -> str:
    demo = demographics or {}
    first = (demo.get("full_name") or "").strip().split(" ")[0] if demo.get("full_name") else ""
    rng = _rng(session_id, 4242)
    return (rng.choice(_OPENERS).replace("{name}", first) if first
            else rng.choice(_OPENERS_NO_NAME))


def total_questions() -> int:
    return len(_PLAN)


def build_question(session_id, index: int, demographics: dict | None = None) -> dict:
    """Build question `index` of the multi-aspect flow for this session."""
    index = max(0, min(index, len(_PLAN) - 1))
    ai, qi = _PLAN[index]
    aspect = ASPECTS[ai]
    q = aspect["questions"][qi]

    options = [dict(o) for o in q["options"]]
    _rng(session_id, index + 1).shuffle(options)

    text = q["text"]
    if index == 0:
        text = _opener(session_id, demographics) + text

    return {
        "id": f"q_{index:03d}",
        "aspect": aspect["name"],
        "aspect_key": aspect["key"],
        "parameter": q["parameter"],
        "text": text,
        "options": options,
        "question_index": index,
        "total_questions": len(_PLAN),
    }


def _summary_for(aspect_name: str, chosen: list[tuple[str, str]]) -> str:
    """chosen = [(parameter, value), …] for this aspect → kind sentence(s)."""
    phrases = [KIND_PHRASES.get(v, "you have your own way here") for _, v in chosen]
    if not phrases:
        return f"In {aspect_name}, your responses paint a picture that's uniquely yours."
    if len(phrases) == 1:
        body = phrases[0]
    else:
        body = ", and ".join([", ".join(phrases[:-1]), phrases[-1]]) if len(phrases) > 2 \
            else " and ".join(phrases)
    return f"In {aspect_name}, {body}."


def compute_profile(
    question_sequence: list[str],
    answers: dict[str, int],
    generated_questions: dict[str, dict] | None,
) -> dict:
    """Group answers by aspect → per-aspect parameter values + kind summary."""
    gq = generated_questions or {}

    # Preserve aspect order as they appear in the bank.
    order = [a["key"] for a in ASPECTS]
    name_by_key = {a["key"]: a["name"] for a in ASPECTS}
    per_aspect: dict[str, list[tuple[str, str]]] = {k: [] for k in order}

    for qid in question_sequence:
        q = gq.get(qid)
        if not q:
            continue
        idx = answers.get(qid)
        opts = q.get("options", [])
        if idx is None or idx >= len(opts):
            continue
        key = q.get("aspect_key")
        param = q.get("parameter")
        value = opts[idx].get("value")
        if key in per_aspect and param and value:
            per_aspect[key].append((param, value))

    aspects_out = []
    for key in order:
        chosen = per_aspect[key]
        if not chosen:
            continue
        aspects_out.append({
            "key": key,
            "name": name_by_key[key],
            "parameters": {param: value for param, value in chosen},
            "summary": _summary_for(name_by_key[key], chosen),
        })

    return {
        "version": "aspects-v1",
        "aspects": aspects_out,
        "aspects_completed": len(aspects_out),
    }
