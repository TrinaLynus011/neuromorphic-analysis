import { apiClient } from "./api-client";
import { UserRegister, TokenResponse } from "../types";

export const authService = {
  async register(data: UserRegister): Promise<TokenResponse> {
    const res = await apiClient.post<TokenResponse>("/auth/register", data);
    apiClient.setTokens(res.access_token, res.refresh_token);
    return res;
  },

  async login(formData: FormData): Promise<TokenResponse> {
    // Standard OAuth2 username/password login endpoint
    const urlSearchParams = new URLSearchParams();
    urlSearchParams.append("username", formData.get("username") as string);
    urlSearchParams.append("password", formData.get("password") as string);

    const res = await fetch(`${process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1"}/auth/login`, {
      method: "POST",
      headers: {
        "Content-Type": "application/x-www-form-urlencoded",
      },
      body: urlSearchParams.toString(),
    });

    if (!res.ok) {
      const errData = await res.json().catch(() => ({}));
      throw new Error(errData.detail || "Authentication failed");
    }

    const data = (await res.json()) as TokenResponse;
    apiClient.setTokens(data.access_token, data.refresh_token);
    return data;
  },

  logout() {
    apiClient.clearTokens();
  },

  getIsLoggedIn(): boolean {
    const tokens = apiClient.getTokens();
    return !!tokens.accessToken;
  },
};
