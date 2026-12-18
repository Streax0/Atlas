export type ApiError = {
  code: string;
  message: string;
  request_id: string;
  fields?: Record<string, string>;
};

export type User = { id: string; email: string };
export type Workspace = { id: string; name: string };

function readCookie(name: string): string | null {
  const parts = document.cookie.split(";").map((part) => part.trim());
  for (const part of parts) {
    if (part.startsWith(`${name}=`)) {
      return decodeURIComponent(part.slice(name.length + 1));
    }
  }
  return null;
}

async function parseError(response: Response): Promise<ApiError> {
  try {
    return (await response.json()) as ApiError;
  } catch {
    return { code: "http_error", message: "request_failed", request_id: "" };
  }
}

export async function ensureCsrf(): Promise<string> {
  const response = await fetch("/api/v1/auth/csrf", { credentials: "include" });
  if (!response.ok) {
    throw await parseError(response);
  }
  const body = (await response.json()) as { csrf_token: string };
  return body.csrf_token;
}

async function mutate<T>(path: string, body?: unknown): Promise<T> {
  const csrf = (await ensureCsrf()) || readCookie("atlas_csrf");
  const response = await fetch(path, {
    method: "POST",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      "X-CSRF-Token": csrf ?? "",
    },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  if (response.status === 204) {
    return undefined as T;
  }
  return (await response.json()) as T;
}

export async function getMe(): Promise<User | null> {
  const response = await fetch("/api/v1/auth/me", { credentials: "include" });
  if (response.status === 401) {
    return null;
  }
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as User;
}

export function register(email: string, password: string): Promise<User> {
  return mutate<User>("/api/v1/auth/register", { email, password });
}

export function login(email: string, password: string): Promise<User> {
  return mutate<User>("/api/v1/auth/login", { email, password });
}

export function logout(): Promise<void> {
  return mutate<void>("/api/v1/auth/logout");
}

export async function getCurrentWorkspace(): Promise<Workspace> {
  const response = await fetch("/api/v1/workspaces/current", {
    credentials: "include",
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as Workspace;
}

export async function renameWorkspace(
  id: string,
  name: string,
): Promise<Workspace> {
  const csrf = (await ensureCsrf()) || readCookie("atlas_csrf");
  const response = await fetch(`/api/v1/workspaces/${id}`, {
    method: "PATCH",
    credentials: "include",
    headers: {
      "Content-Type": "application/json",
      "X-CSRF-Token": csrf ?? "",
    },
    body: JSON.stringify({ name }),
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as Workspace;
}
