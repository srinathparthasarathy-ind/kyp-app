import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { usersApi, assessmentsApi } from "@/services/api";

interface Option {
  label: string;
}

interface Question {
  id: string;
  aspect: string;
  text: string;
  options: Option[];
  question_index: number;
  total_questions: number;
}

type Stage = "loading" | "question" | "generating" | "completing" | "error";

export default function AssessmentPage() {
  const navigate = useNavigate();

  const [stage, setStage] = useState<Stage>("loading");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [question, setQuestion] = useState<Question | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const { data: demo } = await usersApi.getMyDemographics();
        if (!demo.demographics_complete) {
          navigate("/demographics");
          return;
        }
        const { data } = await assessmentsApi.startSession({
          full_name: demo.full_name,
          age: demo.age,
          gender: demo.gender,
          city: demo.city,
          country: demo.country,
        });
        setSessionId(data.session_id);
        setQuestion(data.first_question);
        setStage("question");
      } catch {
        setErrorMsg("Something went wrong. Please make sure your profile is complete.");
        setStage("error");
      }
    })();
  }, [navigate]);

  const handleNext = async () => {
    if (selected === null || !sessionId || !question || submitting) return;
    setSubmitting(true);
    setStage("generating");

    try {
      const { data } = await assessmentsApi.submitAnswer(
        sessionId,
        question.id,
        selected
      );
      setSelected(null);
      if (data.done) {
        setStage("completing");
        setTimeout(() => navigate(`/results/${sessionId}`), 1800);
      } else {
        setQuestion(data.question);
        setStage("question");
      }
    } catch {
      setStage("question");
      setErrorMsg("Something went wrong. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  // Progress: number of questions answered so far
  const answeredCount = question ? question.question_index : 0;
  const totalCount = question ? question.total_questions : 10;
  const progressPct = Math.round((answeredCount / totalCount) * 100);

  if (stage === "loading") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-stone-50">
        <div className="text-center space-y-3">
          <div className="w-8 h-8 border-2 border-stone-300 border-t-stone-700 rounded-full animate-spin mx-auto" />
          <p className="text-stone-400 text-sm font-light tracking-wide">Getting things ready…</p>
        </div>
      </div>
    );
  }

  if (stage === "generating") {
    return (
      <div className="min-h-screen bg-stone-50 flex flex-col">
        {/* Same progress bar, frozen while AI generates */}
        <div className="fixed top-0 left-0 w-full z-10 bg-white shadow-sm">
          <div className="max-w-lg mx-auto px-5 py-3">
            <div className="flex items-center gap-1.5 mb-2">
              {Array.from({ length: totalCount }).map((_, i) => (
                <div key={i} className="flex-1">
                  <div className={`rounded-full h-3 transition-all duration-300 ${i < answeredCount ? "bg-indigo-500" : "bg-gray-200"}`} />
                </div>
              ))}
            </div>
            <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
              <div className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full" style={{ width: `${progressPct}%` }} />
            </div>
            <div className="flex justify-between items-center mt-1.5">
              <span className="text-xs text-gray-400">{answeredCount} answered</span>
              <span className="text-xs font-semibold text-indigo-600">{answeredCount + 1} / {totalCount}</span>
            </div>
          </div>
        </div>
        <div className="flex-1 flex items-center justify-center pt-24">
          <div className="flex items-center gap-2.5 text-stone-400">
            <div className="w-4 h-4 border-2 border-indigo-200 border-t-indigo-500 rounded-full animate-spin" />
            <span className="text-sm font-light">Just a moment…</span>
          </div>
        </div>
      </div>
    );
  }

  if (stage === "completing") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-stone-50">
        <div className="text-center space-y-4 px-6">
          <div className="w-14 h-14 rounded-full bg-emerald-50 border border-emerald-100 flex items-center justify-center mx-auto">
            <svg className="w-6 h-6 text-emerald-500" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
              <path strokeLinecap="round" strokeLinejoin="round" d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div>
            <p className="text-stone-700 font-medium">Thank you for sharing.</p>
            <p className="text-stone-400 text-sm mt-1 font-light">Putting it all together…</p>
          </div>
        </div>
      </div>
    );
  }

  if (stage === "error") {
    return (
      <div className="min-h-screen flex items-center justify-center bg-stone-50 px-6">
        <div className="text-center max-w-sm space-y-4">
          <p className="text-stone-500 text-sm">{errorMsg}</p>
          <button
            onClick={() => navigate("/demographics")}
            className="text-sm text-stone-700 underline underline-offset-4"
          >
            Complete your profile
          </button>
        </div>
      </div>
    );
  }

  if (!question) return null;

  return (
    <div className="min-h-screen bg-stone-50 flex flex-col">

      {/* ── Progress bar ──────────────────────────────────────────────────── */}
      <div className="fixed top-0 left-0 w-full z-10 bg-white shadow-sm">
        <div className="max-w-lg mx-auto px-5 py-3">
          {/* Step dots */}
          <div className="flex items-center gap-1.5 mb-2">
            {Array.from({ length: totalCount }).map((_, i) => {
              const done = i < answeredCount;
              const current = i === answeredCount;
              return (
                <div key={i} className="flex-1 flex items-center gap-1.5">
                  <div
                    className={`rounded-full transition-all duration-300 ${
                      done
                        ? "h-3 bg-indigo-500"
                        : current
                        ? "h-3 bg-indigo-300 ring-2 ring-indigo-400 ring-offset-1"
                        : "h-2.5 bg-gray-200"
                    }`}
                    style={{ minWidth: done || current ? "12px" : "10px" }}
                  />
                </div>
              );
            })}
          </div>
          {/* Continuous bar */}
          <div className="h-2 bg-gray-100 rounded-full overflow-hidden">
            <div
              className="h-full bg-gradient-to-r from-indigo-500 to-purple-500 rounded-full transition-all duration-500 ease-out"
              style={{ width: `${progressPct}%` }}
            />
          </div>
          {/* Label */}
          <div className="flex justify-between items-center mt-1.5">
            <span className="text-xs text-gray-400">
              {answeredCount === 0 ? "Let's begin" : `${answeredCount} answered`}
            </span>
            <span className="text-xs font-semibold text-indigo-600 tabular-nums">
              {answeredCount + 1} / {totalCount}
            </span>
          </div>
        </div>
      </div>

      {/* ── Question content ───────────────────────────────────────────────── */}
      <main className="flex-1 flex flex-col justify-center px-5 pt-28 pb-10 max-w-lg mx-auto w-full">

        {question.aspect && (
          <p className="text-xs font-semibold uppercase tracking-wider text-indigo-500 mb-3">
            {question.aspect}
          </p>
        )}
        <p className="text-stone-800 text-[1.05rem] leading-relaxed font-normal mb-10 whitespace-pre-line">
          {question.text}
        </p>

        <div className="space-y-3">
          {question.options.map((opt, idx) => (
            <button
              key={idx}
              onClick={() => !submitting && setSelected(idx)}
              disabled={submitting}
              className={`w-full text-left px-5 py-4 rounded-2xl border transition-all duration-150 text-sm leading-relaxed
                ${selected === idx
                  ? "border-stone-700 bg-stone-800 text-white shadow-sm"
                  : "border-stone-200 bg-white text-stone-600 hover:border-stone-300 hover:bg-stone-50 active:scale-[0.99]"
                }`}
            >
              {opt.label}
            </button>
          ))}
        </div>

        {/* Continue — appears only after selection */}
        <div
          className={`mt-8 flex justify-end transition-all duration-200 ${
            selected !== null ? "opacity-100" : "opacity-0 pointer-events-none"
          }`}
        >
          <button
            onClick={handleNext}
            disabled={selected === null || submitting}
            className="flex items-center gap-2 text-sm text-stone-500 hover:text-stone-800 transition-colors duration-150 group"
          >
            <span>Continue</span>
            <svg
              className="w-4 h-4 group-hover:translate-x-0.5 transition-transform duration-150"
              fill="none"
              viewBox="0 0 24 24"
              stroke="currentColor"
              strokeWidth={1.5}
            >
              <path strokeLinecap="round" strokeLinejoin="round" d="M13.5 4.5L21 12m0 0l-7.5 7.5M21 12H3" />
            </svg>
          </button>
        </div>

        {errorMsg && (
          <p className="text-xs text-red-400 mt-4 text-center">{errorMsg}</p>
        )}
      </main>
    </div>
  );
}
