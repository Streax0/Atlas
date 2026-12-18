import { FormEvent, useCallback, useEffect, useState } from "react";
import {
  ApiError,
  Folder,
  PageSummary,
  SearchResult,
  Trash,
  Workspace,
  WorkspaceTree,
  createFolder,
  createPage,
  getCurrentWorkspace,
  getTrash,
  getTree,
  moveFolder,
  movePage,
  placePage,
  renameFolder,
  renameWorkspace,
  restoreFolder,
  restorePage,
  searchPages,
  trashFolder,
  trashPage,
} from "../api";
import { Banner } from "../components/Banner";
import { Field } from "../components/Field";
import { t } from "../i18n";
import { PageEditor } from "./PageEditor";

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
  const [tree, setTree] = useState<WorkspaceTree | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [folderName, setFolderName] = useState("");
  const [pageTitle, setPageTitle] = useState("");
  const [parentFolder, setParentFolder] = useState("");
  const [parentPage, setParentPage] = useState("");
  const [selectedPage, setSelectedPage] = useState<string | null>(null);
  const [query, setQuery] = useState("");
  const [search, setSearch] = useState<SearchResult | null>(null);
  const [searchError, setSearchError] = useState<string | null>(null);
  const [trash, setTrash] = useState<Trash | null>(null);
  const [showTrash, setShowTrash] = useState(false);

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
    const [current, nextTree] = await Promise.all([
      getCurrentWorkspace(),
      getTree(),
    ]);
    setWorkspace(current);
    setName(current.name);
    setTree(nextTree);
  }, []);

  useEffect(() => {
    let cancelled = false;
    setLoading(true);
    reload()
      .then(() => {
        if (!cancelled) setError(null);
      })
      .catch((err: ApiError) => {
        if (!cancelled) handleError(err);
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [handleError, reload]);

  async function handleRename(event: FormEvent) {
    event.preventDefault();
    if (!workspace || !name.trim()) return;
    setSuccess(null);
    try {
      const updated = await renameWorkspace(workspace.id, name.trim());
      setWorkspace(updated);
      setSuccess(t("workspace.saved"));
    } catch (err) {
      handleError(err as ApiError);
    }
  }

  async function handleCreateFolder(event: FormEvent) {
    event.preventDefault();
    if (!folderName.trim()) return;
    try {
      await createFolder(folderName.trim(), parentFolder || null);
      setFolderName("");
      await reload();
    } catch (err) {
      handleError(err as ApiError);
    }
  }

  async function handleCreatePage(event: FormEvent) {
    event.preventDefault();
    if (!pageTitle.trim()) return;
    try {
      const page = await createPage(
        pageTitle.trim(),
        parentFolder || null,
        parentPage || null,
      );
      setParentPage("");
      setPageTitle("");
      setSelectedPage(page.id);
      await reload();
    } catch (err) {
      handleError(err as ApiError);
    }
  }

  async function runSearch(event: FormEvent) {
    event.preventDefault();
    setSearchError(null);
    if (!query.trim()) {
      setSearch(null);
      setSearchError(t("search.emptyQuery"));
      return;
    }
    try {
      setSearch(await searchPages(query.trim()));
    } catch (err) {
      const apiError = err as ApiError;
      if (apiError.code === "unauthenticated") {
        onDenied();
        return;
      }
      setSearchError(apiError.message || t("state.error"));
    }
  }

  function pagesInFolder(folderId: string | null): PageSummary[] {
    if (!tree) return [];
    const direct = tree.pages.filter((page) => page.folder_id === folderId);
    if (!folderId) return direct;
    const placed = tree.placements
      .filter((item) => item.folder_id === folderId)
      .map((item) => tree.pages.find((page) => page.id === item.page_id))
      .filter((page): page is PageSummary => Boolean(page));
    const seen = new Set(direct.map((page) => page.id));
    return [...direct, ...placed.filter((page) => !seen.has(page.id))];
  }

  function renderFolders(parentId: string | null, folders: Folder[]) {
    return folders
      .filter((folder) => folder.parent_id === parentId)
      .map((folder) => (
        <li key={folder.id}>
          <span>{folder.name}</span>
          <button
            type="button"
            onClick={() => {
              const next = window.prompt(
                t("workspace.renameFolder"),
                folder.name,
              );
              if (!next?.trim()) return;
              void renameFolder(folder.id, next.trim())
                .then(reload)
                .catch((err: ApiError) => handleError(err));
            }}
          >
            {t("workspace.renameFolder")}
          </button>
          <button
            type="button"
            onClick={() => {
              void trashFolder(folder.id)
                .then(reload)
                .catch((err: ApiError) => handleError(err));
            }}
          >
            {t("workspace.trashFolder")}
          </button>
          <label className="inline-label">
            {t("workspace.moveFolder")}
            <select
              aria-label={`${t("workspace.moveFolder")} ${folder.name}`}
              value={folder.parent_id ?? ""}
              onChange={(event) => {
                void moveFolder(folder.id, event.target.value || null)
                  .then(reload)
                  .catch((err: ApiError) => handleError(err));
              }}
            >
              <option value="">{t("workspace.root")}</option>
              {folders
                .filter((item) => item.id !== folder.id)
                .map((item) => (
                  <option key={item.id} value={item.id}>
                    {item.name}
                  </option>
                ))}
            </select>
          </label>
          <ul>{renderPages(folder.id)}</ul>
          <ul>{renderFolders(folder.id, folders)}</ul>
        </li>
      ));
  }

  function renderPages(
    folderId: string | null,
    parentId: string | null = null,
  ) {
    return pagesInFolder(folderId)
      .filter((page) => page.parent_page_id === parentId)
      .map((page) => (
        <li key={`${folderId ?? "root"}-${page.id}`}>
          <button type="button" onClick={() => setSelectedPage(page.id)}>
            {page.title}
          </button>
          <label className="inline-label">
            {t("workspace.movePage")}
            <select
              aria-label={`${t("workspace.movePage")} ${page.title}`}
              value={page.folder_id ?? ""}
              onChange={(event) => {
                void movePage(page.id, event.target.value || null)
                  .then(reload)
                  .catch((err: ApiError) => handleError(err));
              }}
            >
              <option value="">{t("workspace.root")}</option>
              {(tree?.folders ?? []).map((folder) => (
                <option key={folder.id} value={folder.id}>
                  {folder.name}
                </option>
              ))}
            </select>
          </label>
          <label className="inline-label">
            {t("workspace.placePage")}
            <select
              aria-label={`${t("workspace.placePage")} ${page.title}`}
              defaultValue=""
              onChange={(event) => {
                if (!event.target.value) return;
                void placePage(page.id, event.target.value)
                  .then(reload)
                  .catch((err: ApiError) => handleError(err));
              }}
            >
              <option value="">{t("workspace.chooseFolder")}</option>
              {(tree?.folders ?? []).map((folder) => (
                <option key={folder.id} value={folder.id}>
                  {folder.name}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            onClick={() => {
              void trashPage(page.id)
                .then(() => {
                  if (selectedPage === page.id) setSelectedPage(null);
                  return reload();
                })
                .catch((err: ApiError) => handleError(err));
            }}
          >
            {t("workspace.trashPage")}
          </button>
          <ul>{renderPages(folderId, page.id)}</ul>
        </li>
      ));
  }

  const empty =
    tree !== null && tree.folders.length === 0 && tree.pages.length === 0;

  return (
    <div className="shell">
      <header className="shell-header">
        <p className="brand">{t("app.name")}</p>
        <p className="who">{email}</p>
        <button type="button" onClick={() => void onLogout()}>
          {t("nav.logout")}
        </button>
      </header>
      <main id="main" className="workspace-main">
        <h1>{workspace?.name ?? t("workspace.title")}</h1>
        {offline ? <Banner tone="offline">{t("state.offline")}</Banner> : null}
        {loading ? <Banner tone="info">{t("state.loading")}</Banner> : null}
        {error ? <Banner tone="error">{error}</Banner> : null}
        {success ? <Banner tone="success">{success}</Banner> : null}
        {!loading && workspace ? (
          <div className="workspace-grid">
            <nav aria-label={t("workspace.tree")}>
              <form onSubmit={handleRename}>
                <Field
                  id="workspace-name"
                  label={t("workspace.rename")}
                  value={name}
                  error={
                    name.trim() ? undefined : t("validation.workspaceName")
                  }
                  onChange={setName}
                />
                <button type="submit" disabled={offline || !name.trim()}>
                  {t("workspace.save")}
                </button>
              </form>
              <form onSubmit={handleCreateFolder}>
                <Field
                  id="folder-name"
                  label={t("workspace.folderName")}
                  value={folderName}
                  error={
                    folderName && !folderName.trim()
                      ? t("validation.folderName")
                      : undefined
                  }
                  onChange={setFolderName}
                />
                <label htmlFor="folder-parent">
                  {t("workspace.parentFolder")}
                </label>
                <select
                  id="folder-parent"
                  value={parentFolder}
                  onChange={(event) => setParentFolder(event.target.value)}
                >
                  <option value="">{t("workspace.root")}</option>
                  {(tree?.folders ?? []).map((folder) => (
                    <option key={folder.id} value={folder.id}>
                      {folder.name}
                    </option>
                  ))}
                </select>
                <button type="submit" disabled={offline || !folderName.trim()}>
                  {t("workspace.addFolder")}
                </button>
              </form>
              <form onSubmit={handleCreatePage}>
                <Field
                  id="page-title-new"
                  label={t("workspace.pageTitle")}
                  value={pageTitle}
                  onChange={setPageTitle}
                />
                <label htmlFor="page-parent">{t("workspace.parentPage")}</label>
                <select
                  id="page-parent"
                  value={parentPage}
                  onChange={(event) => setParentPage(event.target.value)}
                >
                  <option value="">{t("workspace.noParentPage")}</option>
                  {(tree?.pages ?? []).map((page) => (
                    <option key={page.id} value={page.id}>
                      {page.title}
                    </option>
                  ))}
                </select>
                <button type="submit" disabled={offline || !pageTitle.trim()}>
                  {t("workspace.addPage")}
                </button>
              </form>
              {empty ? <p className="empty">{t("workspace.empty")}</p> : null}
              <ul className="tree">
                {renderPages(null)}
                {renderFolders(null, tree?.folders ?? [])}
              </ul>
              <form onSubmit={runSearch}>
                <Field
                  id="search-query"
                  label={t("search.label")}
                  value={query}
                  onChange={setQuery}
                />
                <button type="submit">{t("search.submit")}</button>
              </form>
              {searchError ? <Banner tone="error">{searchError}</Banner> : null}
              {search && search.hits.length === 0 ? (
                <p className="empty">{t("search.noHits")}</p>
              ) : null}
              {search && search.hits.length > 0 ? (
                <ul>
                  {search.hits.map((hit) => (
                    <li key={hit.page_id}>
                      <button
                        type="button"
                        onClick={() => setSelectedPage(hit.page_id)}
                      >
                        {hit.title}
                      </button>
                      <span>{hit.snippet}</span>
                    </li>
                  ))}
                </ul>
              ) : null}
              <button
                type="button"
                onClick={() => {
                  setShowTrash((value) => !value);
                  void getTrash()
                    .then(setTrash)
                    .catch((err: ApiError) => handleError(err));
                }}
              >
                {t("workspace.trash")}
              </button>
              {showTrash && trash ? (
                <section aria-labelledby="trash-title">
                  <h2 id="trash-title">{t("workspace.trash")}</h2>
                  {trash.folders.length === 0 && trash.pages.length === 0 ? (
                    <p className="empty">{t("workspace.trashEmpty")}</p>
                  ) : null}
                  <ul>
                    {trash.folders.map((folder) => (
                      <li key={folder.id}>
                        {folder.name}
                        <button
                          type="button"
                          onClick={() => {
                            void restoreFolder(folder.id)
                              .then(() => getTrash())
                              .then(setTrash)
                              .then(reload)
                              .catch((err: ApiError) => handleError(err));
                          }}
                        >
                          {t("workspace.restore")}
                        </button>
                      </li>
                    ))}
                    {trash.pages.map((page) => (
                      <li key={page.id}>
                        {page.title}
                        <button
                          type="button"
                          onClick={() => {
                            void restorePage(page.id)
                              .then(() => getTrash())
                              .then(setTrash)
                              .then(reload)
                              .catch((err: ApiError) => handleError(err));
                          }}
                        >
                          {t("workspace.restore")}
                        </button>
                      </li>
                    ))}
                  </ul>
                </section>
              ) : null}
            </nav>
            <div>
              {selectedPage && tree ? (
                <PageEditor
                  pageId={selectedPage}
                  pages={tree.pages}
                  offline={offline}
                  onDenied={onDenied}
                  onSaved={() => {
                    void reload().catch((err: ApiError) => handleError(err));
                  }}
                  onOpenPage={setSelectedPage}
                />
              ) : (
                <p className="empty">{t("workspace.pickPage")}</p>
              )}
            </div>
          </div>
        ) : null}
      </main>
    </div>
  );
}
