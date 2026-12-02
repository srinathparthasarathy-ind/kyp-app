"""
Compatibility scoring for Daily Routine profiles.
Needs: Structure / Freedom / Rest / Predictability
Mindset: Optimistic / Pessimistic
Belief: Open / Limiting
Traits: Inclusive / Exclusive
Outlook: Hopeful / GiveUp
"""
from __future__ import annotations
from typing import Any

# ─── Compatibility matrices ────────────────────────────────────────────────────

NEED_COMPAT: dict[tuple[str, str], int] = {
    ("Structure",     "Structure"):     90,
    ("Predictability","Predictability"): 88,
    ("Structure",     "Predictability"): 82,
    ("Predictability","Structure"):      82,
    ("Rest",          "Predictability"): 72,
    ("Predictability","Rest"):           72,
    ("Freedom",       "Freedom"):        88,
    ("Freedom",       "Rest"):           68,
    ("Rest",          "Freedom"):        68,
    ("Rest",          "Rest"):           80,
    ("Structure",     "Rest"):           60,
    ("Rest",          "Structure"):      60,
    ("Structure",     "Freedom"):        50,
    ("Freedom",       "Structure"):      50,
    ("Freedom",       "Predictability"): 48,
    ("Predictability","Freedom"):        48,
}

MINDSET_COMPAT: dict[tuple[str, str], int] = {
    ("Optimistic", "Optimistic"):  90,
    ("Optimistic", "Pessimistic"): 48,
    ("Pessimistic","Optimistic"):  48,
    ("Pessimistic","Pessimistic"): 55,
}

BELIEF_COMPAT: dict[tuple[str, str], int] = {
    ("Open",    "Open"):    90,
    ("Open",    "Limiting"): 45,
    ("Limiting","Open"):    45,
    ("Limiting","Limiting"): 50,
}

TRAIT_COMPAT: dict[tuple[str, str], int] = {
    ("Inclusive","Inclusive"):  88,
    ("Inclusive","Exclusive"):  58,
    ("Exclusive","Inclusive"):  58,
    ("Exclusive","Exclusive"):  75,
}

OUTLOOK_COMPAT: dict[tuple[str, str], int] = {
    ("Hopeful","Hopeful"):  90,
    ("Hopeful","GiveUp"):   38,
    ("GiveUp", "Hopeful"):  38,
    ("GiveUp", "GiveUp"):   45,
}

# ─── Rich narrative blocks ─────────────────────────────────────────────────────

_NEED_SUMMARIES: dict[tuple[str, str], str] = {
    ("Structure", "Structure"): (
        "Both of you like a planned day and feel better when life has shape. "
        "You'll coordinate naturally — shared schedules, to-do lists, and agreed-upon plans will feel like a shared language."
    ),
    ("Predictability", "Predictability"): (
        "You both find deep comfort in consistency — familiar rhythms, regular patterns, and no surprises. "
        "A shared life will feel naturally stable and settled."
    ),
    ("Structure", "Predictability"): (
        "One organises actively; the other maintains steady rhythms. Both need their day to have shape — "
        "you'll understand each other's need for order even if you go about it differently."
    ),
    ("Predictability", "Structure"): (
        "One organises actively; the other maintains steady rhythms. Both need their day to have shape — "
        "you'll understand each other's need for order even if you go about it differently."
    ),
    ("Rest", "Predictability"): (
        "Both benefit from calm, low-pressure days. The Predictability-seeker provides the steady rhythm; "
        "the Rest-needer keeps things from being overscheduled. A quiet, consistent home will suit you both."
    ),
    ("Predictability", "Rest"): (
        "Both benefit from calm, low-pressure days. The Predictability-seeker provides the steady rhythm; "
        "the Rest-needer keeps things from being overscheduled. A quiet, consistent home will suit you both."
    ),
    ("Freedom", "Freedom"): (
        "You're both spontaneous and love an open, unscripted day. Life together will feel light and flexible — "
        "just make sure the important things still get done."
    ),
    ("Freedom", "Rest"): (
        "One thrives on open, spontaneous days; the other needs quiet time to recharge. "
        "You can work beautifully together when you each protect what the other needs."
    ),
    ("Rest", "Freedom"): (
        "One thrives on open, spontaneous days; the other needs quiet time to recharge. "
        "You can work beautifully together when you each protect what the other needs."
    ),
    ("Rest", "Rest"): (
        "You both need real downtime — not just a break, but genuine quiet. "
        "Slow weekends and unhurried evenings will make both of you feel at home."
    ),
    ("Structure", "Rest"): (
        "One plans the day; the other needs space from it. The Structure-seeker can handle logistics "
        "while the Rest-needer needs protected quiet — this works if each respects the other's pace."
    ),
    ("Rest", "Structure"): (
        "One plans the day; the other needs space from it. The Structure-seeker can handle logistics "
        "while the Rest-needer needs protected quiet — this works if each respects the other's pace."
    ),
    ("Structure", "Freedom"): (
        "One needs a plan; the other needs to be free of one. This is one of the more common tension points "
        "in daily life together — 'are we planning the weekend or not?' comes up often. "
        "Awareness and a bit of compromise go a long way."
    ),
    ("Freedom", "Structure"): (
        "One needs a plan; the other needs to be free of one. This is one of the more common tension points "
        "in daily life together — 'are we planning the weekend or not?' comes up often. "
        "Awareness and a bit of compromise go a long way."
    ),
    ("Freedom", "Predictability"): (
        "One thrives when the day is open; the other needs it to be consistent. "
        "You'll need to negotiate around shared time — one will sometimes feel too constrained, the other too unsettled."
    ),
    ("Predictability", "Freedom"): (
        "One thrives when the day is open; the other needs it to be consistent. "
        "You'll need to negotiate around shared time — one will sometimes feel too constrained, the other too unsettled."
    ),
}

_NEED_INFERENCES: dict[tuple[str, str], str] = {
    ("Structure",     "Structure"):      "Build shared weekly plans together — it'll feel natural and satisfying for both.",
    ("Predictability","Predictability"): "Establish shared rhythms: regular meal times, sleep patterns, weekend routines.",
    ("Structure",     "Predictability"): "Split household planning — one handles logistics, the other keeps the rhythms steady.",
    ("Predictability","Structure"):      "Split household planning — one handles logistics, the other keeps the rhythms steady.",
    ("Rest",          "Predictability"): "Keep evenings and weekends low-key by default — both of you will feel better for it.",
    ("Predictability","Rest"):           "Keep evenings and weekends low-key by default — both of you will feel better for it.",
    ("Freedom",       "Freedom"):        "Keep a light shared calendar — enough to coordinate, not enough to constrain.",
    ("Freedom",       "Rest"):           "Agree on protected quiet time at home so one can go out freely while the other recharges.",
    ("Rest",          "Freedom"):        "Agree on protected quiet time at home so one can go out freely while the other recharges.",
    ("Rest",          "Rest"):           "Build in slow mornings and unscheduled weekends as a shared non-negotiable.",
    ("Structure",     "Rest"):           "Let the Structure-seeker handle planning; protect the Rest-seeder's quiet time as part of the plan.",
    ("Rest",          "Structure"):      "Let the Structure-seeker handle planning; protect the Rest-seeder's quiet time as part of the plan.",
    ("Structure",     "Freedom"):        "Try agreeing on one shared anchor per day — the rest stays flexible for both.",
    ("Freedom",       "Structure"):      "Try agreeing on one shared anchor per day — the rest stays flexible for both.",
    ("Freedom",       "Predictability"): "Use a light weekly template: predictable enough for one, flexible enough for the other.",
    ("Predictability","Freedom"):        "Use a light weekly template: predictable enough for one, flexible enough for the other.",
}


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _pair(matrix: dict, a: str | None, b: str | None, default: int = 65) -> int:
    if not a or not b:
        return default
    return matrix.get((a, b), matrix.get((b, a), default))


def _breakdown_sim(bd_a: dict, bd_b: dict) -> int:
    keys = set(bd_a) | set(bd_b)
    if not keys:
        return 70
    diff = sum(abs(bd_a.get(k, 0) - bd_b.get(k, 0)) for k in keys)
    mx   = sum(max(bd_a.get(k, 0), bd_b.get(k, 0), 1) for k in keys)
    return max(30, 100 - int(diff / mx * 100))


def _match_label(s: int) -> str:
    if s >= 85: return "Strong Match"
    if s >= 70: return "Good Match"
    if s >= 55: return "Moderate Match"
    if s >= 40: return "Needs Work"
    return "High Friction"


def match_label(s: int) -> str:
    """Public alias of the band label, for callers that only need the score."""
    return _match_label(s)


def score_only(profile_a: dict, profile_b: dict) -> int:
    """Fast overall-compatibility score (0-100) without the narrative payload.
    Same maths as compute_compatibility's overall_score — used for ranking many
    pairs cheaply."""
    na = profile_a.get("dominant_need") or profile_a.get("dominant_tendency") or "Predictability"
    nb = profile_b.get("dominant_need") or profile_b.get("dominant_tendency") or "Predictability"

    need_score    = _pair(NEED_COMPAT,    na,                       nb)
    mindset_score = _pair(MINDSET_COMPAT, profile_a.get("mindset"), profile_b.get("mindset"), 70)
    belief_score  = _pair(BELIEF_COMPAT,  profile_a.get("belief"),  profile_b.get("belief"),  70)
    trait_score   = _pair(TRAIT_COMPAT,   profile_a.get("dominant_trait"), profile_b.get("dominant_trait"), 70)
    outlook_score = _pair(OUTLOOK_COMPAT, profile_a.get("outlook"), profile_b.get("outlook"), 70)

    weighted = (
        need_score    * 0.40 +
        mindset_score * 0.20 +
        belief_score  * 0.18 +
        trait_score   * 0.12 +
        outlook_score * 0.10
    )
    bd_sim = _breakdown_sim(
        profile_a.get("need_breakdown", profile_a.get("tendency_breakdown", {})),
        profile_b.get("need_breakdown", profile_b.get("tendency_breakdown", {})),
    )
    return int(weighted * 0.85 + bd_sim * 0.15)


# ─── Findings ─────────────────────────────────────────────────────────────────

def _findings(pa: dict, pb: dict, na: str, nb: str, overall: int) -> list[str]:
    out: list[str] = []

    if na == nb:
        out.append(f"Both of you are {na}-seekers — your daily rhythms naturally align.")
    else:
        out.append(
            f"Different daily styles: {na} meets {nb}. "
            "Understanding how each of you recharges is the key to avoiding friction."
        )

    if overall >= 80:
        out.append("Your routines are well-matched — daily life together is unlikely to feel like a constant negotiation.")
    elif overall >= 60:
        out.append("Moderate routine alignment — some days will flow easily, others will need a little give and take.")
    else:
        out.append("Different daily rhythms can create friction — talking openly about mornings, evenings, and weekends will matter.")

    ma, mb = pa.get("mindset"), pb.get("mindset")
    if ma and mb:
        if ma == mb:
            out.append(f"Shared {ma.lower()} mindset — you'll approach disruptions and slow days with similar energy.")
        else:
            out.append(
                f"Different outlooks: one is {ma.lower()}, the other {mb.lower()}. "
                "On hard days, each will need to meet the other where they are."
            )

    ba, bb = pa.get("belief"), pb.get("belief")
    if ba and bb and ba != bb:
        out.append(
            "One carries an open belief about what's possible in a day; the other tends toward limitation. "
            "The Open partner can gently lift — not push — the other."
        )

    ta, tb = pa.get("dominant_trait"), pb.get("dominant_trait")
    if ta and tb:
        if ta == tb == "Inclusive":
            out.append("Both lean inclusive — you'll naturally enjoy shared plans and bringing others into your world.")
        elif ta == tb == "Exclusive":
            out.append("Both value selective social energy and private time — your home will be a calm, quiet haven.")
        else:
            out.append(
                "One leans inclusive, the other more exclusive socially. "
                "Agreeing on how much shared social time feels right will prevent quiet resentment."
            )

    oa, ob = pa.get("outlook"), pb.get("outlook")
    if oa and ob:
        if oa == ob == "Hopeful":
            out.append("Both bring hopefulness to daily life — you'll encourage each other through the tough stretches.")
        elif oa != ob:
            out.append(
                "Different outlooks when things get hard: one stays hopeful, the other tends to give up. "
                "Emotional support will matter more than problem-solving in this pairing."
            )

    return out


# ─── Main scoring function ────────────────────────────────────────────────────

def compute_compatibility(profile_a: dict, profile_b: dict) -> dict[str, Any]:
    na = profile_a.get("dominant_need") or profile_a.get("dominant_tendency") or "Predictability"
    nb = profile_b.get("dominant_need") or profile_b.get("dominant_tendency") or "Predictability"

    need_score    = _pair(NEED_COMPAT,    na,                           nb)
    mindset_score = _pair(MINDSET_COMPAT, pa_m := profile_a.get("mindset"), pb_m := profile_b.get("mindset"), 70)
    belief_score  = _pair(BELIEF_COMPAT,  profile_a.get("belief"),          profile_b.get("belief"),          70)
    trait_score   = _pair(TRAIT_COMPAT,   profile_a.get("dominant_trait"),  profile_b.get("dominant_trait"),  70)
    outlook_score = _pair(OUTLOOK_COMPAT, profile_a.get("outlook"),         profile_b.get("outlook"),         70)

    weighted = int(
        need_score    * 0.40 +
        mindset_score * 0.20 +
        belief_score  * 0.18 +
        trait_score   * 0.12 +
        outlook_score * 0.10
    )

    bd_sim = _breakdown_sim(
        profile_a.get("need_breakdown", profile_a.get("tendency_breakdown", {})),
        profile_b.get("need_breakdown", profile_b.get("tendency_breakdown", {})),
    )
    overall = int(weighted * 0.85 + bd_sim * 0.15)

    pair = (na, nb)
    summary = _NEED_SUMMARIES.get(pair, _NEED_SUMMARIES.get((nb, na),
        "Your daily rhythms have both similarities and differences — "
        "understanding each other's recharge style will build a strong foundation."
    ))
    inference = _NEED_INFERENCES.get(pair, _NEED_INFERENCES.get((nb, na),
        "Talk openly about how you each like to structure — or not structure — your days."
    ))

    findings = _findings(profile_a, profile_b, na, nb, overall)

    breakdown_result = {
        "need":    {"score": need_score,    "label": _match_label(need_score),    "a": na,                         "b": nb},
        "mindset": {"score": mindset_score, "label": _match_label(mindset_score), "a": pa_m,                       "b": pb_m},
        "belief":  {"score": belief_score,  "label": _match_label(belief_score),  "a": profile_a.get("belief"),    "b": profile_b.get("belief")},
        "trait":   {"score": trait_score,   "label": _match_label(trait_score),   "a": profile_a.get("dominant_trait"), "b": profile_b.get("dominant_trait")},
        "outlook": {"score": outlook_score, "label": _match_label(outlook_score), "a": profile_a.get("outlook"),   "b": profile_b.get("outlook")},
    }

    return {
        "overall_score": overall,
        "match_label":   _match_label(overall),
        "label":         _match_label(overall),
        "summary":       summary,
        "findings":      findings,
        "inference":     inference,
        "breakdown":     breakdown_result,
        # Finance-alias keys (so existing frontend compat code still works)
        "finance_score":    overall,
        "finance_match":    _match_label(overall),
        "finance_summary":  summary,
        "finance_inference": inference,
        "routine_score":    None,
        "routine_match":    None,
        "routine_summary":  None,
        "routine_inference": None,
    }
