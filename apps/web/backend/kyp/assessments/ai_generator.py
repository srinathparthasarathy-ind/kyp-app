"""
AI-powered question generator using Claude.
Generates Daily Routine questions (Structure / Freedom / Rest / Predictability).
Falls back to unused seed questions if the API is unavailable.
"""
from __future__ import annotations

import json
import logging
import re
from typing import Optional

log = logging.getLogger(__name__)

ROUTINE_NEEDS = ["Structure", "Freedom", "Rest", "Predictability"]


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _build_history(question_sequence: list[str], answers: dict[str, int],
                   all_questions: dict[str, dict]) -> str:
    need_map = ["Structure", "Freedom", "Rest", "Predictability"]
    lines = []
    for i, qid in enumerate(question_sequence, 1):
        q = all_questions.get(qid)
        if not q:
            continue
        opt_idx = answers.get(qid)
        if opt_idx is None or opt_idx >= len(q["options"]):
            continue
        chosen_label = q["options"][opt_idx]["label"]
        need = need_map[opt_idx] if opt_idx < 4 else "?"
        lines.append(f"Q{i} [{q['aspect']}]: {q['text']}")
        lines.append(f"    → ({need}): \"{chosen_label}\"")
    return "\n".join(lines)


def _extract_json(text: str) -> Optional[dict]:
    try:
        return json.loads(text.strip())
    except json.JSONDecodeError:
        pass
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(1))
        except json.JSONDecodeError:
            pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            pass
    return None


def _validate_question(q: dict) -> bool:
    if not isinstance(q.get("text"), str) or not q["text"].strip():
        return False
    if not isinstance(q.get("aspect"), str):
        return False
    opts = q.get("options", [])
    if not isinstance(opts, list) or len(opts) != 4:
        return False
    for opt in opts:
        if not isinstance(opt.get("label"), str) or not opt["label"].strip():
            return False
    return True


# ─── Main generator ──────────────────────────────────────────────────────────

async def generate_next_question(
    question_index: int,
    question_count: int,
    demographics: dict,
    question_sequence: list[str],
    answers: dict[str, int],
    all_questions: dict[str, dict],
    api_key: str,
) -> Optional[dict]:
    if not api_key:
        return None

    history = _build_history(question_sequence, answers, all_questions)
    city    = demographics.get("city")    or "their city"
    country = demographics.get("country") or "India"
    age     = demographics.get("age")     or "unknown"
    gender  = demographics.get("gender")  or "unspecified"
    questions_left = question_count - question_index - 1

    prompt = f"""Generate ONE simple, relatable daily-routine scenario question for a personality assessment.

PERSON: Age {age}, {gender}, lives in {city}, {country}

CONVERSATION SO FAR:
{history}

QUESTIONS REMAINING AFTER THIS ONE: {questions_left}

STRICT RULES:
1. Scenario must be a simple, everyday situation — mornings, evenings, weekends, free time, disruptions
2. Language must be plain and easy for any common person to understand (no jargon)
3. Do NOT repeat a scenario already used above
4. The person must never feel like they are being assessed or profiled
5. EXACTLY 4 options in this fixed order:
   - Option A: Structure-seeker (likes having a plan, organises intentionally)
   - Option B: Freedom-seeker (dislikes rigidity, prefers open spontaneous days)
   - Option C: Rest-needer (needs quiet, recharges slowly, low stimulation preferred)
   - Option D: Predictability-seeker (finds comfort in consistency and familiar rhythms)
6. Each option must be first-person ("I...", "Honestly...", "My first instinct is...")
7. Options must sound like real, everyday people — not textbook descriptions

RETURN ONLY valid JSON, nothing else:
{{
  "aspect": "2-4 word category",
  "parameter_type": "routine",
  "text": "scenario question (1-2 sentences)",
  "options": [
    {{
      "label": "Structure-seeker response",
      "parameter_weights": {{
        "routine_need": {{"Structure": 2}},
        "mindset":      {{"Optimistic": 1}},
        "belief":       {{"Open": 1}},
        "traits":       {{"Inclusive": 1}},
        "outlook":      {{"Hopeful": 1}}
      }}
    }},
    {{
      "label": "Freedom-seeker response",
      "parameter_weights": {{
        "routine_need": {{"Freedom": 2}},
        "mindset":      {{"Optimistic": 1}},
        "belief":       {{"Open": 2}},
        "traits":       {{"Inclusive": 1}},
        "outlook":      {{"Hopeful": 1}}
      }}
    }},
    {{
      "label": "Rest-needer response",
      "parameter_weights": {{
        "routine_need": {{"Rest": 2}},
        "mindset":      {{"Pessimistic": 1}},
        "belief":       {{"Limiting": 1}},
        "traits":       {{"Exclusive": 1}},
        "outlook":      {{"GiveUp": 1}}
      }}
    }},
    {{
      "label": "Predictability-seeker response",
      "parameter_weights": {{
        "routine_need": {{"Predictability": 2}},
        "mindset":      {{"Optimistic": 1}},
        "belief":       {{"Open": 1}},
        "traits":       {{"Inclusive": 1}},
        "outlook":      {{"Hopeful": 1}}
      }}
    }}
  ]
}}"""

    try:
        import anthropic
        client = anthropic.Anthropic(api_key=api_key)
        response = client.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text if response.content else ""
        q_data = _extract_json(raw)
        if q_data and _validate_question(q_data):
            gen_id = f"gen_{question_index:03d}"
            q_data["id"] = gen_id
            q_data.setdefault("parameter_type", "routine")
            return q_data
        log.warning("AI returned invalid question structure: %s", raw[:200])
        return None
    except Exception as exc:
        log.error("AI question generation failed: %s", exc)
        return None
