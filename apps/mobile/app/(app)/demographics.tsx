import { useState, useRef } from "react";
import {
  View, Text, TextInput, TouchableOpacity, ScrollView,
  Image, ActivityIndicator, Alert, Platform, KeyboardAvoidingView,
} from "react-native";
import { useRouter } from "expo-router";
import * as ImagePicker from "expo-image-picker";
import { usersApi } from "@/services/api";

const GENDERS = ["Male", "Female", "Non-binary", "Other", "Prefer not to say"] as const;

export default function DemographicsScreen() {
  const router = useRouter();
  const [form, setForm] = useState({
    full_name: "", age: "", gender: "", city: "", country: "",
  });
  const [photoUri, setPhotoUri] = useState<string | null>(null);
  const [photoUrl, setPhotoUrl] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  const pickImage = async () => {
    const { status } = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (status !== "granted") {
      Alert.alert("Permission needed", "Allow photo library access to upload your photo.");
      return;
    }
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      aspect: [1, 1],
      quality: 0.8,
    });
    if (result.canceled || !result.assets[0]) return;

    const asset = result.assets[0];
    setPhotoUri(asset.uri);
    setUploading(true);
    try {
      const filename = asset.uri.split("/").pop() ?? "photo.jpg";
      const type = asset.mimeType ?? "image/jpeg";
      const formData = new FormData();
      formData.append("file", { uri: asset.uri, name: filename, type } as unknown as Blob);
      const { data } = await usersApi.uploadPhoto(formData as unknown as File);
      setPhotoUrl(data.photo_url);
    } catch {
      Alert.alert("Upload failed", "Could not upload photo. Please try again.");
      setPhotoUri(null);
    } finally {
      setUploading(false);
    }
  };

  const handleSubmit = async () => {
    if (!form.full_name || !form.age || !form.gender || !form.city || !form.country) {
      setError("All fields are required");
      return;
    }
    if (!photoUrl) {
      setError("Please upload a photo");
      return;
    }
    if (isNaN(Number(form.age)) || Number(form.age) < 16) {
      setError("Please enter a valid age (16+)");
      return;
    }
    setError("");
    setSaving(true);
    try {
      const payload = {
        full_name: form.full_name,
        age: Number(form.age),
        gender: form.gender,
        city: form.city,
        country: form.country,
        photo_url: photoUrl,
      };
      try {
        await usersApi.createDemographics(payload);
      } catch (e: unknown) {
        const detail = (e as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
        if (detail?.includes("already exist")) {
          await usersApi.updateDemographics(payload);
        } else {
          throw e;
        }
      }
      router.push("/(app)/assessment");
    } catch {
      setError("Failed to save profile. Please try again.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <KeyboardAvoidingView
      behavior={Platform.OS === "ios" ? "padding" : "height"}
      className="flex-1 bg-gray-50"
    >
      <ScrollView contentContainerStyle={{ flexGrow: 1 }} className="px-5">
        <View className="py-8">
          <Text className="text-2xl font-bold text-gray-900 mb-1">Tell us about yourself</Text>
          <Text className="text-gray-500 text-sm mb-8">
            This personalises your assessment questions
          </Text>

          {/* Photo picker */}
          <View className="items-center mb-8">
            <TouchableOpacity
              onPress={pickImage}
              className="w-24 h-24 rounded-full border-2 border-dashed border-gray-300 items-center justify-center overflow-hidden"
              activeOpacity={0.7}
            >
              {photoUri ? (
                <Image source={{ uri: photoUri }} className="w-full h-full" />
              ) : (
                <View className="items-center">
                  <Text className="text-3xl">📷</Text>
                  <Text className="text-xs text-gray-400 mt-1">Photo *</Text>
                </View>
              )}
              {uploading && (
                <View className="absolute inset-0 bg-black/40 items-center justify-center">
                  <ActivityIndicator color="white" />
                </View>
              )}
            </TouchableOpacity>
          </View>

          {/* Fields */}
          <View className="space-y-4">
            {[
              { key: "full_name", label: "Full Name *", placeholder: "Jane Doe", keyboard: "default" },
              { key: "age", label: "Age *", placeholder: "28", keyboard: "numeric" },
              { key: "city", label: "City *", placeholder: "Mumbai" },
              { key: "country", label: "Country *", placeholder: "India" },
            ].map(({ key, label, placeholder, keyboard }) => (
              <View key={key}>
                <Text className="text-sm font-medium text-gray-700 mb-1">{label}</Text>
                <TextInput
                  className="border border-gray-300 rounded-xl px-4 py-3 bg-white text-gray-900 text-sm"
                  placeholder={placeholder}
                  value={(form as Record<string, string>)[key]}
                  onChangeText={(v) => setForm((f) => ({ ...f, [key]: v }))}
                  keyboardType={keyboard === "numeric" ? "numeric" : "default"}
                />
              </View>
            ))}

            {/* Gender */}
            <View>
              <Text className="text-sm font-medium text-gray-700 mb-1">Gender *</Text>
              <View className="flex-row flex-wrap gap-2">
                {GENDERS.map((g) => (
                  <TouchableOpacity
                    key={g}
                    onPress={() => setForm((f) => ({ ...f, gender: g }))}
                    className={`px-3 py-2 rounded-full border text-sm
                      ${form.gender === g
                        ? "bg-primary-600 border-primary-600"
                        : "bg-white border-gray-300"}`}
                    activeOpacity={0.7}
                  >
                    <Text className={form.gender === g ? "text-white font-medium" : "text-gray-700"}>
                      {g}
                    </Text>
                  </TouchableOpacity>
                ))}
              </View>
            </View>
          </View>

          {error ? (
            <Text className="text-red-500 text-sm text-center mt-4">{error}</Text>
          ) : null}

          <TouchableOpacity
            onPress={handleSubmit}
            disabled={saving || uploading}
            className="bg-primary-600 rounded-xl py-4 items-center mt-8"
            activeOpacity={0.8}
          >
            {saving ? (
              <ActivityIndicator color="white" />
            ) : (
              <Text className="text-white font-semibold text-base">Start Assessment →</Text>
            )}
          </TouchableOpacity>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
}
