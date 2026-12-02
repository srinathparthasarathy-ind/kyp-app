import { create } from "zustand";
import * as SecureStore from "expo-secure-store";
import { authApi } from "@/services/api";

interface AuthState {
  isAuthenticated: boolean;
  init: () => Promise<void>;
  login: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  isAuthenticated: false,

  init: async () => {
    const token = await SecureStore.getItemAsync("access_token");
    set({ isAuthenticated: !!token });
  },

  login: async (email, password) => {
    const { data } = await authApi.login(email, password);
    await SecureStore.setItemAsync("access_token", data.access_token);
    await SecureStore.setItemAsync("refresh_token", data.refresh_token);
    set({ isAuthenticated: true });
  },

  logout: async () => {
    const refreshToken = (await SecureStore.getItemAsync("refresh_token")) ?? "";
    await authApi.logout(refreshToken).catch(() => {});
    await SecureStore.deleteItemAsync("access_token");
    await SecureStore.deleteItemAsync("refresh_token");
    set({ isAuthenticated: false });
  },
}));
