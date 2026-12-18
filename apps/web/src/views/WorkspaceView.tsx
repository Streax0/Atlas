import { FormEvent, useEffect, useState } from "react";
import {
  ApiError,
  Workspace,
  getCurrentWorkspace,
  renameWorkspace,
} from "../api";
import { Banner } from "../components/Banner";
import { Field } from "../components/Field";
import { t } from "../i18n";

type WorkspaceViewProps = {
  email: string;
  offline: boolean;
  onLogout: () => Promise<void>;
  onDenied: () => void;
};

export function WorkspaceView({
  email,
  offline,
  onLogout,
  onDenied,
}: WorkspaceViewProps) {
  const [workspace, setWorkspace] = useState<Workspace | null>(null);
  const [name, setName] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    getCurrentWorkspace()
      .then((value) => {
        if (!cancelled) {
          setWorkspace(value);
          setName(value.name);
          setError(null);
        }
      })
      .catch((err: ApiError) => {
        if (cancelled) {
          return;
        }
        if (err.code === "unauthenticated") {
          onDenied();
          return;
        }
        setError(err.message || t("state.error"));
      })
      .finally(() => {
        if (!cancelled) {
          setLoading(false);
        }
      });
    return () => {
      cancelled = true;
    };
  }, [onDenied]);

  async function handleRename(event: FormEvent) {
    event.preventDefault();
    if (!workspace) {
      return;
    }
    setProcessing(true);
    setSuccess(null);
    setError(null);
    try {
      const updated = await renameWorkspace(workspace.id, name.trim());
      setWorkspace(updated);
      setSuccess(t("workspace.saved"));
    } catch (err) {
      const apiError = err as ApiError;
      if (apiError.code === "unauthenticated") {
        onDenied();
        return;
      }
      setError(apiError.message || t("state.error"));
    } finally {
      setProcessing(false);
    }
  }

  return (
    <div className="shell">
      <header className="shell-header">
        <p className="brand">{t("app.name")}</p>
        <p className="who">{email}</p>
        <button type="button" onClick={() => void onLogout()}>
          {t("nav.logout")}
        </button>
      </header>
      <main id="main" className="shell-main">
        <h1>{workspace?.name ?? t("workspace.title")}</h1>
        {offline ? <Banner tone="offline">{t("state.offline")}</Banner> : null}
        {loading ? <Banner tone="info">{t("state.loading")}</Banner> : null}
        {error ? <Banner tone="error">{error}</Banner> : null}
        {success ? <Banner tone="success">{success}</Banner> : null}
        {processing ? (
          <Banner tone="info">{t("state.processing")}</Banner>
        ) : null}
        {!loading && workspace ? (
          <>
            <p className="empty">{t("workspace.empty")}</p>
            <form onSubmit={handleRename}>
              <Field
                id="workspace-name"
                label={t("workspace.rename")}
                value={name}
                error={name.trim() ? undefined : t("validation.workspaceName")}
                onChange={setName}
              />
              <button
                type="submit"
                disabled={processing || offline || !name.trim()}
              >
                {t("workspace.save")}
              </button>
            </form>
          </>
        ) : null}
      </main>
    </div>
  );
}
