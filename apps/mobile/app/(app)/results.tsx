import { useLocalSearchParams, useRouter } from "expo-router";
import { useEffect, useState } from "react";
import {
  View, Text, ScrollView, TouchableOpacity, ActivityIndicator, Share,
} from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";
import { assessmentsApi } from "@/services/api";

interface Profile {
  top_needs: string[];
  dominant_mindset: string;
  belief: string;
  outlook: string | null;
  top_traits: string[];
  aspect_coverage: string[];
}

function Chip({ label, bg, text }: { label: string; bg: string; text: string }) {
  return (
    <View className={`px-3 py-1 rounded-full mr-2 mb-2 ${bg}`}>
      <Text className={`text-xs font-medium ${text}`}>{label}</Text>
    </View>
  );
}

export default function ResultsScreen() {
  const { sessionId } = useLocalSearchParams<{ sessionId: string }>();
  const router = useRouter();
  const [session, setSession] = useState<Record<string, unknown> | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!sessionId) return;
    assessmentsApi
      .getSession(sessionId)
      .then((r) => setSession(r.data))
      .catch(() => {})
      .finally(() => setLoading(false));
  }, [sessionId]);

  if (loading) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-gray-50">
        <ActivityIndicator size="large" color="#db2777" />
      </SafeAreaView>
    );
  }

  if (!session || session.status !== "completed") {
    return (
      <SafeAreaView className="flex-1 items-center justify-center px-6 bg-gray-50">
        <Text className="text-gray-500 text-center mb-4">Results not available yet</Text>
        <TouchableOpacity
          onPress={() => router.push("/(app)/assessment")}
          className="bg-primary-600 rounded-xl px-6 py-3"
        >
          <Text className="text-white font-semibold">Take Assessment</Text>
        </TouchableOpacity>
      </SafeAreaView>
    );
  }

  const profile = session.parameter_profile as Profile;

  const handleShare = async () => {
    await Share.share({
      message: `My KYP Profile: ${profile.dominant_mindset} mindset · ${profile.belief} beliefs · Traits: ${profile.top_traits.join(", ")}`,
    });
  };

  return (
    <SafeAreaView className="flex-1 bg-gray-50">
      <ScrollView contentContainerStyle={{ paddingBottom: 32 }}>
        {/* Hero */}
        <View className="mx-4 mt-4 p-6 rounded-2xl bg-primary-600">
          <Text className="text-white text-xs opacity-80 mb-1">Your Profile</Text>
          <Text className="text-white text-2xl font-bold">{profile.dominant_mindset} Mindset</Text>
          <Text className="text-white text-sm opacity-80 mt-1">
            {profile.belief} Beliefs · {profile.outlook ?? "Flexible"} Outlook
          </Text>
        </View>

        <View className="mx-4 mt-4 space-y-3">
          {/* Needs */}
          <View className="bg-white rounded-2xl p-4 border border-gray-100">
            <Text className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
              Core Needs
            </Text>
            <View className="flex-row flex-wrap">
              {profile.top_needs.map((n) => (
                <Chip key={n} label={n} bg="bg-orange-100" text="text-orange-700" />
              ))}
            </View>
          </View>

          {/* Traits */}
          <View className="bg-white rounded-2xl p-4 border border-gray-100">
            <Text className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
              Key Traits
            </Text>
            <View className="flex-row flex-wrap">
              {profile.top_traits.map((t) => (
                <Chip key={t} label={t} bg="bg-rose-100" text="text-rose-700" />
              ))}
            </View>
          </View>

          {/* Mindset breakdown */}
          <View className="bg-white rounded-2xl p-4 border border-gray-100">
            <Text className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
              Mindset Profile
            </Text>
            <View className="flex-row justify-around">
              {[
                { label: "Mindset", value: profile.dominant_mindset, bg: "bg-blue-100", text: "text-blue-700" },
                { label: "Belief", value: profile.belief, bg: "bg-green-100", text: "text-green-700" },
                { label: "Outlook", value: profile.outlook ?? "—", bg: "bg-purple-100", text: "text-purple-700" },
              ].map(({ label, value, bg, text }) => (
                <View key={label} className="items-center flex-1">
                  <Text className="text-xs text-gray-400 mb-2">{label}</Text>
                  <Chip label={value} bg={bg} text={text} />
                </View>
              ))}
            </View>
          </View>

          {/* Aspects */}
          <View className="bg-white rounded-2xl p-4 border border-gray-100">
            <Text className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-3">
              Areas Assessed
            </Text>
            <View className="flex-row flex-wrap">
              {profile.aspect_coverage.map((a) => (
                <Chip key={a} label={a} bg="bg-gray-100" text="text-gray-600" />
              ))}
            </View>
          </View>
        </View>

        {/* Actions */}
        <View className="mx-4 mt-4 flex-row gap-3">
          <TouchableOpacity
            onPress={() => router.push("/(app)/history")}
            className="flex-1 border border-gray-300 rounded-xl py-3 items-center"
            activeOpacity={0.8}
          >
            <Text className="text-gray-700 font-semibold text-sm">History</Text>
          </TouchableOpacity>
          <TouchableOpacity
            onPress={handleShare}
            className="flex-1 bg-primary-600 rounded-xl py-3 items-center"
            activeOpacity={0.8}
          >
            <Text className="text-white font-semibold text-sm">Share Profile</Text>
          </TouchableOpacity>
        </View>

        <TouchableOpacity
          onPress={() => router.push("/(app)/assessment")}
          className="mx-4 mt-3 border border-primary-200 rounded-xl py-3 items-center bg-primary-50"
          activeOpacity={0.8}
        >
          <Text className="text-primary-600 font-semibold text-sm">Retake Assessment</Text>
        </TouchableOpacity>
      </ScrollView>
    </SafeAreaView>
  );
}
