"""
KYP seed question bank — Daily Routine parameter.
5 questions, 4 options each.
Option order: A=Structure  B=Freedom  C=Rest  D=Predictability
"""

QUESTION_BANK = [
    {
        "id": "rtn_1",
        "aspect": "Morning",
        "parameter_type": "routine",
        "text": (
            "It's a weekday morning and your alarm goes off. "
            "Which of these best describes how your mornings usually go?"
        ),
        "position": 1,
        "targeting_rules": {},
        "options": [
            {
                "label": "I follow the same sequence every morning — it helps me start the day feeling in control.",
                "parameter_weights": {
                    "routine_need": {"Structure": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "It depends on how I feel — some mornings are slow, some are quick. I dislike rigid routines.",
                "parameter_weights": {
                    "routine_need": {"Freedom": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 2},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "Mornings are genuinely tough for me — I almost never feel fully rested when the day starts.",
                "parameter_weights": {
                    "routine_need": {"Rest": 2},
                    "mindset": {"Pessimistic": 2},
                    "belief": {"Limiting": 1},
                    "traits": {"Exclusive": 1},
                    "outlook": {"GiveUp": 1},
                },
            },
            {
                "label": "I keep it consistent — same time, same habits every day. Any change throws off my whole day.",
                "parameter_weights": {
                    "routine_need": {"Predictability": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
        ],
    },
    {
        "id": "rtn_2",
        "aspect": "Unexpected Time",
        "parameter_type": "routine",
        "text": (
            "Your evening plans get cancelled last minute and you suddenly have 3 free hours. "
            "What do you do with them?"
        ),
        "position": 2,
        "targeting_rules": {},
        "options": [
            {
                "label": "I use the time well — clear pending tasks, plan tomorrow, organise something at home.",
                "parameter_weights": {
                    "routine_need": {"Structure": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 2},
                },
            },
            {
                "label": "Something spontaneous — a walk, a show, or just wherever the mood takes me.",
                "parameter_weights": {
                    "routine_need": {"Freedom": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 2},
                    "traits": {"Inclusive": 2},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "I rest — my body probably needed it more than any plan would have.",
                "parameter_weights": {
                    "routine_need": {"Rest": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Exclusive": 2},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "I feel a bit restless — I'm so used to having plans that empty time feels strange.",
                "parameter_weights": {
                    "routine_need": {"Predictability": 2},
                    "mindset": {"Pessimistic": 1},
                    "belief": {"Limiting": 1},
                    "traits": {"Exclusive": 1},
                    "outlook": {"GiveUp": 1},
                },
            },
        ],
    },
    {
        "id": "rtn_3",
        "aspect": "Free Weekend",
        "parameter_type": "routine",
        "text": (
            "You have a completely free weekend ahead — no plans, no commitments, nothing scheduled. "
            "How do you feel about it?"
        ),
        "position": 3,
        "targeting_rules": {},
        "options": [
            {
                "label": "A little anxious. I end up making plans anyway — free time without purpose feels wasted.",
                "parameter_weights": {
                    "routine_need": {"Structure": 2},
                    "mindset": {"Pessimistic": 1},
                    "belief": {"Limiting": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "Excited. Unstructured time is when I feel most free and most like myself.",
                "parameter_weights": {
                    "routine_need": {"Freedom": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 2},
                    "traits": {"Inclusive": 2},
                    "outlook": {"Hopeful": 2},
                },
            },
            {
                "label": "Relieved. No pressure, no agenda — exactly what I need to actually feel rested.",
                "parameter_weights": {
                    "routine_need": {"Rest": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Exclusive": 2},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "I appreciate it but I quietly build a routine anyway — same meal times, same sleep schedule.",
                "parameter_weights": {
                    "routine_need": {"Predictability": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
        ],
    },
    {
        "id": "rtn_4",
        "aspect": "After a Long Week",
        "parameter_type": "routine",
        "text": (
            "It's been a draining week at work. How do you most want to spend your Saturday?"
        ),
        "position": 4,
        "targeting_rules": {},
        "options": [
            {
                "label": "I have a loose plan — some errands, one outing, some me-time. Balance feels good.",
                "parameter_weights": {
                    "routine_need": {"Structure": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 2},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "No plan. I'll decide in the morning — maybe a meetup, maybe a solo trip, maybe nothing.",
                "parameter_weights": {
                    "routine_need": {"Freedom": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 2},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 2},
                },
            },
            {
                "label": "Quiet. The least stimulation possible — home, slow morning, maybe one call I actually enjoy.",
                "parameter_weights": {
                    "routine_need": {"Rest": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Exclusive": 2},
                    "outlook": {"Hopeful": 1},
                },
            },
            {
                "label": "Familiar things — my usual spot, the same people, my afternoon nap. Comfort in routine.",
                "parameter_weights": {
                    "routine_need": {"Predictability": 2},
                    "mindset": {"Optimistic": 1},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 1},
                },
            },
        ],
    },
    {
        "id": "rtn_5",
        "aspect": "When Plans Break",
        "parameter_type": "routine",
        "text": (
            "Your carefully planned week starts falling apart by Tuesday — "
            "an unexpected work issue, a family urgency, something unplanned. What's your reaction?"
        ),
        "position": 5,
        "targeting_rules": {},
        "options": [
            {
                "label": "I re-plan immediately. Even an imperfect new schedule feels better than no plan at all.",
                "parameter_weights": {
                    "routine_need": {"Structure": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 1},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 2},
                },
            },
            {
                "label": "I lean into it. I was never rigidly attached to the plan — this just changes what's next.",
                "parameter_weights": {
                    "routine_need": {"Freedom": 2},
                    "mindset": {"Optimistic": 2},
                    "belief": {"Open": 2},
                    "traits": {"Inclusive": 1},
                    "outlook": {"Hopeful": 2},
                },
            },
            {
                "label": "I find it exhausting. Disruption drains me more than it does most people — I need recovery time.",
                "parameter_weights": {
                    "routine_need": {"Rest": 2},
                    "mindset": {"Pessimistic": 2},
                    "belief": {"Limiting": 1},
                    "traits": {"Exclusive": 2},
                    "outlook": {"GiveUp": 1},
                },
            },
            {
                "label": "It genuinely stresses me. I rely on things going as planned — surprises are hard for me to absorb.",
                "parameter_weights": {
                    "routine_need": {"Predictability": 2},
                    "mindset": {"Pessimistic": 2},
                    "belief": {"Limiting": 2},
                    "traits": {"Exclusive": 1},
                    "outlook": {"GiveUp": 2},
                },
            },
        ],
    },
]
