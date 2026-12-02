// ─── Auth ─────────────────────────────────────────────────────────────────────
export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
  role: "user" | "admin";
}

// ─── Demographics ─────────────────────────────────────────────────────────────
export interface Demographics {
  id: string;
  user_id: string;
  full_name: string | null;
  age: number | null;
  gender: "Male" | "Female" | "Non-binary" | "Other" | "Prefer not to say" | null;
  city: string | null;
  country: string | null;
  photo_url: string | null;
  bio: string | null;
  partner_id: string | null;
  demographics_complete: boolean;
  created_at: string;
  updated_at: string;
}

// ─── Questions ────────────────────────────────────────────────────────────────
export interface QuestionOption {
  label: string;
}

export interface Question {
  id: string;
  aspect: string;
  text: string;
  options: QuestionOption[];
  question_index: number;
  total_questions: number;
}

// ─── Sessions ─────────────────────────────────────────────────────────────────
export interface ParameterProfile {
  top_needs: string[];
  dominant_mindset: string;
  belief: "Open" | "Limiting";
  outlook: "Hopeful" | "GoGetter" | "Trusting" | "Undeserving" | null;
  top_traits: string[];
  aspect_coverage: string[];
  needs_detail: Record<string, number>;
  mindset_detail: Record<string, number>;
  traits_detail: Record<string, number>;
}

export interface SessionSummary {
  id: string;
  status: "in_progress" | "completed";
  started_at: string;
  completed_at: string | null;
  parameter_profile: ParameterProfile | null;
  question_count: number;
}

export interface SessionFull extends SessionSummary {
  user_id: string;
  demographics_snapshot: Record<string, unknown>;
  question_sequence: string[];
  answers: Record<string, number>;
}

// ─── Admin search ─────────────────────────────────────────────────────────────
export interface UserSearchResult {
  user_id: string;
  full_name: string | null;
  age: number | null;
  gender: string | null;
  city: string | null;
  country: string | null;
  photo_url: string | null;
  created_at: string;
}

// ─── Assessment aspects & parameters ─────────────────────────────────────────
export const ASPECTS = [
  "Daily Routine",
  "Health & Wellness",
  "Work-Life Balance",
  "Finance",
  "Religious & Spiritual Outlook",
  "Culture & Family Traditions",
  "Food",
  "Children",
  "Sexual Needs",
  "Entertainment & Vacations",
  "Social Interaction",
  "Conflict Resolution",
  "Luxuries",
  "Lifestyle",
  "Parents",
  "Intellectual Thoughts",
  "Professional & Career",
] as const;

export type Aspect = (typeof ASPECTS)[number];

export const MINDSETS = [
  "Growth", "Fixed", "Scarcity", "Abundance",
  "Optimistic", "Pessimistic", "Neutral", "Conservative",
] as const;

export const BELIEFS = ["Open", "Limiting"] as const;

export const OUTLOOKS = ["Hopeful", "GoGetter", "Trusting", "Undeserving"] as const;

export const TRAITS = [
  "Analytical", "Creative", "Collaborative", "Patient", "Sporty",
  "Controlling", "Forgiving", "Cooperative", "Grudgeful", "Empathetic",
  "Sympathetic", "Fearful", "Inclusive", "Exclusive", "Self-centered",
  "Disciplined", "Hopeful",
] as const;
