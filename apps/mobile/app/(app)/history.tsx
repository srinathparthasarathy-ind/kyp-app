import { useEffect, useState } from "react";
import {
  View, Text, ScrollView, TouchableOpacity, ActivityIndicator,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { useRouter } from "expo-router";
import { assessmentsApi } from "@/services/api";

interface Session {
  id: string;
  status: string;
  started_at: string;
  completed_at: string | null;
  parameter_profile: Record<string, unknown> | null;
  question_count: number;
}

export default function HistoryScreen() {
  const router = useRouter();
  const [sessions, setSessions] = useState<Session[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    assessmentsApi
      .getMySessions()
      .then((r) => setSessions(r.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  return (
    <SafeAreaView className="flex-1 bg-gray-50">
      <View className="flex-row items-center justify-between px-5 py-4 bg-white border-b border-gray-200">
        <Text className="text-lg font-bold text-gray-900">Assessment History</Text>
        <TouchableOpacity
          onPress={() => router.push("/(app)/assessment")}
          className="bg-primary-600 rounded-xl px-4 py-2"
        >
          <Text className="text-white text-xs font-semibold">+ New</Text>
        </TouchableOpacity>
      </View>

      {loading ? (
        <View className="flex-1 items-center justify-center">
          <ActivityIndicator size="large" color="#db2777" />
        </View>
      ) : sessions.length === 0 ? (
        <View className="flex-1 items-center justify-center px-6">
          <Text className="text-4xl mb-4">📋</Text>
          <Text className="text-lg font-semibold text-gray-700 mb-2">No assessments yet</Text>
          <Text className="text-gray-400 text-sm text-center mb-8">
            Take your first assessment to discover your compatibility profile
          </Text>
          <TouchableOpacity
            onPress={() => router.push("/(app)/assessment")}
            className="bg-primary-600 rounded-xl px-8 py-3"
          >
            <Text className="text-white font-semibold">Start Assessment</Text>
          </TouchableOpacity>
        </View>
      ) : (
        <ScrollView className="flex-1 px-4 pt-4" contentContainerStyle={{ paddingBottom: 32 }}>
          {sessions.map((s, index) => {
            const profile = s.parameter_profile as Record<string, unknown> | null;
            const date = new Date(s.started_at).toLocaleDateString("en-US", {
              month: "short", day: "numeric", year: "numeric",
            });
            const isCompleted = s.status === "completed";

            return (
              <TouchableOpacity
                key={s.id}
                onPress={() => isCompleted && router.push(`/(app)/results?sessionId=${s.id}`)}
                activeOpacity={isCompleted ? 0.7 : 1}
                className="bg-white rounded-2xl p-4 mb-3 border border-gray-100 flex-row items-start gap-3"
              >
                <View className={`w-10 h-10 rounded-full items-center justify-center flex-shrink-0 ${isCompleted ? "bg-green-100" : "bg-amber-100"}`}>
                  <Text>{isCompleted ? "✅" : "⏳"}</Text>
                </View>
                <View className="flex-1 min-w-0">
                  <View className="flex-row items-center gap-2 mb-0.5">
                    <Text className="font-semibold text-gray-800">
                      Assessment #{sessions.length - index}
                    </Text>
                    <View className={`px-2 py-0.5 rounded-full ${isCompleted ? "bg-green-100" : "bg-amber-100"}`}>
                      <Text className={`text-xs font-medium ${isCompleted ? "text-green-700" : "text-amber-700"}`}>
                        {isCompleted ? "Completed" : "In Progress"}
                      </Text>
                    </View>
                  </View>
                  <Text className="text-xs text-gray-400">{date} · {s.question_count} Qs</Text>
                  {profile && (
                    <Text className="text-xs text-primary-600 mt-1 font-medium">
                      {profile.dominant_mindset as string} · {(profile.top_traits as string[])?.[0]}
                    </Text>
                  )}
                </View>
                {isCompleted && <Text className="text-gray-400 text-lg">›</Text>}
              </TouchableOpacity>
            );
          })}
        </ScrollView>
      )}
    </SafeAreaView>
  );
}
