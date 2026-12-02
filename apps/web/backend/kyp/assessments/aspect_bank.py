"""
Multi-aspect assessment bank — all 17 aspects of life, told as one story.

The scenes run as a single continuous narrative — a chapter of the person's
life — moving from their mornings through work, money, home, relationships and
the bigger questions. Each scene is a concrete, practical situation (never a
direct question) and targets the parameter(s) most revealing for that aspect.
Cap: 2 scenes per aspect.

Option values are drawn from these pools:
  mindset  → Growth / Fixed / Scarcity / Abundance / Optimistic / Pessimistic /
             Neutral / Conservative / Focused / Compromising
  belief   → Open / Limiting
  traits   → Analytical / creative / collaborative / sporty / Controlling /
             Forgiving / Co-operative / grudgeful / empathetic / sympathetic /
             fearful / inclusive / exclusive / self-centered / hopeful / Disciplined
  outlook  → Undeserving / Hopeful / GoGetter / Trusting / Givingup
  needs    → curated per aspect from the shared needs pool

The order below IS the story order — extend by weaving scenes into the arc.
"""
from __future__ import annotations


def _opt(label: str, value: str) -> dict:
    return {"label": label, "value": value}


def _q(parameter: str, text: str, options: list[dict]) -> dict:
    return {"parameter": parameter, "text": text, "options": options}


ASPECTS: list[dict] = [
    # ── 1. Daily Routine ───────────────────────────────────────────────────
    {
        "key": "daily_routine", "name": "Daily Routine",
        "questions": [
            _q("needs",
               "It's the start of an ordinary day. Your alarm hasn't gone off yet, and for once "
               "the morning is completely open — nothing you have to do. As you lie there, what "
               "are you quietly hoping the day will feel like?",
               [
                   _opt("Open and mine — I'll move through it however I feel, with nothing pinning me down.", "freedom"),
                   _opt("Ordered — I'm already picturing the sequence of things I'll do, and it feels good.", "Structure"),
                   _opt("Surprising — I'd love for the day to take an unexpected turn.", "spontaneity"),
                   _opt("Slow and soft — no rush, just easy, restful hours.", "Relaxation"),
               ]),
            _q("traits",
               "You ease into the day — but within the hour it all goes sideways. Something urgent "
               "lands, and the shape of your morning is gone. In the middle of the mess, what do "
               "you find yourself doing?",
               [
                   _opt("Quietly re-drawing the plan in my head and getting back on track, step by step.", "Disciplined"),
                   _opt("Rolling with it — finding a clever way to turn the chaos into something workable.", "creative"),
                   _opt("Reaching out to the people around me so we can untangle it together.", "Co-operative"),
                   _opt("Feeling my chest tighten — the sudden change leaves me rattled and off-balance.", "fearful"),
               ]),
        ],
    },
    # ── 2. Health & Wellness ───────────────────────────────────────────────
    {
        "key": "health_wellness", "name": "Health & Wellness",
        "questions": [
            _q("needs",
               "As the day goes on, your body starts speaking up — a little worn, a little stretched "
               "thin. If you listened to it honestly, what would it be asking for?",
               [
                   _opt("To be gentle with myself — a little tenderness and care.", "self-care"),
                   _opt("To move — a walk, a workout, something that makes me feel alive again.", "movement/exercise"),
                   _opt("To properly rest — real sleep, and permission to slow down.", "rest/sleep"),
                   _opt("To feel calm and safe — less noise, less pressure, more steadiness.", "safety"),
               ]),
            _q("mindset",
               "Later, you notice you've let a small promise to yourself slip — the movement you "
               "skipped, a few choices you'd rather not have made. Alone with that thought, what "
               "runs through your mind?",
               [
                   _opt("It's okay — I'm learning as I go. I'll adjust and keep getting better.", "Growth"),
                   _opt("A sinking 'this is just how I am' — like I'm not really built for this.", "Fixed"),
                   _opt("A clear resolve — I refocus and get straight back to it.", "Focused"),
                   _opt("A softer voice — I ease up and look for a gentler middle path.", "Compromising"),
               ]),
        ],
    },
    # ── 3. Food ────────────────────────────────────────────────────────────
    {
        "key": "food", "name": "Food",
        "questions": [
            _q("needs",
               "Evening comes, and a meal is in front of you after a long day. Beyond just filling "
               "up, what are you really reaching for in that moment?",
               [
                   _opt("Comfort — food that soothes and feels like home.", "comfort"),
                   _opt("Delight — I love flavour, treats, the sheer joy of eating.", "Joy"),
                   _opt("Company — a shared meal matters more than the food itself.", "Connection"),
                   _opt("Nourishment — I think about what actually keeps me well.", "WELL-BEING"),
               ]),
            _q("traits",
               "Day to day, when it comes to how you eat, which sounds most like you?",
               [
                   _opt("Disciplined — I plan and stick to what's good for me.", "Disciplined"),
                   _opt("Playful — I love experimenting and trying new things.", "creative"),
                   _opt("Easy-going — I happily eat whatever works for everyone.", "Co-operative"),
                   _opt("Particular — I like things a certain way and find it hard to bend.", "Controlling"),
               ]),
        ],
    },
    # ── 4. Work Life Balance ───────────────────────────────────────────────
    {
        "key": "work_life_balance", "name": "Work Life Balance",
        "questions": [
            _q("needs",
               "The next morning, work has crept into hours that were meant for the rest of your "
               "life. In that tug-of-war, what do you most need to protect?",
               [
                   _opt("Balance — I need the two sides to stay in healthy proportion.", "balance"),
                   _opt("Space — room that's mine, away from work's reach.", "space"),
                   _opt("Real downtime — rest that work can't eat into.", "Relaxation"),
                   _opt("Clear lines — boundaries so each has its own place.", "Structure"),
               ]),
            _q("mindset",
               "When the balance tips and work spills over, how do you tend to see it?",
               [
                   _opt("I take charge and firmly re-set my priorities.", "Focused"),
                   _opt("I look for a give-and-take that keeps everyone okay.", "Compromising"),
                   _opt("I trust it's just a phase and it'll even out soon.", "Optimistic"),
                   _opt("I brace myself — it usually only gets more demanding.", "Pessimistic"),
               ]),
        ],
    },
    # ── 5. Professional and Career ─────────────────────────────────────────
    {
        "key": "career", "name": "Professional & Career",
        "questions": [
            _q("outlook",
               "In a rare pause, you find yourself thinking about where your working life is really "
               "headed. What's the stance underneath your thoughts?",
               [
                   _opt("Driven — I chase the next step and make things happen.", "GoGetter"),
                   _opt("Hopeful — good things are coming if I keep at it.", "Hopeful"),
                   _opt("Trusting — the right doors will open, with the right people.", "Trusting"),
                   _opt("Honestly, I've stopped expecting much to change.", "Givingup"),
               ]),
            _q("mindset",
               "Then a bigger challenge lands — a role or task beyond anything you've done before. "
               "What's your first inner response?",
               [
                   _opt("Excitement — a chance to stretch and learn.", "Growth"),
                   _opt("Doubt — maybe I'm just not cut out for this.", "Fixed"),
                   _opt("Resolve — I map it out and get to work.", "Focused"),
                   _opt("Caution — I'd rather stick to what I know I can do.", "Conservative"),
               ]),
        ],
    },
    # ── 6. Finance ─────────────────────────────────────────────────────────
    {
        "key": "finance", "name": "Finance",
        "questions": [
            _q("mindset",
               "Money sits quietly behind so much of it. When you picture your finances over the "
               "years ahead, what's the feeling underneath?",
               [
                   _opt("A quiet ease — there's enough, and somehow more always finds its way to me.", "Abundance"),
                   _opt("A tightness — I worry it won't stretch far enough, so I hold on carefully.", "Scarcity"),
                   _opt("A spark — money feels like something I can build and grow if I put in the work.", "Growth"),
                   _opt("A pull toward caution — I'd rather guard what I have than reach for more.", "Conservative"),
               ]),
            _q("outlook",
               "One evening a message arrives: a real opportunity — but it would take some of your "
               "money and a genuine leap of faith. You read it twice. What does your gut do?",
               [
                   _opt("Lights up — I back myself, and I'm already thinking how to make it work.", "GoGetter"),
                   _opt("Leans on the people I trust — if we go in together, I'll move.", "Trusting"),
                   _opt("Hesitates — a small voice wonders if good things like this are meant for me.", "Undeserving"),
                   _opt("Deflates — I've seen these fall apart before, so I quietly let it go.", "Givingup"),
               ]),
        ],
    },
    # ── 7. Luxuries ────────────────────────────────────────────────────────
    {
        "key": "luxuries", "name": "Luxuries",
        "questions": [
            _q("mindset",
               "Walking home, you pass something lovely you've long wanted — well beyond the "
               "everyday. What feeling rises up?",
               [
                   _opt("Ease — I can enjoy nice things; there's room for that.", "Abundance"),
                   _opt("Guilt — it feels like money I shouldn't be spending.", "Scarcity"),
                   _opt("Indifference — it's nice, but I don't really need it.", "Neutral"),
                   _opt("Restraint — I'd rather save than splurge.", "Conservative"),
               ]),
            _q("needs",
               "And when you do treat yourself, what is the treat really giving you?",
               [
                   _opt("Pure joy — the simple pleasure of it.", "Joy"),
                   _opt("Comfort — ease and a softer life.", "comfort"),
                   _opt("A sense of dignity — feeling I've arrived, that I matter.", "dignity"),
                   _opt("Beauty — I love being surrounded by lovely things.", "beauty"),
               ]),
        ],
    },
    # ── 8. Lifestyle ───────────────────────────────────────────────────────
    {
        "key": "lifestyle", "name": "Lifestyle",
        "questions": [
            _q("needs",
               "Step back for a moment and picture the whole shape of your life — the way you live "
               "day to day. What matters most in that picture?",
               [
                   _opt("Freedom — the ability to live on my own terms.", "freedom"),
                   _opt("Adventure — a life full of new experiences.", "Adventure"),
                   _opt("Peace — a calm, simple, unhurried life.", "PEACE"),
                   _opt("Standing — a life that reflects success and influence.", "Power in my world"),
               ]),
            _q("traits",
               "In how you actually live it out, which fits you best?",
               [
                   _opt("Ordered and intentional — I like a well-run life.", "Disciplined"),
                   _opt("Active and energetic — always on the move.", "sporty"),
                   _opt("Expressive and original — I do things my own way.", "creative"),
                   _opt("Private and low-key — I keep my world small and mine.", "exclusive"),
               ]),
        ],
    },
    # ── 9. Social Interaction ──────────────────────────────────────────────
    {
        "key": "social", "name": "Social Interaction",
        "questions": [
            _q("traits",
               "The weekend arrives, and with it, people — a gathering fills with faces, some known, "
               "many not. Which is truest of you there?",
               [
                   _opt("I light up — I love drawing people in and connecting widely.", "inclusive"),
                   _opt("I tune into how others feel and help them feel at ease.", "empathetic"),
                   _opt("I stick with my few close people and keep it small.", "exclusive"),
                   _opt("I feel on edge — big groups drain and unnerve me.", "fearful"),
               ]),
            _q("needs",
               "And what do you most want from your time with others?",
               [
                   _opt("Belonging — the warmth of being part of something.", "belonging"),
                   _opt("To be heard — to feel genuinely listened to.", "To be heard"),
                   _opt("Fun — laughter and lightness.", "Fun & Play"),
                   _opt("Space — connection, but with room to breathe.", "space"),
               ]),
        ],
    },
    # ── 10. Entertainment & Vacations ──────────────────────────────────────
    {
        "key": "entertainment", "name": "Entertainment & Vacations",
        "questions": [
            _q("needs",
               "A real break is finally on the horizon. When you imagine it, what does it most need "
               "to give you?",
               [
                   _opt("Adventure — somewhere new, something thrilling.", "Adventure"),
                   _opt("Rest — nothing to do but unwind.", "Relaxation"),
                   _opt("Excitement — packed with fun and energy.", "Excitement"),
                   _opt("Togetherness — precious time with people I love.", "Connection"),
               ]),
            _q("mindset",
               "As you plan that break, how do you go about it?",
               [
                   _opt("I plan it carefully so nothing's left to chance.", "Focused"),
                   _opt("I balance everyone's wishes into the plan.", "Compromising"),
                   _opt("I keep it loose and trust it'll be wonderful.", "Optimistic"),
                   _opt("I stick to places and plans I already know and trust.", "Conservative"),
               ]),
        ],
    },
    # ── 11. Conflict Resolution ────────────────────────────────────────────
    {
        "key": "conflict", "name": "Conflict Resolution",
        "questions": [
            _q("traits",
               "Not everything is smooth. A disagreement flares with someone close, voices rising. "
               "In the heat of it, what do you do?",
               [
                   _opt("I try to find common ground and work it out together.", "Co-operative"),
                   _opt("I let go quickly — I'd rather forgive than hold on.", "Forgiving"),
                   _opt("I push to have it settled my way.", "Controlling"),
                   _opt("I go quiet, but it stays with me for a long time.", "grudgeful"),
               ]),
            _q("belief",
               "When it's over, what do you believe about whether things between you can truly be "
               "repaired?",
               [
                   _opt("Absolutely — people can grow, and almost anything can heal.", "Open"),
                   _opt("Usually — with honest effort, most things mend.", "Open"),
                   _opt("Sometimes — but some rifts just don't really close.", "Limiting"),
                   _opt("Not really — once something breaks, it tends to stay broken.", "Limiting"),
               ]),
        ],
    },
    # ── 12. Children ───────────────────────────────────────────────────────
    {
        "key": "children", "name": "Children",
        "questions": [
            _q("needs",
               "Your thoughts turn to the children in your life — now, or someday. What do you most "
               "want to give them?",
               [
                   _opt("Warmth — love, patience, and gentle care.", "nurturing"),
                   _opt("Freedom — room to become who they truly are.", "freedom"),
                   _opt("Structure — steady guidance and clear boundaries.", "Structure"),
                   _opt("Protection — to keep them safe from harm.", "Protection"),
               ]),
            _q("traits",
               "And in a moment when a child is testing every limit, which is most you?",
               [
                   _opt("Patient — I try to understand what's underneath it.", "empathetic"),
                   _opt("Firm and consistent — limits matter.", "Disciplined"),
                   _opt("Easy-going — I let a lot slide with a smile.", "Forgiving"),
                   _opt("Overwhelmed — I worry I'm getting it wrong.", "fearful"),
               ]),
        ],
    },
    # ── 13. Parents ────────────────────────────────────────────────────────
    {
        "key": "parents", "name": "Parents",
        "questions": [
            _q("traits",
               "Your thoughts turn, too, to those who raised you — or who stood in that place. How "
               "do you tend to relate to them now?",
               [
                   _opt("With warmth — I accept them, flaws and all.", "Forgiving"),
                   _opt("With care — I show up and share the load.", "Co-operative"),
                   _opt("With some old hurt I still quietly carry.", "grudgeful"),
                   _opt("With distance — I keep some space between us.", "exclusive"),
               ]),
            _q("needs",
               "And underneath it all, what do you most long for in that relationship?",
               [
                   _opt("Acceptance — to be loved as I am.", "acceptance"),
                   _opt("Respect — to be seen as my own person.", "respect/self-respect"),
                   _opt("Closeness — a deeper, warmer bond.", "closeness"),
                   _opt("Peace — an easy, drama-free connection.", "peace-of-mind"),
               ]),
        ],
    },
    # ── 14. Culture and Family Traditions ──────────────────────────────────
    {
        "key": "traditions", "name": "Culture & Family Traditions",
        "questions": [
            _q("belief",
               "A family gathering brings out the old traditions and expectations. Inside, how do "
               "you hold them?",
               [
                   _opt("Freely — I keep what serves us and let the rest evolve.", "Open"),
                   _opt("Openly — I respect them, but I question them too.", "Open"),
                   _opt("Dutifully — I mostly follow them as they are.", "Limiting"),
                   _opt("Strictly — traditions aren't really mine to change.", "Limiting"),
               ]),
            _q("mindset",
               "When those traditions clash with how you'd like to live, what's your approach?",
               [
                   _opt("I find a middle way that honours both.", "Compromising"),
                   _opt("I lean toward preserving what's been passed down.", "Conservative"),
                   _opt("I see room to adapt and grow them.", "Growth"),
                   _opt("I hold firmly to what I believe is right.", "Focused"),
               ]),
        ],
    },
    # ── 15. Religious and Spiritual Outlook ────────────────────────────────
    {
        "key": "spiritual", "name": "Religious & Spiritual Outlook",
        "questions": [
            _q("belief",
               "In a quiet moment, the bigger questions surface — meaning, and whether there's "
               "something greater than us. Where do you find yourself?",
               [
                   _opt("Open and seeking — I stay curious about the mystery.", "Open"),
                   _opt("Open — I hold space for something beyond the visible.", "Open"),
                   _opt("Doubtful — I lean toward what I can see and know.", "Limiting"),
                   _opt("Settled that this is all there is.", "Limiting"),
               ]),
            _q("outlook",
               "And when life turns hard, where does your spirit go?",
               [
                   _opt("To hope — I believe there's light ahead.", "Hopeful"),
                   _opt("To trust — that something is holding it all, and me.", "Trusting"),
                   _opt("To despair sometimes — I lose my footing.", "Givingup"),
                   _opt("To doubt I'm worthy of grace or good fortune.", "Undeserving"),
               ]),
        ],
    },
    # ── 16. Sexual Needs ───────────────────────────────────────────────────
    {
        "key": "intimacy", "name": "Sexual & Intimate Needs",
        "questions": [
            _q("needs",
               "In your closest, most intimate relationship, what do you most need to feel?",
               [
                   _opt("Deep connection — emotional closeness above all.", "Connection"),
                   _opt("Affection and touch — physical warmth matters to me.", "Touch"),
                   _opt("To be truly known — seen fully, and accepted.", "to know and be known"),
                   _opt("Safety — trust and comfort before anything else.", "safety"),
               ]),
            _q("traits",
               "And in intimacy itself, which is closest to how you show up?",
               [
                   _opt("Attuned — I focus on my partner's needs and feelings.", "empathetic"),
                   _opt("Playful and open — I enjoy exploring together.", "creative"),
                   _opt("Private — I open up slowly, and only with deep trust.", "exclusive"),
                   _opt("Guarded — vulnerability here doesn't come easily.", "fearful"),
               ]),
        ],
    },
    # ── 17. Intellectual Thoughts ──────────────────────────────────────────
    {
        "key": "intellectual", "name": "Intellectual Thoughts",
        "questions": [
            _q("mindset",
               "When you come across an idea that challenges what you believe, what happens in you?",
               [
                   _opt("I get curious — I love having my mind expanded.", "Growth"),
                   _opt("I resist — I prefer my views to stay put.", "Fixed"),
                   _opt("I stay even — I weigh it without much stir.", "Neutral"),
                   _opt("I dig in — I want to examine it properly.", "Focused"),
               ]),
            _q("traits",
               "And left alone with your thoughts, where does your mind naturally wander?",
               [
                   _opt("To analysing — taking things apart to understand them.", "Analytical"),
                   _opt("To imagining — dreaming up ideas and possibilities.", "creative"),
                   _opt("To hopeful places — picturing how things could be better.", "hopeful"),
                   _opt("To worries — my mind drifts to what could go wrong.", "fearful"),
               ]),
        ],
    },
]
