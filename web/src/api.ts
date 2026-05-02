const API = "http://localhost:8000";

export type Role = "guest" | "user" | "admin";

export type Me = {
  id: number;
  username: string;
  role: Role;
};

export type TokenPair = {
  access_token: string;
  refresh_token: string;
  token_type: string;
};

export type Asset = {
  id: number;
  name: string;
  owner: string;
  tags: string;
  description: string;
};

export type AssetFile = {
  id: number;
  asset_id: number;
  original_name: string;
  stored_name: string;
  content_type: string;
  size: number;
  owner: string;
};

export type WeatherData = {
  source: string;
  latitude: number;
  longitude: number;
  timezone: string;
  temperature: number | null;
  precipitation: number | null;
  wind_speed: number | null;
  units: Record<string, string>;
};

export function getAccessToken() {
  return localStorage.getItem("access_token") || "";
}

export function getRefreshToken() {
  return localStorage.getItem("refresh_token") || "";
}

export function setTokens(tokens: TokenPair) {
  localStorage.setItem("access_token", tokens.access_token);
  localStorage.setItem("refresh_token", tokens.refresh_token);
}

export function clearTokens() {
  localStorage.removeItem("access_token");
  localStorage.removeItem("refresh_token");
}

async function refreshTokens(): Promise<boolean> {
  const refreshToken = getRefreshToken();

  if (!refreshToken) return false;

  const res = await fetch(`${API}/auth/refresh`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      refresh_token: refreshToken,
    }),
  });

  if (!res.ok) {
    clearTokens();
    return false;
  }

  const data = await res.json();
  setTokens(data);
  return true;
}

export async function apiRequest(path: string, options: RequestInit = {}, retry = true) {
  const accessToken = getAccessToken();

  const headers: Record<string, string> = {
    ...(options.headers as Record<string, string> | undefined),
  };

  if (accessToken) {
    headers["Authorization"] = `Bearer ${accessToken}`;
  }

  const res = await fetch(`${API}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 401 && retry) {
    const refreshed = await refreshTokens();

    if (refreshed) {
      return apiRequest(path, options, false);
    }
  }

  return res;
}

export async function publicRequest(path: string) {
  return fetch(`${API}${path}`);
}

export async function login(username: string, password: string) {
  const res = await fetch(`${API}/auth/login`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ username, password }),
  });

  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }

  const data = await res.json();
  setTokens(data);
  return data as TokenPair;
}

export async function logout() {
  const refreshToken = getRefreshToken();

  if (refreshToken) {
    await fetch(`${API}/auth/logout`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        refresh_token: refreshToken,
      }),
    }).catch(() => {});
  }

  clearTokens();
}

export async function getMe(): Promise<Me> {
  const res = await apiRequest("/auth/me");

  if (!res.ok) {
    throw new Error(`${res.status} ${res.statusText}`);
  }

  return res.json();
}

export function buildAssetQuery(params: Record<string, string | number>) {
  const q = new URLSearchParams();

  Object.entries(params).forEach(([key, value]) => {
    if (value !== "" && value !== null && value !== undefined) {
      q.set(key, String(value));
    }
  });

  return q.toString();
}
