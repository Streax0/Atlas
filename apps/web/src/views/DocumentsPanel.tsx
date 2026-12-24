import { FormEvent, useCallback, useEffect, useRef, useState } from "react";
import {
  ApiError,
  DocumentItem,
  deleteDocument,
  documentDownloadUrl,
  listDocuments,
  reindexDocument,
  uploadDocument,
} from "../api";
import { Banner } from "../components/Banner";
import { t } from "../i18n";
import { pl } from "../locales/pl";

type DocumentsPanelProps = {
  offline: boolean;
  onDenied: () => void;
  onClose: () => void;
};

const ACTIVE_STATUSES = new Set([
  "quarantined",
  "queued",
  "parsing",
  "ocr",
  "failed_retryable",
]);

const REINDEXABLE_STATUSES = new Set([
  "indexed",
  "needs_review",
  "failed_permanent",
]);

function formatSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function statusLabel(status: string): string {
  const key = `docs.status.${status}`;
  return key in pl ? pl[key as keyof typeof pl] : status;
}

export function DocumentsPanel({
  offline,
  onDenied,
  onClose,
}: DocumentsPanelProps) {
  const [documents, setDocuments] = useState<DocumentItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const fileRef = useRef<HTMLInputElement | null>(null);

  const handleError = useCallback(
    (err: ApiError) => {
      if (err.code === "unauthenticated") {
        onDenied();
        return;
      }
      setError(err.message || t("state.error"));
    },
    [onDenied],
  );

  const reload = useCallback(async () => {
    setDocuments(await listDocuments());
  }, []);

  useEffect(() => {
    reload().catch((err: ApiError) => handleError(err));
  }, [handleError, reload]);

  const hasActive = (documents ?? []).some((doc) =>
    ACTIVE_STATUSES.has(doc.status),
  );
  useEffect(() => {
    if (!hasActive) return;
    const timer = window.setInterval(() => {
      reload().catch(() => undefined);
    }, 5000);
    return () => window.clearInterval(timer);
  }, [hasActive, reload]);

  async function handleUpload(event: FormEvent) {
    event.preventDefault();
    const file = fileRef.current?.files?.[0];
    if (!file) return;
    setBusy(true);
    setError(null);
    try {
      await uploadDocument(file);
      if (fileRef.current) fileRef.current.value = "";
      await reload();
    } catch (err) {
      handleError(err as ApiError);
    } finally {
      setBusy(false);
    }
  }

  async function handleDelete(document: DocumentItem) {
    if (!window.confirm(t("docs.confirmDelete"))) return;
    setError(null);
    try {
      await deleteDocument(document.id);
      await reload();
    } catch (err) {
      handleError(err as ApiError);
    }
  }

  async function handleReindex(document: DocumentItem) {
    setError(null);
    try {
      await reindexDocument(document.id);
      await reload();
    } catch (err) {
      handleError(err as ApiError);
    }
  }

  return (
    <section className="documents" aria-labelledby="documents-title">
      <div className="documents-head">
        <h2 id="documents-title">{t("docs.title")}</h2>
        <button type="button" className="quiet" onClick={onClose}>
          {t("docs.close")}
        </button>
      </div>
      {offline ? <Banner tone="offline">{t("state.offline")}</Banner> : null}
      {error ? <Banner tone="error">{error}</Banner> : null}
      <form className="documents-upload" onSubmit={handleUpload}>
        <label htmlFor="document-file">{t("docs.upload")}</label>
        <input
          id="document-file"
          ref={fileRef}
          type="file"
          accept=".pdf,.docx,.txt,.md,.markdown"
          disabled={offline || busy}
        />
        <p className="hint">{t("docs.uploadHint")}</p>
        <button type="submit" disabled={offline || busy}>
          {busy ? t("state.processing") : t("docs.uploadSubmit")}
        </button>
      </form>
      {documents === null ? (
        <p role="status">{t("state.loading")}</p>
      ) : documents.length === 0 ? (
        <p className="empty">{t("docs.empty")}</p>
      ) : (
        <ul className="document-list">
          {documents.map((document) => (
            <li key={document.id} className="document-row">
              <div className="document-main">
                <span className="document-name">{document.filename}</span>
                <span className="document-meta">
                  {formatSize(document.size_bytes)}
                  {document.page_count !== null
                    ? ` · ${document.page_count} s.`
                    : ""}
                </span>
              </div>
              <span
                className={`status status-${document.status}`}
                role="status"
              >
                {statusLabel(document.status)}
              </span>
              <span className="document-actions">
                <a href={documentDownloadUrl(document.id)}>
                  {t("docs.download")}
                </a>
                {REINDEXABLE_STATUSES.has(document.status) ? (
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => void handleReindex(document)}
                  >
                    {t("docs.reindex")}
                  </button>
                ) : null}
                <button
                  type="button"
                  className="quiet"
                  onClick={() => void handleDelete(document)}
                >
                  {t("docs.delete")}
                </button>
              </span>
            </li>
          ))}
        </ul>
      )}
    </section>
  );
}
