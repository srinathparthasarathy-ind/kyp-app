import { useRef, useState, useEffect } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { useNavigate } from "react-router-dom";
import { usersApi } from "@/services/api";
import { Button } from "@/components/common/Button";
import { Input } from "@/components/common/Input";
import { Camera } from "lucide-react";

const schema = z.object({
  full_name: z.string().min(2, "Name must be at least 2 characters"),
  age: z.coerce.number().min(16, "Must be at least 16").max(100),
  gender: z.enum(["Male", "Female", "Non-binary", "Other", "Prefer not to say"], {
    errorMap: () => ({ message: "Please select a gender" }),
  }),
  city: z.string().min(2, "City required"),
  country: z.string().min(2, "Country required"),
});
type FormData = z.infer<typeof schema>;

export default function DemographicsPage() {
  const navigate = useNavigate();
  const fileRef = useRef<HTMLInputElement>(null);
  const [photoPreview, setPhotoPreview] = useState<string | null>(null);
  const [photoUrl, setPhotoUrl] = useState<string | null>(null);
  const [uploading, setUploading] = useState(false);
  const [photoError, setPhotoError] = useState<string | null>(null);
  const [isExisting, setIsExisting] = useState(false);
  const [loadingProfile, setLoadingProfile] = useState(true);

  const {
    register,
    handleSubmit,
    setError,
    reset,
    formState: { errors, isSubmitting },
  } = useForm<FormData>({ resolver: zodResolver(schema) });

  // Load existing profile on mount and pre-fill the form
  useEffect(() => {
    (async () => {
      try {
        const { data } = await usersApi.getMyDemographics();
        setIsExisting(true);
        reset({
          full_name: data.full_name ?? "",
          age: data.age ?? undefined,
          gender: data.gender ?? undefined,
          city: data.city ?? "",
          country: data.country ?? "",
        });
        if (data.photo_url) {
          setPhotoUrl(data.photo_url);
          setPhotoPreview(data.photo_url);
        }
      } catch {
        // 404 means no profile yet — that's fine, form stays blank
        setIsExisting(false);
      } finally {
        setLoadingProfile(false);
      }
    })();
  }, [reset]);

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    if (!file.type.startsWith("image/")) {
      setPhotoError("Please select an image file");
      return;
    }
    setPhotoError(null);
    setPhotoPreview(URL.createObjectURL(file));
    setUploading(true);
    try {
      const { data } = await usersApi.uploadPhoto(file);
      setPhotoUrl(data.photo_url);
    } catch {
      setPhotoError("Photo upload failed — please try again");
      setPhotoPreview(null);
    } finally {
      setUploading(false);
    }
  };

  const onSubmit = async (data: FormData) => {
    if (!photoUrl) {
      setPhotoError("Please upload a photo");
      return;
    }
    try {
      if (isExisting) {
        await usersApi.updateDemographics({ ...data, photo_url: photoUrl });
      } else {
        await usersApi.createDemographics({ ...data, photo_url: photoUrl });
        setIsExisting(true);
      }
      navigate("/dashboard");
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail;
      // If somehow we hit a conflict (race condition), fall back to update
      if (msg?.includes("already exist")) {
        try {
          await usersApi.updateDemographics({ ...data, photo_url: photoUrl });
          navigate("/dashboard");
        } catch {
          setError("root", { message: "Failed to save profile — please try again" });
        }
      } else {
        setError("root", { message: msg ?? "Failed to save profile — please try again" });
      }
    }
  };

  if (loadingProfile) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-primary-50 to-purple-50">
        <div className="w-8 h-8 border-4 border-primary-600 border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-purple-50 flex items-center justify-center px-4 py-10">
      <div className="card w-full max-w-md">
        <div className="text-center mb-8">
          <h1 className="text-2xl font-bold text-gray-900">
            {isExisting ? "Update your profile" : "Tell us about yourself"}
          </h1>
          <p className="text-sm text-gray-500 mt-1">
            {isExisting
              ? "Your details are pre-filled — change anything and save."
              : "This helps us personalise your experience."}
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-5">
          {/* Photo upload */}
          <div className="flex flex-col items-center gap-2">
            <button
              type="button"
              onClick={() => fileRef.current?.click()}
              className="relative w-24 h-24 rounded-full border-2 border-dashed border-gray-300 hover:border-primary-400 transition-colors flex items-center justify-center overflow-hidden bg-gray-50"
            >
              {photoPreview ? (
                <img src={photoPreview} alt="Preview" className="w-full h-full object-cover" />
              ) : (
                <div className="flex flex-col items-center gap-1 text-gray-400">
                  <Camera size={24} />
                  <span className="text-xs">Photo</span>
                </div>
              )}
              {uploading && (
                <div className="absolute inset-0 bg-black/40 flex items-center justify-center">
                  <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                </div>
              )}
            </button>
            <input ref={fileRef} type="file" accept="image/*" className="hidden" onChange={handleFileChange} />
            <p className="text-xs text-gray-400">
              {isExisting ? "Tap to change photo" : "Tap to upload a photo"}{" "}
              <span className="text-red-400">*</span>
            </p>
            {photoError && <p className="text-xs text-red-500">{photoError}</p>}
          </div>

          <Input
            label="Full name *"
            placeholder="Jane Doe"
            error={errors.full_name?.message}
            {...register("full_name")}
          />

          <div className="grid grid-cols-2 gap-3">
            <Input
              label="Age *"
              type="number"
              placeholder="28"
              error={errors.age?.message}
              {...register("age")}
            />
            <div className="flex flex-col gap-1">
              <label className="text-sm font-medium text-gray-700">Gender *</label>
              <select
                className={`input-field ${errors.gender ? "border-red-400 focus:ring-red-400" : ""}`}
                {...register("gender")}
              >
                <option value="" disabled>Select…</option>
                {["Male", "Female", "Non-binary", "Other", "Prefer not to say"].map((g) => (
                  <option key={g}>{g}</option>
                ))}
              </select>
              {errors.gender && <p className="text-xs text-red-500">{errors.gender.message}</p>}
            </div>
          </div>

          <Input label="City *" placeholder="Mumbai" error={errors.city?.message} {...register("city")} />
          <Input label="Country *" placeholder="India" error={errors.country?.message} {...register("country")} />

          {errors.root && (
            <p className="text-sm text-red-500 text-center">{errors.root.message}</p>
          )}

          <Button
            type="submit"
            loading={isSubmitting || uploading}
            disabled={uploading}
            className="w-full"
            size="lg"
          >
            {isExisting ? "Save Changes →" : "Start Assessment →"}
          </Button>
        </form>
      </div>
    </div>
  );
}
