import { useEffect, useState } from "react";
import {
  View, Text, TouchableOpacity, SafeAreaView, ActivityIndicator, ScrollView,
} from "react-native";
import { useRouter } from "expo-router";
import { usersApi, assessmentsApi } from "@/services/api";

interface Option { label: string }
interface Question {
  id: string;
  aspect: string;
  text: string;
  options: Option[];
  question_index: number;
  total_questions: number;
}

type Stage = "loading" | "question" | "completing" | "done" | "error";

export default function AssessmentScreen() {
  const router = useRouter();
  const [stage, setStage] = useState<Stage>("loading");
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [question, setQuestion] = useState<Question | null>(null);
  const [selected, setSelected] = useState<number | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const { data: demo } = await usersApi.getMyDemographics();
        if (!demo.demographics_complete) {
          router.replace("/(app)/demographics");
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
        setError("Could not start assessment. Please check your profile.");
        setStage("error");
      }
    })();
  }, []);

  const handleNext = async () => {
    if (selected === null || !sessionId || !question) return;
    setSubmitting(true);
    try {
      const { data } = await assessmentsApi.submitAnswer(sessionId, question.id, selected);
      setSelected(null);
      setError("");
      if (data.done) {
        setStage("completing");
        setTimeout(() => router.replace(`/(app)/results?sessionId=${sessionId}`), 1200);
      } else {
        setQuestion(data.question);
      }
    } catch {
      setError("Failed to submit. Please try again.");
    } finally {
      setSubmitting(false);
    }
  };

  const progress = question
    ? (question.question_index / question.total_questions) * 100
    : 0;

  if (stage === "loading") {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-gray-50">
        <ActivityIndicator size="large" color="#db2777" />
        <Text className="text-gray-500 mt-3 text-sm">Preparing assessment…</Text>
      </SafeAreaView>
    );
  }

  if (stage === "completing") {
    return (
      <SafeAreaView className="flex-1 items-center justify-center bg-primary-50">
        <View className="w-16 h-16 bg-primary-600 rounded-full items-center justify-center mb-4">
          <Text className="text-white text-3xl">✓</Text>
        </View>
        <Text className="text-2xl font-bold text-gray-900">Complete!</Text>
        <Text className="text-gray-500 mt-2">Analysing your responses…</Text>
        <ActivityIndicator color="#db2777" className="mt-4" />
      </SafeAreaView>
    );
  }

  if (stage === "error" || !question) {
    return (
      <SafeAreaView className="flex-1 items-center justify-center px-6 bg-gray-50">
        <Text className="text-red-500 text-center mb-6">{error || "Something went wrong"}</Text>
        <TouchableOpacity
          onPress={() => router.replace("/(app)/demographics")}
          className="bg-primary-600 rounded-xl px-6 py-3"
        >
          <Text className="text-white font-semibold">Update Profile</Text>
        </TouchableOpacity>
      </SafeAreaView>
    );
  }

  return (
    <SafeAreaView className="flex-1 bg-gray-50">
      {/* Progress header */}
      <View className="px-5 pt-4 pb-2">
        <View className="flex-row items-center justify-between mb-2">
          <Text className="text-xs font-semibold text-primary-600 uppercase tracking-wider">
            {question.aspect}
          </Text>
          <Text className="text-xs text-gray-400">
            {question.question_index + 1} / {question.total_questions}
          </Text>
        </View>
        <View className="h-1.5 bg-gray-200 rounded-full overflow-hidden">
          <View
            className="h-full bg-primary-600 rounded-full"
            style={{ width: `${progress}%` }}
          />
        </View>
      </View>

      <ScrollView
        className="flex-1 px-5"
        contentContainerStyle={{ paddingTop: 16, paddingBottom: 32 }}
      >
        {/* Question */}
        <View className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100 mb-5">
          <Text className="text-base font-semibold text-gray-900 leading-relaxed">
            {question.text}
          </Text>
        </View>

        {/* Options */}
        {question.options.map((opt, idx) => (
          <TouchableOpacity
            key={idx}
            onPress={() => setSelected(idx)}
            activeOpacity={0.7}
            className={`mb-3 p-4 rounded-2xl border-2 flex-row items-start
              ${selected === idx
                ? "border-primary-500 bg-primary-50"
                : "border-gray-200 bg-white"}`}
          >
            <View
              className={`w-7 h-7 rounded-full border-2 items-center justify-center mr-3 flex-shrink-0 mt-0.5
                ${selected === idx ? "border-primary-500 bg-primary-500" : "border-gray-300"}`}
            >
              <Text
                className={`text-xs font-bold ${selected === idx ? "text-white" : "text-gray-400"}`}
              >
                {String.fromCharCode(65 + idx)}
              </Text>
            </View>
            <Text
              className={`flex-1 text-sm leading-relaxed
                ${selected === idx ? "text-primary-900" : "text-gray-700"}`}
            >
              {opt.label}
            </Text>
          </TouchableOpacity>
        ))}

        {error ? <Text className="text-red-500 text-sm text-center mb-3">{error}</Text> : null}
      </ScrollView>

      {/* CTA */}
      <View className="px-5 pb-6">
        <TouchableOpacity
          onPress={handleNext}
          disabled={selected === null || submitting}
          className={`rounded-xl py-4 items-center
            ${selected !== null && !submitting ? "bg-primary-600" : "bg-gray-300"}`}
          activeOpacity={0.8}
        >
          {submitting ? (
            <ActivityIndicator color="white" />
          ) : (
            <Text className="text-white font-semibold text-base">
              {question.question_index + 1 < question.total_questions
                ? "Next →"
                : "Finish ✓"}
            </Text>
          )}
        </TouchableOpacity>
      </View>
    </SafeAreaView>
  );
}
