export type ApiError = {
  code: string;
  message: string;
  request_id: string;
  fields?: Record<string, string>;
  current?: PageDetail;
};

export type User = { id: string; email: string };
export type Workspace = { id: string; name: string };

export type Folder = {
  id: string;
  name: string;
  parent_id: string | null;
  deleted_at: string | null;
};

export type PageSummary = {
  id: string;
  title: string;
  folder_id: string | null;
  parent_page_id: string | null;
  version: number;
};

export type PageBlock = {
  id: string;
  position: number;
  block_type: string;
  content: Record<string, unknown>;
};

export type PageDetail = {
  id: string;
  title: string;
  folder_id: string | null;
  parent_page_id: string | null;
  version: number;
  content: Record<string, unknown>;
  plain_text: string;
  deleted_at: string | null;
  blocks: PageBlock[];
  backlinks: { page_id: string; title: string }[];
  placements: string[];
};

export type WorkspaceTree = {
  folders: Folder[];
  pages: PageSummary[];
  placements: { page_id: string; folder_id: string }[];
};

export type PageVersion = {
  id: string;
  version: number;
  title: string;
  created_at: string;
};

export type SearchResult = {
  query: string;
  hits: { page_id: string; title: string; snippet: string }[];
};

export type Trash = { folders: Folder[]; pages: PageSummary[] };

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
    return { code: "http_error", message: "", request_id: "" };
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

async function mutate<T>(
  path: string,
  body?: unknown,
  method = "POST",
): Promise<T> {
  const csrf = (await ensureCsrf()) || readCookie("atlas_csrf");
  const response = await fetch(path, {
    method,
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

async function readJson<T>(path: string): Promise<T> {
  const response = await fetch(path, { credentials: "include" });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as T;
}

export function getTree(): Promise<WorkspaceTree> {
  return readJson<WorkspaceTree>("/api/v1/workspace/tree");
}

export function getPage(id: string): Promise<PageDetail> {
  return readJson<PageDetail>(`/api/v1/pages/${id}`);
}

export function getVersions(id: string): Promise<PageVersion[]> {
  return readJson<PageVersion[]>(`/api/v1/pages/${id}/versions`);
}

export function getTrash(): Promise<Trash> {
  return readJson<Trash>("/api/v1/trash");
}

export function searchPages(query: string): Promise<SearchResult> {
  return readJson<SearchResult>(
    `/api/v1/search?q=${encodeURIComponent(query)}`,
  );
}

export function createFolder(
  name: string,
  parentId: string | null,
): Promise<Folder> {
  return mutate<Folder>("/api/v1/folders", { name, parent_id: parentId });
}

export function renameFolder(id: string, name: string): Promise<Folder> {
  return mutate<Folder>(`/api/v1/folders/${id}`, { name }, "PATCH");
}

export function moveFolder(
  id: string,
  parentId: string | null,
): Promise<Folder> {
  return mutate<Folder>(
    `/api/v1/folders/${id}`,
    { parent_id: parentId },
    "PATCH",
  );
}

export function trashFolder(id: string): Promise<Folder> {
  return mutate<Folder>(`/api/v1/folders/${id}`, undefined, "DELETE");
}

export function restoreFolder(id: string): Promise<Folder> {
  return mutate<Folder>(`/api/v1/folders/${id}/restore`);
}

export function createPage(
  title: string,
  folderId: string | null,
  parentPageId: string | null = null,
): Promise<PageDetail> {
  return mutate<PageDetail>("/api/v1/pages", {
    title,
    folder_id: folderId,
    parent_page_id: parentPageId,
  });
}

export function savePage(
  id: string,
  body: {
    base_version: number;
    idempotency_key: string;
    title: string;
    content: Record<string, unknown>;
  },
): Promise<PageDetail> {
  return mutate<PageDetail>(`/api/v1/pages/${id}`, body, "PUT");
}

export function movePage(
  id: string,
  folderId: string | null,
): Promise<PageDetail> {
  return mutate<PageDetail>(
    `/api/v1/pages/${id}`,
    { folder_id: folderId },
    "PATCH",
  );
}

export function trashPage(id: string): Promise<PageSummary> {
  return mutate<PageSummary>(`/api/v1/pages/${id}`, undefined, "DELETE");
}

export function restorePage(id: string): Promise<PageDetail> {
  return mutate<PageDetail>(`/api/v1/pages/${id}/restore`);
}

export function restoreVersion(
  pageId: string,
  versionId: string,
  baseVersion: number,
): Promise<PageDetail> {
  return mutate<PageDetail>(
    `/api/v1/pages/${pageId}/versions/${versionId}/restore`,
    { base_version: baseVersion },
  );
}

export function undoPage(
  pageId: string,
  baseVersion: number,
): Promise<PageDetail> {
  return mutate<PageDetail>(`/api/v1/pages/${pageId}/undo`, {
    base_version: baseVersion,
  });
}

export type AiSettings = {
  provider: string;
  consent_granted: boolean;
  key_configured: boolean;
  key_last4: string | null;
  monthly_cap_micros: number | null;
  recipient: string;
  sent_fields: string[];
};

export type AiUsage = {
  entries: {
    id: string;
    request_id: string;
    provider: string;
    model: string;
    input_tokens: number;
    output_tokens: number;
    cost_micros: number | null;
    price_table_version: string;
  }[];
};

export type AiProposal = {
  id: string;
  page_id: string;
  request_id: string;
  status: string;
  base_version: number;
  accepted_version: number | null;
  base_title: string;
  base_text: string;
  proposed_title: string;
  proposed_text: string;
  diff_text: string;
  model: string;
};

export type AiRequest = {
  id: string;
  status: string;
  error_code: string | null;
  model: string;
  input_tokens: number | null;
  output_tokens: number | null;
  proposal: AiProposal | null;
};

export async function getAiSettings(): Promise<AiSettings> {
  const response = await fetch("/api/v1/ai/settings", {
    credentials: "include",
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as AiSettings;
}

export function saveAiSettings(body: {
  consent_granted?: boolean;
  api_key?: string;
  clear_key?: boolean;
  monthly_cap_micros?: number | null;
}): Promise<AiSettings> {
  return mutate<AiSettings>("/api/v1/ai/settings", body, "PUT");
}

export async function getAiUsage(): Promise<AiUsage> {
  const response = await fetch("/api/v1/ai/usage", { credentials: "include" });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as AiUsage;
}

export function startAiProposal(
  pageId: string,
  instruction: string,
): Promise<{ id: string; status: string }> {
  return mutate<{ id: string; status: string }>("/api/v1/ai/proposals", {
    page_id: pageId,
    instruction,
  });
}

export async function getAiRequest(requestId: string): Promise<AiRequest> {
  const response = await fetch(`/api/v1/ai/requests/${requestId}`, {
    credentials: "include",
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as AiRequest;
}

export function cancelAiRequest(
  requestId: string,
): Promise<{ id: string; status: string }> {
  return mutate<{ id: string; status: string }>(
    `/api/v1/ai/requests/${requestId}/cancel`,
  );
}

export function listAiProposals(
  pageId: string,
): Promise<{ proposals: AiProposal[] }> {
  return readJson<{ proposals: AiProposal[] }>(
    `/api/v1/ai/proposals?page_id=${encodeURIComponent(pageId)}`,
  );
}

export function acceptAiProposal(
  proposalId: string,
): Promise<{ proposal: AiProposal; page: PageDetail }> {
  return mutate<{ proposal: AiProposal; page: PageDetail }>(
    `/api/v1/ai/proposals/${proposalId}/accept`,
  );
}

export function rejectAiProposal(proposalId: string): Promise<AiProposal> {
  return mutate<AiProposal>(`/api/v1/ai/proposals/${proposalId}/reject`);
}

export function undoAiProposal(
  proposalId: string,
): Promise<{ proposal: AiProposal; page: PageDetail }> {
  return mutate<{ proposal: AiProposal; page: PageDetail }>(
    `/api/v1/ai/proposals/${proposalId}/undo`,
  );
}

export function placePage(
  pageId: string,
  folderId: string,
): Promise<PageDetail> {
  return mutate<PageDetail>(`/api/v1/pages/${pageId}/placements`, {
    folder_id: folderId,
  });
}

export type DocumentItem = {
  id: string;
  filename: string;
  mime_type: string;
  size_bytes: number;
  sha256: string;
  status: string;
  document_version: number;
  page_count: number | null;
  status_detail: string | null;
  created_at: string;
  updated_at: string;
};

export type DocumentDetail = DocumentItem & {
  extracted_text: string | null;
};

export function listDocuments(): Promise<DocumentItem[]> {
  return readJson<DocumentItem[]>("/api/v1/documents");
}

export function getDocument(id: string): Promise<DocumentDetail> {
  return readJson<DocumentDetail>(`/api/v1/documents/${id}`);
}

export async function uploadDocument(file: File): Promise<DocumentItem> {
  const csrf = (await ensureCsrf()) || readCookie("atlas_csrf");
  const form = new FormData();
  form.append("file", file);
  const response = await fetch("/api/v1/documents", {
    method: "POST",
    credentials: "include",
    headers: { "X-CSRF-Token": csrf ?? "" },
    body: form,
  });
  if (!response.ok) {
    throw await parseError(response);
  }
  return (await response.json()) as DocumentItem;
}

export function deleteDocument(id: string): Promise<DocumentItem> {
  return mutate<DocumentItem>(`/api/v1/documents/${id}`, undefined, "DELETE");
}

export function reindexDocument(id: string): Promise<DocumentItem> {
  return mutate<DocumentItem>(
    `/api/v1/documents/${id}/reindex`,
    undefined,
    "POST",
  );
}

export function documentDownloadUrl(id: string): string {
  return `/api/v1/documents/${id}/download`;
}
