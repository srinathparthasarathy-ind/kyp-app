import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useAuthStore } from "@/hooks/useAuth";
import { usersApi, assessmentsApi } from "@/services/api";
import {
  Search, LogOut, Settings, User, ChevronRight, RefreshCw,
  Users, GitCompare, CheckCircle2, Circle, ChevronDown, ChevronUp,
  Filter, Heart,
} from "lucide-react";

// ─── Types ────────────────────────────────────────────────────────────────────

interface SearchParams { name?: string; uid?: string; gender?: string; age_min?: string; age_max?: string; city?: string; country?: string; }
interface UserResult { user_id: string; full_name: string; age: number; gender: string; city: string; country: string; photo_url: string; created_at: string; }
interface SessionSummary { id: string; status: string; started_at: string; completed_at: string | null; parameter_profile: Record<string, unknown> | null; question_count: number; }
interface QAItem { question_id: string; aspect: string; question_text: string; options: string[]; chosen_index: number | null; chosen_text: string | null; }
interface CompatResult {
  overall_score: number;
  match_label: string;
  label: string;
  summary: string;
  findings: string[];
  inference: string;
  profile_a: { user_id: string; parameter_profile: Record<string, unknown>; qa: QAItem[]; };
  profile_b: { user_id: string; parameter_profile: Record<string, unknown>; qa: QAItem[]; };
}
interface MatchUser { user_id: string; session_id: string; name: string; age: number | null; gender: string | null; city: string | null; country: string | null; }
interface MatchPair { rank: number; score: number; label: string; user_a: MatchUser; user_b: MatchUser; }
interface MatchesResponse {
  total: number; returned: number; offset: number; limit: number; sort: "asc" | "desc";
  assessed_users: number; pool_size: number; capped: boolean; max_pair_users: number;
  filter_options: { cities: string[]; genders: string[]; age_buckets: string[] };
  matches: MatchPair[];
}

// ─── Shared UI atoms ──────────────────────────────────────────────────────────

const BADGE_COLORS: Record<string, string> = {
  blue: "bg-blue-100 text-blue-700", green: "bg-green-100 text-green-700",
  purple: "bg-purple-100 text-purple-700", orange: "bg-orange-100 text-orange-700",
  rose: "bg-rose-100 text-rose-700", gray: "bg-gray-100 text-gray-600",
};

function Badge({ value, color = "blue" }: { value: string; color?: string }) {
  return (
    <span className={`inline-flex items-center px-2 py-0.5 rounded-full text-xs font-medium ${BADGE_COLORS[color] ?? BADGE_COLORS.blue}`}>
      {value}
    </span>
  );
}

function ScoreBar({ score, color }: { score: number; color: string }) {
  const colors: Record<string, string> = {
    green: "bg-green-500", blue: "bg-blue-500", yellow: "bg-yellow-500",
    orange: "bg-orange-400", red: "bg-red-400",
  };
  return (
    <div className="w-full bg-gray-100 rounded-full h-2">
      <div className={`${colors[color] ?? colors.blue} h-2 rounded-full transition-all duration-500`} style={{ width: `${score}%` }} />
    </div>
  );
}

function scoreColor(s: number) {
  if (s >= 85) return "green"; if (s >= 70) return "blue";
  if (s >= 55) return "yellow"; if (s >= 40) return "orange"; return "red";
}

// ─── ProfileSummary (shared between detail panel and compat view) ─────────────

const NEED_COLORS: Record<string, string> = {
  Structure: "blue", Freedom: "green", Rest: "purple", Predictability: "orange",
};
const NEED_ICONS: Record<string, string> = {
  Structure: "📋", Freedom: "🌿", Rest: "🌙", Predictability: "🔁",
};

function ProfileSummary({ profile }: { profile: Record<string, unknown> }) {
  const need     = (profile.dominant_need || profile.dominant_tendency || profile.dominant_mindset) as string | undefined;
  const breakdown = (profile.need_breakdown || profile.tendency_breakdown) as Record<string, number> | undefined;
  const summary  = (profile.routine_summary || profile.finance_summary) as string | undefined;
  const mindset  = profile.mindset as string | undefined;
  const belief   = profile.belief as string | undefined;
  const trait    = profile.dominant_trait as string | undefined;
  const outlook  = profile.outlook as string | undefined;
  return (
    <div className="space-y-2">
      {need && (
        <div className="flex flex-wrap items-center gap-1">
          <span className="text-xs text-gray-400 w-20 flex-shrink-0">Style</span>
          <Badge value={`${NEED_ICONS[need] ?? ""} ${need}`} color={NEED_COLORS[need] ?? "blue"} />
        </div>
      )}
      {breakdown && Object.keys(breakdown).length > 0 && (
        <div className="flex flex-wrap items-start gap-1">
          <span className="text-xs text-gray-400 w-20 pt-0.5 flex-shrink-0">Mix</span>
          <div className="flex flex-wrap gap-1">
            {Object.entries(breakdown).sort((a, b) => b[1] - a[1]).map(([t, count]) => (
              <Badge key={t} value={`${NEED_ICONS[t] ?? ""}${t} ×${count}`} color={NEED_COLORS[t] ?? "gray"} />
            ))}
          </div>
        </div>
      )}
      {(mindset || belief || trait || outlook) && (
        <div className="flex flex-wrap gap-1 mt-1">
          {mindset && <Badge value={mindset} color={mindset === "Optimistic" ? "green" : "rose"} />}
          {belief  && <Badge value={belief}  color={belief  === "Open"       ? "blue"  : "gray"} />}
          {trait   && <Badge value={trait}   color={trait   === "Inclusive"  ? "purple": "orange"} />}
          {outlook && <Badge value={outlook} color={outlook === "Hopeful"    ? "green" : "orange"} />}
        </div>
      )}
      {summary && (
        <p className="text-xs text-gray-500 italic mt-1 leading-relaxed">{summary}</p>
      )}
    </div>
  );
}

// ─── Q&A View ─────────────────────────────────────────────────────────────────

function QAView({ sessionId }: { sessionId: string }) {
  const { data, isLoading } = useQuery({
    queryKey: ["session-qa", sessionId],
    queryFn: () => assessmentsApi.getSessionQA(sessionId).then(r => r.data),
  });

  if (isLoading) return <p className="text-xs text-gray-400 py-2">Loading Q&A…</p>;
  if (!data?.qa?.length) return <p className="text-xs text-gray-400 italic">No questions recorded.</p>;

  // Group by aspect
  const byAspect: Record<string, QAItem[]> = {};
  for (const item of data.qa as QAItem[]) {
    (byAspect[item.aspect] ??= []).push(item);
  }

  return (
    <div className="space-y-4 mt-2">
      {Object.entries(byAspect).map(([aspect, items]) => (
        <div key={aspect}>
          <p className="text-xs font-semibold text-indigo-600 uppercase tracking-wider mb-2">{aspect}</p>
          {items.map((item, i) => (
            <div key={item.question_id} className={`mb-3 ${i > 0 ? "border-t border-gray-50 pt-3" : ""}`}>
              <p className="text-sm text-gray-700 font-medium mb-2">{item.question_text}</p>
              <div className="space-y-1">
                {item.options.map((opt, idx) => {
                  const chosen = idx === item.chosen_index;
                  return (
                    <div key={idx} className={`flex items-start gap-2 text-xs rounded-lg px-3 py-2 ${chosen ? "bg-indigo-50 border border-indigo-200" : "bg-gray-50"}`}>
                      {chosen
                        ? <CheckCircle2 size={14} className="text-indigo-500 flex-shrink-0 mt-0.5" />
                        : <Circle size={14} className="text-gray-300 flex-shrink-0 mt-0.5" />
                      }
                      <span className={chosen ? "text-indigo-700 font-medium" : "text-gray-500"}>{opt}</span>
                    </div>
                  );
                })}
              </div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}

// ─── User Detail Panel ────────────────────────────────────────────────────────

function UserDetailPanel({ user }: { user: UserResult }) {
  const [qaSessionId, setQaSessionId] = useState<string | null>(null);

  const { data } = useQuery({
    queryKey: ["user-sessions", user.user_id],
    queryFn: () => assessmentsApi.getUserSessions(user.user_id).then(r => r.data),
  });
  const sessions: SessionSummary[] = data ?? [];
  const completed = sessions.filter(s => s.status === "completed");
  const latest = completed[0];
  const profile = latest?.parameter_profile as Record<string, unknown> | null;

  return (
    <div className="border-t border-gray-100 pt-4 mt-4 space-y-4">
      {/* Stats row */}
      <div className="grid grid-cols-2 gap-3 text-sm">
        <div><span className="text-gray-400 text-xs">Assessments taken</span><p className="font-semibold">{sessions.length}</p></div>
        <div><span className="text-gray-400 text-xs">Completed</span><p className="font-semibold">{completed.length}</p></div>
      </div>

      {/* Latest profile */}
      {profile && (
        <div className="space-y-2">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Latest Profile</p>
          <ProfileSummary profile={profile} />
        </div>
      )}
      {!profile && sessions.length > 0 && <p className="text-sm text-gray-400 italic">Assessment in progress</p>}
      {sessions.length === 0 && <p className="text-sm text-gray-400 italic">No assessments yet</p>}

      {/* Q&A per session */}
      {completed.length > 0 && (
        <div className="space-y-2">
          <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Assessment Q&A</p>
          {completed.map(s => (
            <div key={s.id} className="border border-gray-100 rounded-lg overflow-hidden">
              <button
                onClick={() => setQaSessionId(qaSessionId === s.id ? null : s.id)}
                className="w-full flex items-center justify-between px-3 py-2 bg-gray-50 hover:bg-gray-100 transition-colors text-left"
              >
                <div className="flex items-center gap-2">
                  <span className="text-xs text-gray-600 font-medium">
                    {new Date(s.started_at).toLocaleDateString()} — {s.question_count} questions
                  </span>
                  <Badge value="completed" color="green" />
                </div>
                {qaSessionId === s.id ? <ChevronUp size={14} className="text-gray-400" /> : <ChevronDown size={14} className="text-gray-400" />}
              </button>
              {qaSessionId === s.id && (
                <div className="px-3 pb-3 pt-2">
                  <QAView sessionId={s.id} />
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

// ─── Users Tab ────────────────────────────────────────────────────────────────

function UsersTab() {
  const [params, setParams] = useState<SearchParams>({});
  const [draft, setDraft] = useState<SearchParams>({});
  const [expanded, setExpanded] = useState<string | null>(null);
  const [questionCount, setQuestionCount] = useState<number | null>(null);
  const [savingCount, setSavingCount] = useState(false);

  const { data: qcData, refetch: refetchQC } = useQuery({
    queryKey: ["question-count"],
    queryFn: () => assessmentsApi.getQuestionCount().then(r => r.data),
  });
  const { data, isFetching, refetch } = useQuery({
    queryKey: ["admin-users", params],
    queryFn: () => usersApi.searchUsers(params).then(r => r.data),
  });
  const users: UserResult[] = data ?? [];

  const handleSaveCount = async () => {
    if (!questionCount) return;
    setSavingCount(true);
    try { await assessmentsApi.setQuestionCount(questionCount); refetchQC(); }
    finally { setSavingCount(false); }
  };

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
      {/* Sidebar */}
      <aside className="space-y-4">
        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Settings size={16} className="text-gray-400" />
            <p className="font-semibold text-sm text-gray-700">Settings</p>
          </div>
          <label className="text-xs text-gray-500 block mb-1">
            Questions per assessment
            {qcData && <span className="ml-1 text-gray-400">(current: {qcData.question_count})</span>}
          </label>
          <div className="flex gap-2">
            <input type="number" min={1} max={38} placeholder={String(qcData?.question_count ?? 10)}
              className="input-field text-sm flex-1"
              onChange={e => setQuestionCount(Number(e.target.value))} />
            <button onClick={handleSaveCount} disabled={savingCount || !questionCount} className="btn-primary text-xs px-3">
              {savingCount ? "…" : "Save"}
            </button>
          </div>
        </div>

        <div className="card">
          <div className="flex items-center gap-2 mb-4">
            <Search size={16} className="text-gray-400" />
            <p className="font-semibold text-sm text-gray-700">Search Users</p>
          </div>
          <div className="space-y-3">
            {[
              { key: "name", label: "Name", placeholder: "John Doe" },
              { key: "uid",  label: "User ID", placeholder: "uuid…" },
              { key: "city", label: "City", placeholder: "Mumbai" },
              { key: "country", label: "Country", placeholder: "India" },
            ].map(({ key, label, placeholder }) => (
              <div key={key}>
                <label className="text-xs text-gray-500 block mb-1">{label}</label>
                <input className="input-field text-sm" placeholder={placeholder}
                  value={(draft as Record<string, string>)[key] ?? ""}
                  onChange={e => setDraft(d => ({ ...d, [key]: e.target.value || undefined }))} />
              </div>
            ))}
            <div>
              <label className="text-xs text-gray-500 block mb-1">Gender</label>
              <select className="input-field text-sm" value={draft.gender ?? ""}
                onChange={e => setDraft(d => ({ ...d, gender: e.target.value || undefined }))}>
                <option value="">Any</option>
                {["Male", "Female", "Non-binary", "Other"].map(g => <option key={g}>{g}</option>)}
              </select>
            </div>
            <div className="grid grid-cols-2 gap-2">
              <div>
                <label className="text-xs text-gray-500 block mb-1">Age min</label>
                <input type="number" className="input-field text-sm" placeholder="18"
                  value={draft.age_min ?? ""}
                  onChange={e => setDraft(d => ({ ...d, age_min: e.target.value || undefined }))} />
              </div>
              <div>
                <label className="text-xs text-gray-500 block mb-1">Age max</label>
                <input type="number" className="input-field text-sm" placeholder="99"
                  value={draft.age_max ?? ""}
                  onChange={e => setDraft(d => ({ ...d, age_max: e.target.value || undefined }))} />
              </div>
            </div>
            <button onClick={() => { setParams({ ...draft }); refetch(); }}
              className="btn-primary w-full text-sm flex items-center justify-center gap-2">
              <Search size={14} />Search
            </button>
            <button onClick={() => { setDraft({}); setParams({}); }} className="btn-secondary w-full text-sm">Clear</button>
          </div>
        </div>
      </aside>

      {/* Results */}
      <main className="lg:col-span-3">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-gray-800">
            Users {users.length > 0 && <span className="text-gray-400 font-normal">({users.length} found)</span>}
          </h2>
          <button onClick={() => refetch()} className="text-xs text-gray-400 flex items-center gap-1 hover:text-gray-600">
            <RefreshCw size={12} className={isFetching ? "animate-spin" : ""} />Refresh
          </button>
        </div>

        {isFetching && (
          <div className="card flex items-center justify-center py-12 text-gray-400 text-sm">Loading…</div>
        )}
        {!isFetching && users.length === 0 && (
          <div className="card flex flex-col items-center justify-center py-16 text-center">
            <User size={40} className="text-gray-300 mb-3" />
            <p className="text-gray-500 font-medium">No users found</p>
            <p className="text-sm text-gray-400 mt-1">Try adjusting your search filters</p>
          </div>
        )}

        <div className="space-y-3">
          {users.map(user => (
            <div key={user.user_id} className="card">
              <div className="flex items-center gap-4 cursor-pointer"
                onClick={() => setExpanded(expanded === user.user_id ? null : user.user_id)}>
                {user.photo_url
                  ? <img src={user.photo_url} alt={user.full_name} className="w-12 h-12 rounded-full object-cover border border-gray-200" />
                  : <div className="w-12 h-12 rounded-full bg-primary-100 flex items-center justify-center">
                      <span className="text-primary-600 font-semibold text-lg">{user.full_name?.[0] ?? "?"}</span>
                    </div>
                }
                <div className="flex-1 min-w-0">
                  <p className="font-semibold text-gray-800 truncate">{user.full_name ?? "—"}</p>
                  <p className="text-xs text-gray-400 truncate">
                    {[user.age && `${user.age}y`, user.gender, user.city, user.country].filter(Boolean).join(" · ")}
                  </p>
                  <p className="text-xs text-gray-300 font-mono truncate mt-0.5">{user.user_id}</p>
                </div>
                <ChevronRight size={16}
                  className={`text-gray-400 flex-shrink-0 transition-transform ${expanded === user.user_id ? "rotate-90" : ""}`} />
              </div>
              {expanded === user.user_id && <UserDetailPanel user={user} />}
            </div>
          ))}
        </div>
      </main>
    </div>
  );
}

// ─── Inline profile search slot ──────────────────────────────────────────────

function ProfileSearchSlot({
  side,
  selected,
  onSelect,
  onClear,
}: {
  side: "a" | "b";
  selected: UserResult | null;
  onSelect: (user: UserResult) => void;
  onClear: () => void;
}) {
  const [query, setQuery] = useState("");
  const [open, setOpen] = useState(false);

  const { data, isFetching } = useQuery({
    queryKey: ["compat-search", side, query],
    queryFn: () =>
      query.trim().length >= 2
        ? usersApi.searchUsers({ name: query, limit: 6 }).then(r => r.data as UserResult[])
        : Promise.resolve([] as UserResult[]),
    enabled: query.trim().length >= 2,
  });

  const accent = side === "a" ? "indigo" : "rose";
  const borderClass = selected
    ? side === "a" ? "border-indigo-300" : "border-rose-300"
    : "border-dashed border-gray-200";

  if (selected) {
    return (
      <div className={`card border-2 ${borderClass}`}>
        <p className={`text-xs font-semibold uppercase tracking-wider mb-3 text-${accent}-600`}>
          Profile {side.toUpperCase()}
        </p>
        <div className="flex items-center gap-3">
          {selected.photo_url
            ? <img src={selected.photo_url} alt={selected.full_name} className="w-11 h-11 rounded-full object-cover border border-gray-200 flex-shrink-0" />
            : <div className="w-11 h-11 rounded-full bg-gray-100 flex items-center justify-center flex-shrink-0">
                <span className="text-gray-500 font-semibold text-lg">{selected.full_name?.[0] ?? "?"}</span>
              </div>
          }
          <div className="min-w-0 flex-1">
            <p className="font-semibold text-gray-800 truncate text-sm">{selected.full_name}</p>
            <p className="text-xs text-gray-400">
              {[selected.age && `${selected.age}y`, selected.gender, selected.city].filter(Boolean).join(" · ")}
            </p>
          </div>
          <button
            onClick={onClear}
            className="flex-shrink-0 w-7 h-7 rounded-full bg-gray-100 hover:bg-gray-200 flex items-center justify-center text-gray-400 hover:text-gray-600 transition-colors"
          >✕</button>
        </div>
      </div>
    );
  }

  return (
    <div className={`card border-2 ${borderClass}`}>
      <p className={`text-xs font-semibold uppercase tracking-wider mb-3 text-${accent}-600`}>
        Profile {side.toUpperCase()}
      </p>
      <div className="relative">
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input
            className="input-field pl-8 text-sm"
            placeholder="Type a name to search…"
            value={query}
            onChange={e => { setQuery(e.target.value); setOpen(true); }}
            onFocus={() => setOpen(true)}
            onBlur={() => setTimeout(() => setOpen(false), 150)}
          />
        </div>
        {open && query.trim().length >= 2 && (
          <div className="absolute z-20 left-0 right-0 mt-1 bg-white rounded-xl border border-gray-200 shadow-lg overflow-hidden">
            {isFetching && (
              <div className="px-4 py-3 text-sm text-gray-400">Searching…</div>
            )}
            {!isFetching && (!data || data.length === 0) && (
              <div className="px-4 py-3 text-sm text-gray-400">No users found</div>
            )}
            {!isFetching && data && data.length > 0 && data.map((u: UserResult) => (
              <button
                key={u.user_id}
                className="w-full flex items-center gap-3 px-4 py-2.5 hover:bg-gray-50 text-left transition-colors"
                onMouseDown={() => { onSelect(u); setQuery(""); setOpen(false); }}
              >
                {u.photo_url
                  ? <img src={u.photo_url} alt={u.full_name} className="w-8 h-8 rounded-full object-cover flex-shrink-0" />
                  : <div className="w-8 h-8 rounded-full bg-gray-100 flex items-center justify-center flex-shrink-0">
                      <span className="text-xs font-semibold text-gray-500">{u.full_name?.[0] ?? "?"}</span>
                    </div>
                }
                <div className="min-w-0">
                  <p className="text-sm font-medium text-gray-800 truncate">{u.full_name}</p>
                  <p className="text-xs text-gray-400">
                    {[u.age && `${u.age}y`, u.gender, u.city].filter(Boolean).join(" · ")}
                  </p>
                </div>
              </button>
            ))}
          </div>
        )}
      </div>
      {query.trim().length < 2 && (
        <p className="text-xs text-gray-400 mt-2 text-center">Type at least 2 characters</p>
      )}
    </div>
  );
}

// ─── Compatibility result view (shared by Compatibility + Matches tabs) ───────

function CompatResultView({
  result, nameA, nameB, genderA, genderB,
}: {
  result: CompatResult;
  nameA?: string; nameB?: string;
  genderA?: string; genderB?: string;
}) {
  const sameGender = !!genderA && genderA === genderB;
  return (
    <div className="space-y-5">
      {/* Overall score + summary */}
      <div className="card">
        <div className="flex items-center gap-6">
          <div className="text-center flex-shrink-0">
            <div className={`text-6xl font-bold leading-none ${
              result.overall_score >= 70 ? "text-green-600" :
              result.overall_score >= 50 ? "text-yellow-600" : "text-red-500"
            }`}>{result.overall_score}%</div>
            <p className="text-sm font-semibold text-gray-600 mt-1">{result.match_label || result.label}</p>
            <div className="mt-2 w-24 mx-auto">
              <ScoreBar score={result.overall_score} color={scoreColor(result.overall_score)} />
            </div>
            {sameGender && (
              <p className="text-xs text-amber-600 mt-2">Same-gender ({genderA})</p>
            )}
          </div>
          <div className="flex-1">
            <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-2">Compatibility Summary</p>
            <p className="text-sm text-gray-700 leading-relaxed">{result.summary}</p>
          </div>
        </div>
      </div>

      {/* Routine style per person */}
      <div className="grid grid-cols-2 gap-4">
        {(["profile_a", "profile_b"] as const).map((pKey, pi) => {
          const profile = result[pKey];
          const nm = pi === 0 ? nameA : nameB;
          const accent = pi === 0 ? "indigo" : "rose";
          const need     = (profile.parameter_profile.dominant_need || profile.parameter_profile.dominant_tendency || profile.parameter_profile.dominant_mindset) as string;
          const breakdown = (profile.parameter_profile.need_breakdown || profile.parameter_profile.tendency_breakdown) as Record<string, number> | undefined;
          const mindset  = profile.parameter_profile.mindset as string | undefined;
          const belief   = profile.parameter_profile.belief as string | undefined;
          const trait    = profile.parameter_profile.dominant_trait as string | undefined;
          const outlook  = profile.parameter_profile.outlook as string | undefined;
          return (
            <div key={pKey} className={`card border-l-4 ${pi === 0 ? "border-l-indigo-400" : "border-l-rose-400"}`}>
              <p className={`text-xs font-semibold text-${accent}-600 uppercase tracking-wider mb-2`}>{nm}</p>
              {need && (
                <div className="mb-2">
                  <span className="text-xs text-gray-400">Routine style: </span>
                  <Badge value={`${NEED_ICONS[need] ?? ""} ${need}`} color={NEED_COLORS[need] ?? "blue"} />
                </div>
              )}
              {breakdown && (
                <div className="flex flex-wrap gap-1 mb-2">
                  {Object.entries(breakdown).sort((a,b)=>b[1]-a[1]).map(([t, c]) => (
                    <Badge key={t} value={`${NEED_ICONS[t] ?? ""}${t} ×${c}`} color={NEED_COLORS[t] ?? "gray"} />
                  ))}
                </div>
              )}
              <div className="flex flex-wrap gap-1">
                {mindset && <Badge value={mindset} color={mindset === "Optimistic" ? "green" : "rose"} />}
                {belief  && <Badge value={belief}  color={belief  === "Open"       ? "blue"  : "gray"} />}
                {trait   && <Badge value={trait}   color="purple" />}
                {outlook && <Badge value={outlook} color={outlook === "Hopeful" ? "green" : "orange"} />}
              </div>
            </div>
          );
        })}
      </div>

      {/* Findings */}
      <div className="card">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">Key Findings</p>
        <ul className="space-y-2.5">
          {result.findings.map((f, i) => (
            <li key={i} className="flex items-start gap-2.5 text-sm text-gray-700">
              <span className="text-indigo-400 font-bold mt-0.5 flex-shrink-0">•</span>
              <span>{f}</span>
            </li>
          ))}
        </ul>
      </div>

      {/* Inference */}
      {result.inference && (
        <div className="card bg-indigo-50 border border-indigo-100">
          <p className="text-xs font-semibold text-indigo-500 uppercase tracking-wider mb-2">Our Recommendation</p>
          <p className="text-sm text-indigo-800 leading-relaxed">{result.inference}</p>
        </div>
      )}

      {/* Side-by-side Q&A */}
      <div className="card">
        <p className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-4">Answers Compared</p>
        <div className="space-y-6">
          {result.profile_a.qa.map((itemA, qi) => {
            const itemB = result.profile_b.qa[qi];
            return (
              <div key={itemA.question_id} className="border border-gray-100 rounded-xl overflow-hidden">
                <div className="bg-gray-50 px-4 py-2.5">
                  <p className="text-xs font-semibold text-gray-400 uppercase tracking-wider mb-0.5">{itemA.aspect}</p>
                  <p className="text-sm text-gray-700 font-medium">{itemA.question_text}</p>
                </div>
                <div className="grid grid-cols-2 divide-x divide-gray-100">
                  {([
                    { item: itemA, nm: nameA, accent: "indigo" },
                    { item: itemB, nm: nameB, accent: "rose" },
                  ] as const).map(({ item, nm, accent }, pi) => item && (
                    <div key={pi} className="px-4 py-3 space-y-1.5">
                      <p className={`text-xs font-semibold text-${accent}-600 mb-2`}>{nm}</p>
                      {item.options.map((opt, idx) => {
                        const chosen = idx === item.chosen_index;
                        return (
                          <div key={idx} className={`flex items-start gap-1.5 text-xs rounded-lg px-2.5 py-2 ${
                            chosen
                              ? accent === "indigo" ? "bg-indigo-50 border border-indigo-200" : "bg-rose-50 border border-rose-200"
                              : "bg-gray-50"
                          }`}>
                            {chosen
                              ? <CheckCircle2 size={12} className={`${accent === "indigo" ? "text-indigo-500" : "text-rose-500"} flex-shrink-0 mt-0.5`} />
                              : <Circle size={12} className="text-gray-300 flex-shrink-0 mt-0.5" />
                            }
                            <span className={chosen
                              ? accent === "indigo" ? "text-indigo-700 font-medium" : "text-rose-700 font-medium"
                              : "text-gray-400"
                            }>{opt}</span>
                          </div>
                        );
                      })}
                    </div>
                  ))}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// ─── Compatibility Tab ────────────────────────────────────────────────────────

function CompatTab() {
  const [profileA, setProfileA] = useState<UserResult | null>(null);
  const [profileB, setProfileB] = useState<UserResult | null>(null);

  const mutation = useMutation({
    mutationFn: ({ a, b }: { a: string; b: string }) =>
      assessmentsApi.getCompatibility(a, b).then(r => r.data as CompatResult),
  });

  const result = mutation.data;
  const canCompare = !!profileA && !!profileB && profileA.user_id !== profileB.user_id;
  const sameGender = !!profileA && !!profileB && !!profileA.gender && profileA.gender === profileB.gender;

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h2 className="text-lg font-semibold text-gray-800 mb-1">Compatibility Analysis</h2>
        <p className="text-sm text-gray-400">Search for two people to compare their profiles.</p>
      </div>

      {/* Inline profile slots — search directly here */}
      <div className="grid grid-cols-2 gap-6">
        <ProfileSearchSlot side="a" selected={profileA} onSelect={setProfileA} onClear={() => { setProfileA(null); mutation.reset(); }} />
        <ProfileSearchSlot side="b" selected={profileB} onSelect={setProfileB} onClear={() => { setProfileB(null); mutation.reset(); }} />
      </div>

      {/* Same-gender soft note */}
      {sameGender && (
        <p className="text-xs text-amber-600 bg-amber-50 border border-amber-100 rounded-lg px-4 py-2">
          Both profiles are {profileA!.gender}. The analysis is valid — some compatibility dimensions may be interpreted differently for same-gender comparisons.
        </p>
      )}

      {/* Analyse button */}
      <div className="flex items-center gap-4">
        <button
          onClick={() => canCompare && mutation.mutate({ a: profileA!.user_id, b: profileB!.user_id })}
          disabled={!canCompare || mutation.isPending}
          className="btn-primary px-8 py-2.5 flex items-center gap-2 text-sm disabled:opacity-40 disabled:cursor-not-allowed"
        >
          <GitCompare size={15} />
          {mutation.isPending ? "Analysing…" : "Analyse Compatibility"}
        </button>
        {!canCompare && (
          <p className="text-sm text-gray-400">
            {!profileA && !profileB ? "Search for two people above" :
             !profileA ? "Search for Profile A" :
             !profileB ? "Search for Profile B" :
             "Select two different people"}
          </p>
        )}
      </div>

      {mutation.error && (
        <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-xl px-4 py-3">
          {(mutation.error as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? "Could not compute compatibility — ensure both users have completed an assessment."}
        </div>
      )}

      {/* Results */}
      {result && (
        <CompatResultView
          result={result}
          nameA={profileA?.full_name}
          nameB={profileB?.full_name}
          genderA={profileA?.gender}
          genderB={profileB?.gender}
        />
      )}
    </div>
  );
}

// ─── Matches Tab ──────────────────────────────────────────────────────────────

function ChipMulti({
  label, options, selected, onToggle,
}: {
  label: string; options: string[]; selected: Set<string>; onToggle: (v: string) => void;
}) {
  return (
    <div>
      <p className="text-xs font-semibold text-gray-500 mb-2">{label}</p>
      {options.length === 0 ? (
        <p className="text-xs text-gray-300 italic">none yet</p>
      ) : (
        <div className="flex flex-wrap gap-1.5">
          {options.map(o => {
            const on = selected.has(o);
            return (
              <button
                key={o}
                onClick={() => onToggle(o)}
                className={`px-2.5 py-1 rounded-full text-xs font-medium border transition-colors ${
                  on ? "bg-indigo-600 text-white border-indigo-600"
                     : "bg-white text-gray-600 border-gray-200 hover:border-indigo-300"
                }`}
              >{o}</button>
            );
          })}
        </div>
      )}
    </div>
  );
}

function MatchDetail({ pair, onBack }: { pair: MatchPair; onBack: () => void }) {
  const { data, isLoading, error } = useQuery({
    queryKey: ["match-detail", pair.user_a.user_id, pair.user_b.user_id],
    queryFn: () =>
      assessmentsApi.getCompatibility(pair.user_a.user_id, pair.user_b.user_id)
        .then(r => r.data as CompatResult),
  });
  return (
    <div className="space-y-5">
      <button onClick={onBack} className="text-sm text-gray-500 hover:text-gray-700 flex items-center gap-1">
        <ChevronRight size={14} className="rotate-180" />Back to matches
      </button>
      <div className="flex items-center gap-2 text-sm text-gray-600">
        <span className="font-semibold text-gray-800">{pair.user_a.name}</span>
        <Heart size={13} className="text-rose-300" />
        <span className="font-semibold text-gray-800">{pair.user_b.name}</span>
      </div>
      {isLoading && <div className="card py-12 text-center text-gray-400 text-sm">Loading analysis…</div>}
      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-xl px-4 py-3">
          Could not load compatibility — both users need a completed assessment.
        </div>
      )}
      {data && (
        <CompatResultView
          result={data}
          nameA={pair.user_a.name}
          nameB={pair.user_b.name}
          genderA={pair.user_a.gender ?? undefined}
          genderB={pair.user_b.gender ?? undefined}
        />
      )}
    </div>
  );
}

function MatchesTab() {
  const LIMIT = 25;
  const [cities, setCities] = useState<Set<string>>(new Set());
  const [genders, setGenders] = useState<Set<string>>(new Set());
  const [ages, setAges] = useState<Set<string>>(new Set());
  const [sort, setSort] = useState<"asc" | "desc">("desc");
  const [offset, setOffset] = useState(0);
  const [selected, setSelected] = useState<MatchPair | null>(null);

  const queryParams = {
    cities: [...cities], genders: [...genders], age_buckets: [...ages],
    sort, limit: LIMIT, offset,
  };
  const { data, isFetching } = useQuery({
    queryKey: ["matches", queryParams],
    queryFn: () => assessmentsApi.getMatches(queryParams).then(r => r.data as MatchesResponse),
  });

  const makeToggle = (set: Set<string>, setSet: (s: Set<string>) => void) => (v: string) => {
    const next = new Set(set);
    next.has(v) ? next.delete(v) : next.add(v);
    setSet(next);
    setOffset(0);
  };

  if (selected) {
    return (
      <div className="max-w-4xl mx-auto">
        <MatchDetail pair={selected} onBack={() => setSelected(null)} />
      </div>
    );
  }

  const opts = data?.filter_options ?? { cities: [], genders: [], age_buckets: [] };
  const total = data?.total ?? 0;
  const page = Math.floor(offset / LIMIT) + 1;
  const pages = Math.max(1, Math.ceil(total / LIMIT));
  const hasFilters = cities.size + genders.size + ages.size > 0;

  return (
    <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
      {/* Filters */}
      <aside className="space-y-4">
        <div className="card space-y-4">
          <div className="flex items-center gap-2">
            <Filter size={16} className="text-gray-400" />
            <p className="font-semibold text-sm text-gray-700">Filters</p>
          </div>
          <ChipMulti label="Place" options={opts.cities} selected={cities} onToggle={makeToggle(cities, setCities)} />
          <ChipMulti label="Gender" options={opts.genders} selected={genders} onToggle={makeToggle(genders, setGenders)} />
          <ChipMulti label="Age" options={opts.age_buckets} selected={ages} onToggle={makeToggle(ages, setAges)} />
          {hasFilters && (
            <button
              onClick={() => { setCities(new Set()); setGenders(new Set()); setAges(new Set()); setOffset(0); }}
              className="btn-secondary w-full text-sm"
            >Clear filters</button>
          )}
          <p className="text-xs text-gray-400 leading-relaxed">
            A pair is shown only when both people match the selected filters.
          </p>
        </div>
        <div className="card">
          <p className="text-xs font-semibold text-gray-500 mb-2">Sort by score</p>
          <div className="flex gap-2">
            {(["desc", "asc"] as const).map(s => (
              <button
                key={s}
                onClick={() => { setSort(s); setOffset(0); }}
                className={`flex-1 px-3 py-1.5 rounded-lg text-xs font-medium border transition-colors ${
                  sort === s ? "bg-indigo-600 text-white border-indigo-600"
                             : "bg-white text-gray-600 border-gray-200 hover:border-indigo-300"
                }`}
              >{s === "desc" ? "Highest %" : "Lowest %"}</button>
            ))}
          </div>
        </div>
      </aside>

      {/* List */}
      <main className="lg:col-span-3">
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-semibold text-gray-800">
            Matches {total > 0 && <span className="text-gray-400 font-normal">({total} pairs)</span>}
          </h2>
          <span className="text-xs text-gray-400">
            {data ? `${data.assessed_users} assessed · pool ${data.pool_size}` : ""}
          </span>
        </div>

        {data?.capped && (
          <p className="text-xs text-amber-600 bg-amber-50 border border-amber-100 rounded-lg px-3 py-2 mb-3">
            Large pool — ranking limited to the first {data.max_pair_users} users. Add filters to narrow it for full coverage.
          </p>
        )}

        {isFetching && !data && (
          <div className="card py-12 text-center text-gray-400 text-sm">Loading…</div>
        )}
        {data && data.matches.length === 0 && (
          <div className="card flex flex-col items-center justify-center py-16 text-center">
            <Heart size={40} className="text-gray-200 mb-3" />
            <p className="text-gray-500 font-medium">No matches</p>
            <p className="text-sm text-gray-400 mt-1">
              {hasFilters ? "Try relaxing the filters" : "Need at least two users with completed assessments"}
            </p>
          </div>
        )}

        <div className="space-y-2">
          {data?.matches.map(m => (
            <button
              key={`${m.user_a.user_id}-${m.user_b.user_id}`}
              onClick={() => setSelected(m)}
              className="card w-full text-left hover:border-indigo-200 hover:shadow-sm transition-all flex items-center gap-4"
            >
              <span className="text-xs font-mono text-gray-300 w-8 flex-shrink-0">#{m.rank}</span>
              <div className="flex-shrink-0 text-center w-16">
                <div className={`text-2xl font-bold leading-none ${
                  m.score >= 70 ? "text-green-600" : m.score >= 50 ? "text-yellow-600" : "text-red-500"
                }`}>{m.score}%</div>
                <div className="mt-1"><ScoreBar score={m.score} color={scoreColor(m.score)} /></div>
              </div>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2 text-sm font-medium text-gray-800">
                  <span className="truncate">{m.user_a.name}</span>
                  <Heart size={12} className="text-rose-300 flex-shrink-0" />
                  <span className="truncate">{m.user_b.name}</span>
                </div>
                <p className="text-xs text-gray-400 truncate mt-0.5">
                  {[m.user_a.city, m.user_a.gender, m.user_a.age && `${m.user_a.age}y`].filter(Boolean).join(" · ")}
                  {"   ↔   "}
                  {[m.user_b.city, m.user_b.gender, m.user_b.age && `${m.user_b.age}y`].filter(Boolean).join(" · ")}
                </p>
              </div>
              <Badge value={m.label} color={m.score >= 85 ? "green" : m.score >= 70 ? "blue" : m.score >= 55 ? "orange" : "rose"} />
              <ChevronRight size={16} className="text-gray-300 flex-shrink-0" />
            </button>
          ))}
        </div>

        {total > LIMIT && (
          <div className="flex items-center justify-between mt-4">
            <button disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - LIMIT))}
              className="btn-secondary text-sm disabled:opacity-40 disabled:cursor-not-allowed">Previous</button>
            <span className="text-xs text-gray-400">Page {page} of {pages}</span>
            <button disabled={offset + LIMIT >= total} onClick={() => setOffset(offset + LIMIT)}
              className="btn-secondary text-sm disabled:opacity-40 disabled:cursor-not-allowed">Next</button>
          </div>
        )}
      </main>
    </div>
  );
}

// ─── Main Admin Dashboard ─────────────────────────────────────────────────────

export default function AdminDashboard() {
  const navigate = useNavigate();
  const { logout } = useAuthStore();
  const [tab, setTab] = useState<"users" | "matches" | "compat">("users");

  const handleLogout = async () => { await logout(); navigate("/admin/login"); };

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-gray-900 text-white px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-indigo-600 rounded-lg flex items-center justify-center font-bold text-sm">K</div>
          <div>
            <p className="font-semibold text-sm">KYP Admin</p>
            <p className="text-xs text-gray-400">Dashboard</p>
          </div>
        </div>
        <button onClick={handleLogout} className="flex items-center gap-1 text-sm text-gray-400 hover:text-white transition-colors">
          <LogOut size={16} />Sign out
        </button>
      </header>

      {/* Tab bar */}
      <div className="bg-white border-b border-gray-200 px-6">
        <div className="max-w-6xl mx-auto flex gap-1">
          {([
            { key: "users",   label: "Users",         Icon: Users },
            { key: "matches", label: "Matches",       Icon: Heart },
            { key: "compat",  label: "Compatibility",  Icon: GitCompare },
          ] as const).map(({ key, label, Icon }) => (
            <button
              key={key}
              onClick={() => setTab(key)}
              className={`flex items-center gap-2 px-4 py-3 text-sm font-medium border-b-2 transition-colors ${
                tab === key
                  ? "border-indigo-600 text-indigo-600"
                  : "border-transparent text-gray-500 hover:text-gray-700"
              }`}
            >
              <Icon size={15} />{label}
            </button>
          ))}
        </div>
      </div>

      <div className="max-w-6xl mx-auto px-4 py-8">
        {tab === "users" && <UsersTab />}
        {tab === "matches" && <MatchesTab />}
        {tab === "compat" && <CompatTab />}
      </div>
    </div>
  );
}
