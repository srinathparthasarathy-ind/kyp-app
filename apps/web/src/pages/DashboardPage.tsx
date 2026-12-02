import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { useAuthStore } from "@/hooks/useAuth";
import { assessmentsApi, usersApi } from "@/services/api";
import { ClipboardList, User, LogOut, PlayCircle, History, ChevronRight } from "lucide-react";

export default function DashboardPage() {
  const navigate = useNavigate();
  const { logout } = useAuthStore();

  const { data: demographics } = useQuery({
    queryKey: ["my-demographics"],
    queryFn: () => usersApi.getMyDemographics().then((r) => r.data).catch(() => null),
  });

  const { data: sessions } = useQuery({
    queryKey: ["my-sessions-brief"],
    queryFn: () => assessmentsApi.getMySessions().then((r) => r.data),
  });

  const latestCompleted = (sessions ?? []).find((s: { status: string }) => s.status === "completed");
  const profile = latestCompleted?.parameter_profile as Record<string, unknown> | null;

  const handleLogout = async () => {
    await logout();
    navigate("/login");
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-4 py-4 flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="w-8 h-8 bg-primary-600 rounded-lg flex items-center justify-center">
            <span className="text-white font-bold text-sm">K</span>
          </div>
          <span className="font-bold text-gray-900">KYP</span>
        </div>
        <button
          onClick={handleLogout}
          className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
        >
          <LogOut size={16} /> Sign out
        </button>
      </header>

      <main className="max-w-lg mx-auto px-4 py-6 space-y-4">
        {/* Welcome */}
        <div className="card bg-gradient-to-r from-primary-600 to-purple-600 text-white">
          <p className="text-sm opacity-80">Welcome back</p>
          <h2 className="text-xl font-bold mt-1">
            {demographics?.full_name ?? "Know Your Partner"}
          </h2>
          {demographics && (
            <p className="text-sm opacity-80 mt-0.5">
              {demographics.age}y · {demographics.city}, {demographics.country}
            </p>
          )}
        </div>

        {/* Profile snapshot */}
        {profile && (
          <div
            className="card cursor-pointer hover:shadow-md transition-shadow"
            onClick={() => navigate(`/results/${latestCompleted?.id}`)}
          >
            <div className="flex items-center justify-between mb-3">
              <p className="font-semibold text-gray-800">Your Latest Profile</p>
              <ChevronRight size={16} className="text-gray-400" />
            </div>
            <div className="flex flex-wrap gap-2">
              <span className="bg-blue-100 text-blue-700 text-xs px-2 py-1 rounded-full font-medium">
                {profile.dominant_mindset as string}
              </span>
              <span className="bg-green-100 text-green-700 text-xs px-2 py-1 rounded-full font-medium">
                {profile.belief as string}
              </span>
              {(profile.top_traits as string[])?.slice(0, 2).map((t) => (
                <span key={t} className="bg-rose-100 text-rose-700 text-xs px-2 py-1 rounded-full font-medium">
                  {t}
                </span>
              ))}
            </div>
          </div>
        )}

        {/* Quick actions */}
        <div className="grid grid-cols-2 gap-3">
          <button
            onClick={() => navigate(demographics?.demographics_complete ? "/assessment" : "/demographics")}
            className="card flex flex-col items-center gap-2 p-5 hover:shadow-md transition-shadow"
          >
            <PlayCircle size={28} className="text-primary-600" />
            <p className="font-semibold text-gray-800 text-sm">
              {sessions && sessions.length > 0 ? "New Assessment" : "Start Assessment"}
            </p>
            <p className="text-xs text-gray-400 text-center">
              {sessions && sessions.length > 0
                ? "Take a fresh assessment"
                : "Discover your compatibility profile"}
            </p>
          </button>

          <button
            onClick={() => navigate("/history")}
            className="card flex flex-col items-center gap-2 p-5 hover:shadow-md transition-shadow"
          >
            <History size={28} className="text-purple-600" />
            <p className="font-semibold text-gray-800 text-sm">History</p>
            <p className="text-xs text-gray-400 text-center">
              {sessions?.length ?? 0} assessment{(sessions?.length ?? 0) !== 1 ? "s" : ""} taken
            </p>
          </button>

          <button
            onClick={() => navigate("/demographics")}
            className="card flex flex-col items-center gap-2 p-5 hover:shadow-md transition-shadow"
          >
            <User size={28} className="text-teal-600" />
            <p className="font-semibold text-gray-800 text-sm">My Profile</p>
            <p className="text-xs text-gray-400 text-center">Update your details</p>
          </button>

          <div className="card flex flex-col items-center gap-2 p-5 opacity-50">
            <ClipboardList size={28} className="text-gray-400" />
            <p className="font-semibold text-gray-600 text-sm">Compatibility</p>
            <p className="text-xs text-gray-400 text-center">Coming soon</p>
          </div>
        </div>
      </main>
    </div>
  );
}
