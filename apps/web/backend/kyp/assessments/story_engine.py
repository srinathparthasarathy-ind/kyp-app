"""
Offline story-flow question engine — Daily Routine aspect of life.

Generates ONE question at a time (never predetermined), as a continuous
narrative that flows from the person's previous answer. Two people get a
similar story but different scenes / wording / option order, so answers are
not directly comparable.

Coverage: 5 parameters, each probed twice across a 10-scene arc —
  needs    → Structure / Freedom / Rest / Predictability   (routine_need)
  mindset  → Optimistic / Pessimistic
  belief   → Open / Limiting
  traits   → Inclusive / Exclusive
  outlook  → Hopeful / GiveUp

Everything is deterministic per session-id (so a question is stable if
rebuilt) but differs across sessions (so people diverge). No external API.
"""
from __future__ import annotations

import random
import uuid
from collections import defaultdict
from typing import Optional

# ─── Parameter wiring ───────────────────────────────────────────────────────

PARAM_KEY = {
    "needs":   "routine_need",
    "mindset": "mindset",
    "belief":  "belief",
    "traits":  "traits",
    "outlook": "outlook",
}

# Light personality correlations applied to the *strong* options only, so the
# final profile feels coherent without drowning each parameter's own signal.
CORRELATE = {
    "Optimistic":  ("outlook", "Hopeful"),
    "Pessimistic": ("outlook", "GiveUp"),
    "Open":        ("traits",  "Inclusive"),
    "Limiting":    ("traits",  "Exclusive"),
    "Inclusive":   ("belief",  "Open"),
    "Exclusive":   ("belief",  "Limiting"),
    "Hopeful":     ("mindset", "Optimistic"),
    "GiveUp":      ("mindset", "Pessimistic"),
}

# Story arc — the parameter probed at each scene, in narrative order.
PARAM_CYCLE = ["needs", "mindset", "belief", "traits", "outlook"]


# ─── Option builders ────────────────────────────────────────────────────────

def _need_opt(label: str, need: str) -> dict:
    return {"label": label, "pole": need,
            "parameter_weights": {"routine_need": {need: 2}}}


def _bin_opt(label: str, param: str, pole: str, strength: int) -> dict:
    """Binary-parameter option. strength 2 = strong, 1 = mild."""
    weights = {PARAM_KEY[param]: {pole: strength}}
    if strength >= 2 and pole in CORRELATE:
        sk, sp = CORRELATE[pole]
        weights[PARAM_KEY[sk]] = {sp: 1}
    return {"label": label, "pole": pole, "parameter_weights": weights}


def _n(label, need):              # shorthand for needs options
    return _need_opt(label, need)


def _b(label, param, pole, strong):
    return _bin_opt(label, param, pole, 2 if strong else 1)


# ─── Scene bank ─────────────────────────────────────────────────────────────
# Each parameter has several scene variants; a session uses non-repeating
# variants for its two slots, and different sessions draw different variants.

SCENES: dict[str, list[dict]] = {
    "needs": [
        {"aspect": "Morning", "param": "needs", "text":
         "Your alarm goes off on a normal weekday. Before you even get up, what's the shape of the morning in your head?",
         "options": [
             _n("I already know the exact sequence — wake, move, wash, out the door. The plan is what gets me going.", "Structure"),
             _n("Nothing fixed. I'll see what I feel like and let the morning take its own shape.", "Freedom"),
             _n("I want to ease in slowly — no rush, a little quiet before anything begins.", "Rest"),
             _n("The same comfortable routine I do every day. The familiarity is what I like.", "Predictability"),
         ]},
        {"aspect": "Free Weekend", "param": "needs", "text":
         "A whole weekend opens up with nothing booked. What's your honest first reaction?",
         "options": [
             _n("I'll block it into things to get done so it doesn't just slip away.", "Structure"),
             _n("Finally — I'll decide moment to moment and go wherever the mood takes me.", "Freedom"),
             _n("Perfect. I just want to slow right down and recover.", "Rest"),
             _n("I'll keep my usual weekend rhythm going — it's what feels right.", "Predictability"),
         ]},
        {"aspect": "Evening", "param": "needs", "text":
         "It's the end of an ordinary day and the evening is finally yours. How does it usually go?",
         "options": [
             _n("I run through my evening checklist — tidy up, prep for tomorrow, then relax.", "Structure"),
             _n("No template. Some nights out, some nights in — whatever I feel like.", "Freedom"),
             _n("I switch everything off and protect the quiet. Evenings are for recharging.", "Rest"),
             _n("The same wind-down as always — same time, same habits. It settles me.", "Predictability"),
         ]},
    ],
    "mindset": [
        {"aspect": "A Habit Slips", "param": "mindset", "text":
         "You started a new morning habit this week but skipped it three of the days. What runs through your head?",
         "options": [
             _b("No big deal — I still did it the other days. I'll only get more consistent from here.", "mindset", "Optimistic", True),
             _b("A bit annoyed, but I'll pick it back up. These things take a few tries.", "mindset", "Optimistic", False),
             _b("I'm not sure this one is going to stick, honestly.", "mindset", "Pessimistic", False),
             _b("I knew it — I never manage to keep these things going.", "mindset", "Pessimistic", True),
         ]},
        {"aspect": "A Packed Day", "param": "mindset", "text":
         "You wake up to a packed, demanding day already stacked with things to do. What's your gut feeling about how it'll go?",
         "options": [
             _b("I've got this — it'll come together, probably better than I expect.", "mindset", "Optimistic", True),
             _b("It'll be fine once I get into the swing of it.", "mindset", "Optimistic", False),
             _b("Could be a rough one. I'll just try to get through it.", "mindset", "Pessimistic", False),
             _b("Today's going to be a mess. It usually is when it's like this.", "mindset", "Pessimistic", True),
         ]},
        {"aspect": "Something New", "param": "mindset", "text":
         "Someone hands you a brand-new tool for organising your days. Before you've even tried it, what's your expectation?",
         "options": [
             _b("This could really help — I'm genuinely keen to see what it does for me.", "mindset", "Optimistic", True),
             _b("Worth a shot, might turn out useful.", "mindset", "Optimistic", False),
             _b("Probably won't change much for me.", "mindset", "Pessimistic", False),
             _b("These things never work for me. Bit of a waste of time.", "mindset", "Pessimistic", True),
         ]},
    ],
    "belief": [
        {"aspect": "A Different Way", "param": "belief", "text":
         "A friend swears by a way of running the day that's the opposite of how you've always done it. Your honest response?",
         "options": [
             _b("Interesting — I'll try it for a week and see if it actually works better for me.", "belief", "Open", True),
             _b("Maybe. I could give parts of it a go.", "belief", "Open", False),
             _b("Sounds nice for them, probably not for me.", "belief", "Limiting", False),
             _b("That just isn't how I'm built. It wouldn't work for someone like me.", "belief", "Limiting", True),
         ]},
        {"aspect": "Can People Change?", "param": "belief", "text":
         "You read that people can genuinely rewire their daily habits at any age. Does that feel true for you?",
         "options": [
             _b("Yes — if I put the work in, I can absolutely change how my days run.", "belief", "Open", True),
             _b("I think so, at least up to a point.", "belief", "Open", False),
             _b("Maybe for some people, not really for me.", "belief", "Limiting", False),
             _b("My habits are set. That ship has sailed for me.", "belief", "Limiting", True),
         ]},
        {"aspect": "Stuck in a Rut", "param": "belief", "text":
         "You notice a part of your routine isn't really serving you anymore. What do you believe about fixing it?",
         "options": [
             _b("I can change it — I just need the right approach and a start.", "belief", "Open", True),
             _b("It's probably changeable with some effort.", "belief", "Open", False),
             _b("Hard to say it'll really change.", "belief", "Limiting", False),
             _b("This is just how I am now. No point trying to change it.", "belief", "Limiting", True),
         ]},
    ],
    "traits": [
        {"aspect": "Someone Joins In", "param": "traits", "text":
         "A family member or flatmate asks to join a part of your daily routine — your morning coffee, or an evening walk. How do you respond?",
         "options": [
             _b("Love it — let's build it around both of us. The company makes it better.", "traits", "Inclusive", True),
             _b("Sure, they can join in sometimes.", "traits", "Inclusive", False),
             _b("I'd rather keep most of it just mine.", "traits", "Exclusive", False),
             _b("No — that's my time. I don't want it disrupted.", "traits", "Exclusive", True),
         ]},
        {"aspect": "A Shared Rhythm", "param": "traits", "text":
         "At work the team wants a shared daily check-in that would nudge your personal schedule around a little. Your stance?",
         "options": [
             _b("Happy to adjust mine so we're all in sync.", "traits", "Inclusive", True),
             _b("I can flex a bit to make it work.", "traits", "Inclusive", False),
             _b("I'd prefer they fit around my schedule.", "traits", "Exclusive", False),
             _b("No — my schedule stays as it is. They can work around me.", "traits", "Exclusive", True),
         ]},
        {"aspect": "Planning the Day", "param": "traits", "text":
         "When you plan how your days go, do you factor other people in, or keep it about you?",
         "options": [
             _b("I plan with the people around me — our days are connected.", "traits", "Inclusive", True),
             _b("I keep them in mind here and there.", "traits", "Inclusive", False),
             _b("Mostly I just plan for myself.", "traits", "Exclusive", False),
             _b("It's my plan for my day. Others sort out their own.", "traits", "Exclusive", True),
         ]},
    ],
    "outlook": [
        {"aspect": "The Fourth Try", "param": "outlook", "text":
         "You've tried to fix your sleep schedule three times and it keeps slipping. You're about to try a fourth time. How do you feel heading in?",
         "options": [
             _b("This time I'll tweak the approach — I really believe I can crack it.", "outlook", "Hopeful", True),
             _b("Worth another honest go.", "outlook", "Hopeful", False),
             _b("Not sure why this time would be any different.", "outlook", "GiveUp", False),
             _b("What's the point? It never sticks anyway.", "outlook", "GiveUp", True),
         ]},
        {"aspect": "Six Months Out", "param": "outlook", "text":
         "Picture your ideal daily routine six months from now. How real does it feel?",
         "options": [
             _b("Very real — I can see it, and I trust I'll get there step by step.", "outlook", "Hopeful", True),
             _b("Reachable, with some work.", "outlook", "Hopeful", False),
             _b("Feels a bit like wishful thinking.", "outlook", "GiveUp", False),
             _b("It's a fantasy. My days will look exactly like they do now.", "outlook", "GiveUp", True),
         ]},
        {"aspect": "Back to Square One", "param": "outlook", "text":
         "Your routine went well for a month, then a hectic stretch broke it completely. What now?",
         "options": [
             _b("Once things settle I'll pick it straight back up — this is just a pause.", "outlook", "Hopeful", True),
             _b("I'll get back to it before long.", "outlook", "Hopeful", False),
             _b("Might restart, might not. We'll see.", "outlook", "GiveUp", False),
             _b("No point restarting. It'll just fall apart again.", "outlook", "GiveUp", True),
         ]},
    ],
}

# ─── Narrative connective tissue ──────────────────────────────────────────────

OPENERS = [
    "{name}, let's walk through a few ordinary moments from your week — there are no right answers, just what's true for you. ",
    "Picture a normal week in your life, {name}. We'll move through it moment by moment. ",
    "{name}, imagine the next few days unfolding the way they usually do for you. ",
]
NO_NAME_OPENERS = [
    "Let's walk through a few ordinary moments from your week — there are no right answers, just what's true for you. ",
    "Picture a normal week in your life. We'll move through it moment by moment. ",
    "Imagine the next few days unfolding the way they usually do for you. ",
]

# Bridge sentences keyed by the pole of the *previous* answer, so each new
# scene visibly follows from what the person just chose.
BRIDGES: dict[str, list[str]] = {
    "Structure":      ["You like having a clear plan in place. ", "Knowing the shape of things keeps you steady. "],
    "Freedom":        ["You like keeping your options open. ", "You'd rather not be boxed in. "],
    "Rest":           ["You value slowing down and protecting your energy. ", "Quiet and recovery matter to you. "],
    "Predictability": ["You find comfort in a familiar rhythm. ", "The same reliable beat keeps you grounded. "],
    "Optimistic":     ["You tend to expect things to work out. ", "You're carrying a hopeful read on things. "],
    "Pessimistic":    ["You tend to brace for the worst. ", "You're half-expecting it to go sideways. "],
    "Open":           ["You're willing to try new approaches. ", "You stay open to doing things differently. "],
    "Limiting":       ["You feel some things about you are pretty fixed. ", "Change doesn't feel all that likely to you. "],
    "Inclusive":      ["You like bringing others into your world. ", "You'd happily make room for the people around you. "],
    "Exclusive":      ["You like keeping your own space to yourself. ", "You'd rather hold your time as your own. "],
    "Hopeful":        ["You hold onto hope even when it's hard. ", "You keep believing it can come good. "],
    "GiveUp":         ["Sometimes it feels easier to stop trying. ", "Part of you wonders why you bother. "],
}


# ─── Engine ───────────────────────────────────────────────────────────────────

def _seed(session_id, salt: int) -> random.Random:
    if isinstance(session_id, uuid.UUID):
        base = session_id.int
    else:
        base = int(str(session_id).replace("-", ""), 16)
    return random.Random(base ^ (salt * 0x9E3779B1))


def _plan(session_id, count: int) -> list[tuple[str, int]]:
    """Per-session ordered list of (parameter, variant-index) for each scene."""
    rng = _seed(session_id, 0)
    params = [PARAM_CYCLE[i % len(PARAM_CYCLE)] for i in range(count)]
    used: dict[str, list[int]] = defaultdict(list)
    plan: list[tuple[str, int]] = []
    for p in params:
        pool = list(range(len(SCENES[p])))
        fresh = [i for i in pool if i not in used[p]] or pool
        v = rng.choice(fresh)
        used[p].append(v)
        plan.append((p, v))
    return plan


def _bridge(session_id, index: int, demographics: dict | None,
            prev_question: dict | None, prev_option_index: int | None) -> str:
    demo = demographics or {}
    if index == 0 or not prev_question or prev_option_index is None:
        first_name = (demo.get("full_name") or "").strip().split(" ")[0] if demo.get("full_name") else ""
        rng = _seed(session_id, 777)
        if first_name:
            return rng.choice(OPENERS).replace("{name}", first_name)
        return rng.choice(NO_NAME_OPENERS)
    try:
        pole = prev_question["options"][prev_option_index].get("pole")
    except (IndexError, KeyError, TypeError):
        pole = None
    phrases = BRIDGES.get(pole or "")
    if not phrases:
        return ""
    return _seed(session_id, 1000 + index).choice(phrases)


def build_question(
    session_id,
    index: int,
    count: int,
    demographics: dict | None = None,
    prev_question: dict | None = None,
    prev_option_index: Optional[int] = None,
) -> dict:
    """Build scene `index` of the story for this session — deterministic per
    session, adaptive to the previous answer, varied across people."""
    plan = _plan(session_id, max(count, 1))
    param, variant = plan[index % len(plan)]
    scene = SCENES[param][variant]

    # Shuffle option order so two people don't see options in the same order.
    options = [dict(o) for o in scene["options"]]
    _seed(session_id, index + 1).shuffle(options)

    prefix = _bridge(session_id, index, demographics, prev_question, prev_option_index)

    return {
        "id": f"gen_{index:03d}",
        "aspect": scene["aspect"],
        "parameter_type": param,
        "text": prefix + scene["text"],
        "options": options,
    }
