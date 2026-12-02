import { create } from "zustand";
import { authApi } from "@/services/api";

interface AuthState {
  isAuthenticated: boolean;
  role: "user" | "admin" | null;
  init: () => void;
  login: (email: string, password: string) => Promise<void>;
  adminLogin: (username: string, password: string) => Promise<void>;
  googleLogin: (idToken: string) => Promise<void>;
  logout: () => Promise<void>;
}

function saveTokens(data: { access_token: string; refresh_token: string; role: string }) {
  localStorage.setItem("access_token", data.access_token);
  localStorage.setItem("refresh_token", data.refresh_token);
  localStorage.setItem("role", data.role);
}

export const useAuthStore = create<AuthState>((set) => ({
  isAuthenticated: false,
  role: null,

  init: () => {
    const token = localStorage.getItem("access_token");
    const role = localStorage.getItem("role") as "user" | "admin" | null;
    set({ isAuthenticated: !!token, role: token ? role : null });
  },

  login: async (email, password) => {
    const { data } = await authApi.login(email, password);
    saveTokens(data);
    set({ isAuthenticated: true, role: data.role as "user" });
  },

  adminLogin: async (username, password) => {
    const { data } = await authApi.adminLogin(username, password);
    saveTokens(data);
    set({ isAuthenticated: true, role: "admin" });
  },

  googleLogin: async (idToken) => {
    const { data } = await authApi.googleLogin(idToken);
    saveTokens(data);
    set({ isAuthenticated: true, role: data.role as "user" });
  },

  logout: async () => {
    const rt = localStorage.getItem("refresh_token") ?? "";
    await authApi.logout(rt).catch(() => {});
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("role");
    set({ isAuthenticated: false, role: null });
  },
}));
