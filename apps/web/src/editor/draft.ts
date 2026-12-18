export type PageDraft = {
  title: string;
  content: Record<string, unknown>;
  baseVersion: number;
  idempotencyKey: string;
};

function key(pageId: string): string {
  return `atlas-draft:${pageId}`;
}

export function readDraft(pageId: string): PageDraft | null {
  const raw = localStorage.getItem(key(pageId));
  if (!raw) {
    return null;
  }
  try {
    const parsed = JSON.parse(raw) as PageDraft;
    if (
      typeof parsed.title !== "string" ||
      typeof parsed.baseVersion !== "number" ||
      typeof parsed.idempotencyKey !== "string" ||
      typeof parsed.content !== "object" ||
      parsed.content === null
    ) {
      return null;
    }
    return parsed;
  } catch {
    return null;
  }
}

export function writeDraft(pageId: string, draft: PageDraft): void {
  localStorage.setItem(key(pageId), JSON.stringify(draft));
}

export function clearDraft(pageId: string): void {
  localStorage.removeItem(key(pageId));
}

export function newIdempotencyKey(): string {
  return crypto.randomUUID();
}
