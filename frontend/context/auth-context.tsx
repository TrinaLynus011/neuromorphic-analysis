"use client";

import React, { createContext, useContext, useState, useEffect } from "react";
import { useRouter } from "next/navigation";
import { UserProfile } from "../types";
import { authService } from "../services/auth";
import { apiClient } from "../services/api-client";

interface AuthContextType {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (formData: FormData) => Promise<void>;
  register: (email: string, name: string, password?: string) => Promise<void>;
  logout: () => void;
  hasPermission: (permission: string) => boolean;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

// Helper to decode JWT without a library
function decodeJwt(token: string): any {
  try {
    const base64Url = token.split(".")[1];
    const base64 = base64Url.replace(/-/g, "+").replace(/_/g, "/");
    const jsonPayload = decodeURIComponent(
      atob(base64)
        .split("")
        .map((c) => "%" + ("00" + c.charCodeAt(0).toString(16)).slice(-2))
        .join("")
    );
    return JSON.parse(jsonPayload);
  } catch (e) {
    return null;
  }
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();

  const loadSession = async () => {
    setIsLoading(true);
    const tokens = apiClient.getTokens();
    
    if (tokens.accessToken) {
      const decoded = decodeJwt(tokens.accessToken);
      if (decoded && decoded.sub) {
        // Build mock clinical user profile based on decoded JWT
        const email = decoded.sub;
        const isAdmin = email.startsWith("admin");
        const isResearcher = email.startsWith("researcher");

        let roles = [{
          id: "role-clinician",
          name: "Clinician",
          permissions: [
            { id: "p1", name: "read_patient" },
            { id: "p2", name: "write_vitals" }
          ]
        }];

        if (isAdmin) {
          roles = [{
            id: "role-admin",
            name: "Administrator",
            permissions: [
              { id: "p1", name: "read_patient" },
              { id: "p2", name: "write_vitals" },
              { id: "p3", name: "admin_control" }
            ]
          }];
        } else if (isResearcher) {
          roles = [{
            id: "role-researcher",
            name: "Clinical Researcher",
            permissions: [
              { id: "p1", name: "read_patient" },
              { id: "p2", name: "write_vitals" },
              { id: "p4", name: "research_metrics" }
            ]
          }];
        }

        setUser({
          id: decoded.user_id || "user-id-001",
          email: email,
          name: email.split("@")[0].toUpperCase(),
          is_active: true,
          roles: roles
        });
      } else {
        apiClient.clearTokens();
        setUser(null);
      }
    } else {
      setUser(null);
    }
    setIsLoading(false);
  };

  useEffect(() => {
    loadSession();

    // Listen to global client logout triggers (e.g. 401 token refresh failures)
    const handleGlobalLogout = () => {
      logout();
    };

    window.addEventListener("auth_logout", handleGlobalLogout);
    return () => {
      window.removeEventListener("auth_logout", handleGlobalLogout);
    };
  }, []);

  const login = async (formData: FormData) => {
    setIsLoading(true);
    try {
      await authService.login(formData);
      await loadSession();
      router.push("/dashboard");
    } catch (error) {
      setIsLoading(false);
      throw error;
    }
  };

  const register = async (email: string, name: string, password?: string) => {
    setIsLoading(true);
    try {
      await authService.register({ email, name, password: password || "Password123!" });
      await loadSession();
      router.push("/dashboard");
    } catch (error) {
      setIsLoading(false);
      throw error;
    }
  };

  const logout = () => {
    authService.logout();
    setUser(null);
    router.push("/login");
  };

  const hasPermission = (permission: string): boolean => {
    if (!user) return false;
    return user.roles.some((role) =>
      role.permissions.some((perm) => perm.name === permission)
    );
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        login,
        register,
        logout,
        hasPermission,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
