import { useParams, useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { assessmentsApi } from "@/services/api";

interface RoutineProfile {
  dominant_need: string;
  need_breakdown: Record<string, number>;
  routine_summary: string;
  mindset: string | null;
  belief: string | null;
  dominant_trait: string | null;
  outlook: string | null;
  aspect_coverage: string[];
}

const NEED_STYLES: Record<string, { bg: string; text: string; border: string; bar: string }> = {
  Structure:     { bg: "bg-blue-50",   text: "text-blue-800",   border: "border-blue-200",   bar: "bg-blue-400"   },
  Freedom:       { bg: "bg-emerald-50",text: "text-emerald-800",border: "border-emerald-200",bar: "bg-emerald-400"},
  Rest:          { bg: "bg-violet-50", text: "text-violet-800", border: "border-violet-200", bar: "bg-violet-400" },
  Predictability:{ bg: "bg-amber-50",  text: "text-amber-800",  border: "border-amber-200",  bar: "bg-amber-400"  },
};

const NEED_ICONS: Record<string, string> = {
  Structure:      "📋",
  Freedom:        "🌿",
  Rest:           "🌙",
  Predictability: "🔁",
};

const PARAM_LABELS: Record<string, Record<string, string>> = {
  mindset: { Optimistic: "Optimistic", Pessimistic: "Pessimistic" },
  belief:  { Open: "Open mindset", Limiting: "Limiting mindset" },
  dominant_trait: { Inclusive: "Inclusive", Exclusive: "Selective" },
  outlook: { Hopeful: "Hopeful", GiveUp: "Tends to give up" },
};

const PARAM_COLORS: Record<string, Record<string, string>> = {
  mindset:        { Optimistic: "bg-green-100 text-green-700",  Pessimistic: "bg-rose-100 text-rose-700" },
  belief:         { Open: "bg-sky-100 text-sky-700",            Limiting: "bg-gray-100 text-gray-600" },
  dominant_trait: { Inclusive: "bg-teal-100 text-teal-700",     Exclusive: "bg-purple-100 text-purple-700" },
  outlook:        { Hopeful: "bg-emerald-100 text-emerald-700", GiveUp: "bg-orange-100 text-orange-700" },
};

// Build a 4-5 sentence narrative from the answer-derived profile.
const NEED_DESC: Record<string, string> = {
  Structure:      "a clear plan and an organised, intentional day",
  Freedom:        "open, flexible days you can shape as you go",
  Rest:           "calm, unhurried time to properly recharge",
  Predictability: "familiar, steady rhythms you can rely on",
};

function buildNarrative(p: RoutineProfile): string {
  const need = p.dominant_need || "Predictability";
  const breakdown = p.need_breakdown || {};
  const sorted = Object.entries(breakdown).sort((a, b) => b[1] - a[1]);
  const sentences: string[] = [];

  // 1 — dominant need (and a close second, if the answers were split)
  let s1 = `Across the scenarios, your daily routine centres on ${NEED_DESC[need] ?? "a rhythm that's your own"}.`;
  if (sorted.length > 1 && sorted[0][0] === need && sorted[1][1] > 0 && sorted[1][1] >= sorted[0][1] - 1) {
    s1 += ` Your answers also leaned strongly toward ${sorted[1][0].toLowerCase()}, so you comfortably blend the two.`;
  }
  sentences.push(s1);

  // 2 — mindset
  if (p.mindset) {
    sentences.push(
      p.mindset === "Optimistic"
        ? "You generally expect things to work out, which helps you bounce back when your routine gets disrupted."
        : "You tend to brace for the worst, so disruptions to your routine can weigh on you more than they need to."
    );
  }

  // 3 — belief + outlook toward change
  const b = p.belief === "Open" ? "you stay open to changing how you do things"
          : p.belief === "Limiting" ? "you often feel your habits are fixed and hard to shift" : "";
  const o = p.outlook === "Hopeful" ? "you keep believing things can get better"
          : p.outlook === "GiveUp" ? "you can lose faith that change will stick" : "";
  const change = [b, o].filter(Boolean).join(", and ");
  if (change) sentences.push(`When it comes to change, ${change}.`);

  // 4 — social style
  if (p.dominant_trait) {
    sentences.push(
      p.dominant_trait === "Inclusive"
        ? "Socially, you like bringing others into your daily life and happily share your time and plans."
        : "Socially, you value your own space and prefer to keep parts of your routine for yourself."
    );
  }

  // 5 — synthesis
  const base: Record<string, string> = {
    Structure:      "You feel most at ease when your day has shape and direction",
    Freedom:        "You feel most yourself when your day stays open and unforced",
    Rest:           "You feel most balanced when there's real room to slow down",
    Predictability: "You feel most secure when your days follow a dependable pattern",
  };
  const positive = p.mindset === "Optimistic" || p.outlook === "Hopeful";
  sentences.push(
    `${base[need] ?? "You have a routine style that's distinctly your own"}, ${
      positive
        ? "and you carry a positive, forward-looking energy into building it."
        : "and simply naming this is the first step to shaping a routine that supports you."
    }`
  );

  return sentences.join(" ");
}

function Chip({ label, colorClass }: { label: string; colorClass: string }) {
  return (
    <span className={`px-3 py-1 rounded-full text-sm font-medium border border-transparent ${colorClass}`}>
      {label}
    </span>
  );
}

function Section({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <div className="card">
      <h3 className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">{title}</h3>
      {children}
    </div>
  );
}

// ─── Multi-aspect results (new assessment) ──────────────────────────────────────

interface AspectResult {
  key: string;
  name: string;
  parameters: Record<string, string>;
  summary: string;
}

const PARAM_TITLE: Record<string, string> = {
  needs: "What you need", mindset: "Mindset", belief: "Belief",
  traits: "How you show up", outlook: "Outlook",
};
const PARAM_CHIP: Record<string, string> = {
  needs: "bg-emerald-100 text-emerald-700", mindset: "bg-indigo-100 text-indigo-700",
  belief: "bg-sky-100 text-sky-700", traits: "bg-purple-100 text-purple-700",
  outlook: "bg-amber-100 text-amber-700",
};
const ASPECT_ICONS: Record<string, string> = {
  daily_routine: "🌅", health_wellness: "🌱", food: "🍽️",
  work_life_balance: "⚖️", career: "💼", finance: "💰",
  luxuries: "✨", lifestyle: "🏡", social: "🫂",
  entertainment: "🌴", conflict: "🕊️", children: "🧒",
  parents: "👵", traditions: "🎎", spiritual: "🙏",
  intimacy: "💞", intellectual: "💭",
};

function MultiAspectResults({ aspects, userId }: { aspects: AspectResult[]; userId: string }) {
  const navigate = useNavigate();
  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-purple-50">
      <header className="px-4 py-5 flex items-center justify-between max-w-2xl mx-auto">
        <h1 className="text-lg font-bold text-gray-900">Your Life Profile</h1>
        <div className="flex gap-2">
          <button onClick={() => navigate("/dashboard")} className="btn-secondary text-sm">Dashboard</button>
          <button onClick={() => navigate("/history")}   className="btn-secondary text-sm">History</button>
          <button onClick={() => navigate("/assessment")} className="btn-primary text-sm">Retake</button>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 pb-12 space-y-4">
        <div className="card bg-white/70">
          <p className="text-sm text-gray-600 leading-relaxed">
            Here's a gentle reflection of what came through across different areas of your life.
            There are no right or wrong answers — just a mirror of what matters to you.
          </p>
        </div>

        {aspects.map((a) => (
          <div key={a.key} className="card">
            <div className="flex items-center gap-2 mb-3">
              <span className="text-xl">{ASPECT_ICONS[a.key] ?? "✨"}</span>
              <h2 className="text-base font-bold text-gray-900">{a.name}</h2>
            </div>
            <div className="flex flex-wrap gap-2 mb-3">
              {Object.entries(a.parameters).map(([param, value]) => (
                <span key={param} className="inline-flex items-center gap-1.5 text-xs">
                  <span className="text-gray-400">{PARAM_TITLE[param] ?? param}:</span>
                  <span className={`px-2.5 py-0.5 rounded-full font-medium ${PARAM_CHIP[param] ?? "bg-gray-100 text-gray-600"}`}>
                    {value}
                  </span>
                </span>
              ))}
            </div>
            <p className="text-sm text-gray-700 italic leading-relaxed">{a.summary}</p>
          </div>
        ))}

        <div className="card text-center">
          <p className="font-semibold text-gray-800 mb-1">Compare with your partner</p>
          <p className="text-sm text-gray-500 mb-4">
            Share your unique ID with your partner to see how you fit together.
          </p>
          <button onClick={() => navigator.clipboard.writeText(userId ?? "")} className="btn-primary">
            Copy My User ID
          </button>
        </div>
      </main>
    </div>
  );
}

export default function ResultsPage() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();

  const { data: session, isLoading, error } = useQuery({
    queryKey: ["session", sessionId],
    queryFn: () => assessmentsApi.getSession(sessionId!).then((r) => r.data),
    enabled: !!sessionId,
  });

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  if (error || !session) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="card text-center max-w-sm">
          <p className="text-red-500 mb-4">Could not load results</p>
          <button onClick={() => navigate("/history")} className="btn-secondary">View History</button>
        </div>
      </div>
    );
  }

  if (session.status !== "completed" || !session.parameter_profile) {
    return (
      <div className="min-h-screen flex items-center justify-center px-4">
        <div className="card text-center max-w-sm">
          <p className="text-gray-500 mb-4">Assessment not yet complete</p>
          <button onClick={() => navigate("/assessment")} className="btn-primary">Continue</button>
        </div>
      </div>
    );
  }

  // New multi-aspect assessment → per-aspect view.
  const rawProfile = session.parameter_profile as unknown as { aspects?: AspectResult[] };
  if (Array.isArray(rawProfile?.aspects)) {
    return <MultiAspectResults aspects={rawProfile.aspects} userId={session.user_id ?? ""} />;
  }

  const profile = session.parameter_profile as unknown as RoutineProfile;
  const need    = profile.dominant_need || "Predictability";
  const style   = NEED_STYLES[need] || NEED_STYLES.Predictability;
  const icon    = NEED_ICONS[need] || "🔁";
  const summary = profile.routine_summary || "";
  const narrative =
    (profile as unknown as { narrative_summary?: string }).narrative_summary ||
    buildNarrative(profile);

  // Sort breakdown descending
  const breakdown = profile.need_breakdown || {};
  const sortedBreakdown = Object.entries(breakdown).sort((a, b) => b[1] - a[1]);
  const maxScore = Math.max(...Object.values(breakdown), 1);

  const secondaryParams = [
    { key: "mindset",       value: profile.mindset },
    { key: "belief",        value: profile.belief },
    { key: "dominant_trait",value: profile.dominant_trait },
    { key: "outlook",       value: profile.outlook },
  ].filter(p => p.value);

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-purple-50">
      <header className="px-4 py-5 flex items-center justify-between max-w-2xl mx-auto">
        <h1 className="text-lg font-bold text-gray-900">Your Routine Profile</h1>
        <div className="flex gap-2">
          <button onClick={() => navigate("/dashboard")} className="btn-secondary text-sm">Dashboard</button>
          <button onClick={() => navigate("/history")}   className="btn-secondary text-sm">History</button>
          <button onClick={() => navigate("/assessment")} className="btn-primary text-sm">Retake</button>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 pb-12 space-y-4">

        {/* Hero */}
        <div className={`card border ${style.border} ${style.bg}`}>
          <div className="flex items-start gap-4">
            <span className="text-4xl">{icon}</span>
            <div>
              <p className={`text-xs font-semibold uppercase tracking-wider mb-1 ${style.text} opacity-70`}>
                Your dominant routine style
              </p>
              <h2 className={`text-3xl font-bold ${style.text}`}>{need}</h2>
              <p className={`text-sm ${style.text} opacity-80 mt-2 leading-relaxed`}>{summary}</p>
            </div>
          </div>
        </div>

        {/* Narrative summary */}
        {narrative && (
          <Section title="In Summary">
            <p className="text-sm text-gray-700 leading-relaxed">{narrative}</p>
          </Section>
        )}

        {/* Breakdown bar chart */}
        {sortedBreakdown.length > 0 && (
          <Section title="Your Routine Mix">
            <div className="space-y-3">
              {sortedBreakdown.map(([n, score]) => {
                const s = NEED_STYLES[n];
                const pct = Math.round((score / (maxScore * 1.15)) * 100);
                return (
                  <div key={n}>
                    <div className="flex items-center justify-between mb-1">
                      <span className={`text-sm font-medium flex items-center gap-1.5 ${s?.text ?? "text-gray-700"}`}>
                        {NEED_ICONS[n]} {n}
                      </span>
                      <span className="text-xs text-gray-400">{score} answer{score !== 1 ? "s" : ""}</span>
                    </div>
                    <div className="h-2.5 bg-gray-100 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all duration-500 ${s?.bar ?? "bg-gray-300"}`}
                        style={{ width: `${Math.min(pct, 100)}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </div>
          </Section>
        )}

        {/* Secondary parameters */}
        {secondaryParams.length > 0 && (
          <Section title="Your Personality Traits">
            <div className="grid grid-cols-2 gap-3">
              {secondaryParams.map(({ key, value }) => {
                if (!value) return null;
                const label = PARAM_LABELS[key]?.[value] ?? value;
                const colorClass = PARAM_COLORS[key]?.[value] ?? "bg-gray-100 text-gray-600";
                const keyLabel = key === "dominant_trait" ? "Social Style" :
                                 key === "mindset" ? "Mindset" :
                                 key === "belief"  ? "Belief" : "Outlook";
                return (
                  <div key={key} className="text-center p-3 rounded-xl bg-gray-50">
                    <p className="text-xs text-gray-400 mb-1.5">{keyLabel}</p>
                    <Chip label={label} colorClass={colorClass} />
                  </div>
                );
              })}
            </div>
          </Section>
        )}

        {/* Areas assessed */}
        {profile.aspect_coverage && profile.aspect_coverage.length > 0 && (
          <Section title="Topics Covered">
            <div className="flex flex-wrap gap-2">
              {profile.aspect_coverage.map((a) => (
                <span key={a} className="px-3 py-1 rounded-full text-sm font-medium bg-gray-100 text-gray-600 border border-gray-200">
                  {a}
                </span>
              ))}
            </div>
          </Section>
        )}

        {/* CTA */}
        <div className="card text-center">
          <p className="font-semibold text-gray-800 mb-1">Compare with your partner</p>
          <p className="text-sm text-gray-500 mb-4">
            Share your unique ID with your partner to see your compatibility score.
          </p>
          <button
            onClick={() => navigator.clipboard.writeText(session.user_id ?? "")}
            className="btn-primary"
          >
            Copy My User ID
          </button>
        </div>
      </main>
    </div>
  );
}
