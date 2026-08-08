"use client";

import { useState } from "react";
import { tokenStorage } from "../auth/tokenStorage";

export interface User {
  id: string;
  name: string;
  email: string;
  role: string;
}

export function useAuth() {
  const [user, setUser] = useState<User | null>(() => {
    if (typeof window === "undefined") return null;
    const token = tokenStorage.getToken();
    return token
      ? { id: "usr_default", name: "Cartoon Explorer", email: "user@cartoonmind.ai", role: "admin" }
      : null;
  });

  const [isAuthenticated, setIsAuthenticated] = useState<boolean>(() => {
    if (typeof window === "undefined") return false;
    return Boolean(tokenStorage.getToken());
  });

  const [isLoading] = useState<boolean>(false);

  const login = (token: string, userData: User) => {
    tokenStorage.setToken(token);
    setUser(userData);
    setIsAuthenticated(true);
  };

  const logout = () => {
    tokenStorage.removeToken();
    setUser(null);
    setIsAuthenticated(false);
  };

  return { user, isAuthenticated, isLoading, login, logout };
}
