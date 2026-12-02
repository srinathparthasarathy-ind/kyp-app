import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { assessmentsApi } from "@/services/api";
import { ClipboardList, ChevronRight, CheckCircle, Clock, PlusCircle } from "lucide-react";

interface Session {
  id: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  parameter_profile: Record<string, unknown> | null;
  question_count: number;
}

export default function HistoryPage() {
  const navigate = useNavigate();

  const { data, isLoading } = useQuery({
    queryKey: ["my-sessions"],
    queryFn: () => assessmentsApi.getMySessions().then((r) => r.data),
  });

  const sessions: Session[] = data ?? [];

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-4 py-4 flex items-center justify-between max-w-2xl mx-auto">
        <div className="flex items-center gap-2">
          <ClipboardList size={20} className="text-primary-600" />
          <h1 className="font-bold text-gray-900">Assessment History</h1>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => navigate("/dashboard")}
            className="btn-secondary text-sm"
          >
            Dashboard
          </button>
          <button
            onClick={() => navigate("/assessment")}
            className="btn-primary text-sm flex items-center gap-1"
          >
            <PlusCircle size={14} /> New
          </button>
        </div>
      </header>

      <main className="max-w-2xl mx-auto px-4 py-6 space-y-3">
        {isLoading && (
          <div className="flex justify-center py-12">
            <div className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin" />
          </div>
        )}

        {!isLoading && sessions.length === 0 && (
          <div className="card flex flex-col items-center py-16 text-center">
            <ClipboardList size={48} className="text-gray-300 mb-4" />
            <p className="font-semibold text-gray-600">No assessments yet</p>
            <p className="text-sm text-gray-400 mt-1 mb-6">
              Take your first assessment to discover your compatibility profile
            </p>
            <button onClick={() => navigate("/assessment")} className="btn-primary">
              Start Assessment
            </button>
          </div>
        )}

        {sessions.map((s, index) => {
          const profile = s.parameter_profile as Record<string, unknown> | null;
          const date = new Date(s.started_at).toLocaleDateString("en-US", {
            month: "short",
            day: "numeric",
            year: "numeric",
          });

          return (
            <div
              key={s.id}
              onClick={() => s.status === "completed" && navigate(`/results/${s.id}`)}
              className={`card flex items-center gap-4 ${s.status === "completed" ? "cursor-pointer hover:shadow-md transition-shadow" : ""}`}
            >
              <div className="flex-shrink-0">
                {s.status === "completed" ? (
                  <CheckCircle size={24} className="text-green-500" />
                ) : (
                  <Clock size={24} className="text-amber-500" />
                )}
              </div>

              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <p className="font-semibold text-gray-800">
                    Assessment #{sessions.length - index}
                  </p>
                  <span className={`text-xs px-2 py-0.5 rounded-full font-medium
                    ${s.status === "completed"
                      ? "bg-green-100 text-green-700"
                      : "bg-amber-100 text-amber-700"}`}
                  >
                    {s.status === "completed" ? "Completed" : "In Progress"}
                  </span>
                </div>
                <p className="text-xs text-gray-400 mt-0.5">{date} · {s.question_count} questions answered</p>
                {profile && (
                  <p className="text-xs text-primary-600 mt-1 font-medium">
                    {profile.dominant_mindset as string} · {profile.belief as string} · {(profile.top_traits as string[])?.[0]}
                  </p>
                )}
              </div>

              {s.status === "completed" && (
                <ChevronRight size={16} className="text-gray-400 flex-shrink-0" />
              )}
            </div>
          );
        })}
      </main>
    </div>
  );
}
