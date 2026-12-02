import { View, Text, TouchableOpacity, ScrollView } from "react-native";
import { useRouter } from "expo-router";
import { SafeAreaView } from "react-native-safe-area-context";
import { useAuthStore } from "@/hooks/useAuth";

const MENU_ITEMS = [
  { title: "My Profile", desc: "View and update your profile", href: "/(app)/profile" },
  { title: "Assessments", desc: "Take KYP assessments", href: "/(app)/assessments" },
  { title: "Partner", desc: "Manage your partner connection", href: "/(app)/partner" },
  { title: "Results", desc: "View your assessment results", href: "/(app)/results" },
] as const;

export default function DashboardScreen() {
  const router = useRouter();
  const logout = useAuthStore((s) => s.logout);

  const handleLogout = async () => {
    await logout();
    router.replace("/(auth)/login");
  };

  return (
    <SafeAreaView className="flex-1 bg-gray-50">
      <View className="flex-row items-center justify-between px-4 py-4 bg-white border-b border-gray-200">
        <Text className="text-xl font-bold text-primary-600">KYP</Text>
        <TouchableOpacity onPress={handleLogout}>
          <Text className="text-sm text-gray-500">Sign out</Text>
        </TouchableOpacity>
      </View>

      <ScrollView className="flex-1 px-4 py-6" contentContainerStyle={{ gap: 12 }}>
        <View className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100">
          <Text className="text-lg font-semibold text-gray-800 mb-1">Welcome to KYP</Text>
          <Text className="text-sm text-gray-500">
            Your base app is ready. Share your requirements and we'll build the features.
          </Text>
        </View>

        <View className="flex-row flex-wrap gap-3">
          {MENU_ITEMS.map((item) => (
            <TouchableOpacity
              key={item.href}
              onPress={() => router.push(item.href as any)}
              className="bg-white rounded-2xl p-4 shadow-sm border border-gray-100 flex-1 min-w-[45%]"
              activeOpacity={0.7}
            >
              <Text className="font-medium text-gray-800 text-sm">{item.title}</Text>
              <Text className="text-xs text-gray-500 mt-1">{item.desc}</Text>
            </TouchableOpacity>
          ))}
        </View>
      </ScrollView>
    </SafeAreaView>
  );
}
