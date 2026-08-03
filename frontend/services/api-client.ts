// API Client wrapper for NeuCareFlow backend

const DEFAULT_API_URL = "http://localhost:8000/api/v1";

export class ApiError extends Error {
  status: number;
  info: any;

  constructor(message: string, status: number, info?: any) {
    super(message);
    this.status = status;
    this.info = info;
    this.name = "ApiError";
  }
}

class ApiClient {
  private getBaseUrl(): string {
    return process.env.NEXT_PUBLIC_API_URL || DEFAULT_API_URL;
  }

  getTokens() {
    if (typeof window === "undefined") return { accessToken: null, refreshToken: null };
    return {
      accessToken: localStorage.getItem("accessToken"),
      refreshToken: localStorage.getItem("refreshToken"),
    };
  }

  setTokens(accessToken: string, refreshToken: string) {
    if (typeof window === "undefined") return;
    localStorage.setItem("accessToken", accessToken);
    localStorage.setItem("refreshToken", refreshToken);
  }

  clearTokens() {
    if (typeof window === "undefined") return;
    localStorage.removeItem("accessToken");
    localStorage.removeItem("refreshToken");
  }

  private async refreshAccessToken(): Promise<string | null> {
    const { refreshToken } = this.getTokens();
    if (!refreshToken) return null;

    try {
      const response = await fetch(`${this.getBaseUrl()}/auth/refresh`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({ refresh_token: refreshToken }),
      });

      if (!response.ok) {
        this.clearTokens();
        return null;
      }

      const data = await response.json();
      if (data.access_token && data.refresh_token) {
        this.setTokens(data.access_token, data.refresh_token);
        return data.access_token;
      }
      return null;
    } catch (err) {
      this.clearTokens();
      return null;
    }
  }

  async request<T>(
    endpoint: string,
    options: RequestInit = {},
    retried = false
  ): Promise<T> {
    const baseUrl = this.getBaseUrl();
    const cleanEndpoint = endpoint.startsWith("/") ? endpoint : `/${endpoint}`;
    const url = `${baseUrl}${cleanEndpoint}`;

    // Setup headers
    const headers = new Headers(options.headers || {});
    if (!headers.has("Content-Type") && !(options.body instanceof FormData)) {
      headers.set("Content-Type", "application/json");
    }

    // Inject Auth Bearer token
    const { accessToken } = this.getTokens();
    if (accessToken) {
      headers.set("Authorization", `Bearer ${accessToken}`);
    }

    const config: RequestInit = {
      ...options,
      headers,
    };

    try {
      const response = await fetch(url, config);

      if (response.status === 401 && !retried) {
        // Try to refresh access token
        const newAccessToken = await this.refreshAccessToken();
        if (newAccessToken) {
          // Retry the request once with new token
          headers.set("Authorization", `Bearer ${newAccessToken}`);
          return this.request<T>(endpoint, { ...options, headers }, true);
        } else {
          // Force logout or dispatch event
          if (typeof window !== "undefined") {
            window.dispatchEvent(new Event("auth_logout"));
          }
          throw new ApiError("Session expired. Please log in again.", 401);
        }
      }

      if (!response.ok) {
        let errorInfo = null;
        try {
          errorInfo = await response.json();
        } catch (_) {
          errorInfo = await response.text();
        }
        throw new ApiError(
          errorInfo?.detail || response.statusText || "Request failed",
          response.status,
          errorInfo
        );
      }

      // Empty response body (status 204 or delete responses)
      if (response.status === 204) {
        return {} as T;
      }

      return (await response.json()) as T;
    } catch (error: any) {
      if (error instanceof ApiError) {
        throw error;
      }
      throw new ApiError(error.message || "Network connection failure", 500);
    }
  }

  get<T>(endpoint: string, options?: RequestInit): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: "GET" });
  }

  post<T>(endpoint: string, body?: any, options?: RequestInit): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      method: "POST",
      body: body ? JSON.stringify(body) : undefined,
    });
  }

  put<T>(endpoint: string, body?: any, options?: RequestInit): Promise<T> {
    return this.request<T>(endpoint, {
      ...options,
      method: "PUT",
      body: body ? JSON.stringify(body) : undefined,
    });
  }

  delete<T>(endpoint: string, options?: RequestInit): Promise<T> {
    return this.request<T>(endpoint, { ...options, method: "DELETE" });
  }
}

export const apiClient = new ApiClient();
