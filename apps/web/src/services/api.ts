import axios from "axios";

export const api = axios.create({
  baseURL: "/api",
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("access_token");
  if (token) config.headers.Authorization = `Bearer ${token}`;
  return config;
});

api.interceptors.response.use(
  (res) => res,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const rt = localStorage.getItem("refresh_token");
      if (rt) {
        try {
          const { data } = await axios.post("/api/auth/refresh", { refresh_token: rt });
          localStorage.setItem("access_token", data.access_token);
          localStorage.setItem("refresh_token", data.refresh_token);
          localStorage.setItem("role", data.role ?? "user");
          original.headers.Authorization = `Bearer ${data.access_token}`;
          return api(original);
        } catch {
          localStorage.clear();
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

// ─── Auth ─────────────────────────────────────────────────────────────────────
export const authApi = {
  register: (email: string, password: string) =>
    api.post("/auth/register", { email, password }),
  login: (email: string, password: string) =>
    api.post<{ access_token: string; refresh_token: string; role: string }>(
      "/auth/login", { email, password }
    ),
  adminLogin: (username: string, password: string) =>
    api.post<{ access_token: string; refresh_token: string; role: string }>(
      "/auth/admin/login", { username, password }
    ),
  googleLogin: (idToken: string) =>
    api.post<{ access_token: string; refresh_token: string; role: string }>(
      "/auth/google", { id_token: idToken }
    ),
  logout: (refreshToken: string) =>
    api.post("/auth/logout", { refresh_token: refreshToken }),
};

// ─── Users / Demographics ─────────────────────────────────────────────────────
export const usersApi = {
  getMyDemographics: () => api.get("/users/me/demographics"),
  createDemographics: (data: object) => api.post("/users/me/demographics", data),
  updateDemographics: (data: object) => api.patch("/users/me/demographics", data),
  uploadPhoto: (file: File) => {
    const fd = new FormData();
    fd.append("file", file);
    return api.post<{ photo_url: string }>("/users/me/photo", fd, {
      headers: { "Content-Type": "multipart/form-data" },
    });
  },
  // Admin
  searchUsers: (params: object) => api.get("/users/search", { params }),
  getUserDemographics: (userId: string) => api.get(`/users/${userId}/demographics`),
};

// ─── Assessments ──────────────────────────────────────────────────────────────
export const assessmentsApi = {
  startSession: (demographics: object) =>
    api.post("/assessments/sessions", demographics),
  submitAnswer: (
    sessionId: string,
    questionId: string,
    optionIndex: number
  ) =>
    api.post(`/assessments/sessions/${sessionId}/answer`, {
      question_id: questionId,
      option_index: optionIndex,
    }),
  getMySessions: () => api.get("/assessments/sessions/me"),
  getSession: (sessionId: string) => api.get(`/assessments/sessions/${sessionId}`),
  getQuestionCount: () => api.get("/assessments/config/question-count"),
  setQuestionCount: (count: number) =>
    api.put("/assessments/config/question-count", { question_count: count }),
  // Admin
  listQuestions: () => api.get("/assessments/questions"),
  getUserSessions: (userId: string) =>
    api.get(`/assessments/sessions/user/${userId}`),
  getSessionQA: (sessionId: string) =>
    api.get(`/assessments/sessions/${sessionId}/qa`),
  getCompatibility: (userIdA: string, userIdB: string) =>
    api.post("/assessments/compatibility", { user_id_a: userIdA, user_id_b: userIdB }),
  getMatches: (params: {
    cities?: string[];
    genders?: string[];
    age_buckets?: string[];
    sort?: "asc" | "desc";
    limit?: number;
    offset?: number;
  }) =>
    api.get("/assessments/matches", {
      params,
      // FastAPI expects repeated keys (cities=a&cities=b), not cities[]=a
      paramsSerializer: { indexes: null },
    }),
};
