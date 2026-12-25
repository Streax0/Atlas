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
import { ThemeSwitch } from "../components/ThemeSwitch";
import { t } from "../i18n";
import { AiSettings } from "./AiSettings";
import { DocumentsPanel } from "./DocumentsPanel";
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
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [composer, setComposer] = useState<"folder" | "page" | null>(null);
  const [renaming, setRenaming] = useState(false);
  const [menuId, setMenuId] = useState<string | null>(null);
  const [folderRename, setFolderRename] = useState<{
    id: string;
    name: string;
  } | null>(null);
  const [showAi, setShowAi] = useState(false);
  const [showDocs, setShowDocs] = useState(false);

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

  useEffect(() => {
    if (!tree || selectedPage) return;
    const pageId = new URLSearchParams(window.location.search).get("page");
    if (pageId && tree.pages.some((page) => page.id === pageId)) {
      setSelectedPage(pageId);
    } else if (pageId) {
      rememberPage(null);
    }
  }, [tree, selectedPage]);

  async function handleRename(event: FormEvent) {
    event.preventDefault();
    if (!workspace || !name.trim()) return;
    setSuccess(null);
    try {
      const updated = await renameWorkspace(workspace.id, name.trim());
      setWorkspace(updated);
      setRenaming(false);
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
      setComposer(null);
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
      setComposer(null);
      openPage(page.id);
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

  function rememberPage(pageId: string | null) {
    const url = new URL(window.location.href);
    if (pageId) url.searchParams.set("page", pageId);
    else url.searchParams.delete("page");
    window.history.replaceState(null, "", url);
  }

  function openPage(pageId: string) {
    setShowAi(false);
    setShowDocs(false);
    setSelectedPage(pageId);
    setSidebarOpen(false);
    setMenuId(null);
    rememberPage(pageId);
  }

  function renderFolders(parentId: string | null, folders: Folder[]) {
    return folders
      .filter((folder) => folder.parent_id === parentId)
      .map((folder) => (
        <li key={folder.id}>
          <div className="tree-row">
            <span className="tree-name">
              <span className="tree-mark" aria-hidden="true">
                ▾
              </span>
              {folder.name}
            </span>
            <button
              type="button"
              className="row-action icon-button"
              aria-expanded={menuId === folder.id}
              aria-label={`${t("workspace.folderActions")} ${folder.name}`}
              onClick={() =>
                setMenuId((current) =>
                  current === folder.id ? null : folder.id,
                )
              }
            >
              ···
            </button>
          </div>
          {menuId === folder.id ? (
            <div className="row-menu">
              <button
                type="button"
                className="quiet"
                onClick={() => {
                  setFolderRename({ id: folder.id, name: folder.name });
                  setMenuId(null);
                }}
              >
                {t("workspace.renameFolder")}
              </button>
              <button
                type="button"
                className="quiet"
                onClick={() => {
                  void trashFolder(folder.id)
                    .then(reload)
                    .catch((err: ApiError) => handleError(err));
                  setMenuId(null);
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
            </div>
          ) : null}
          {folderRename?.id === folder.id ? (
            <form
              className="row-menu"
              onSubmit={(event) => {
                event.preventDefault();
                if (!folderRename.name.trim()) return;
                void renameFolder(folder.id, folderRename.name.trim())
                  .then(() => {
                    setFolderRename(null);
                    return reload();
                  })
                  .catch((err: ApiError) => handleError(err));
              }}
            >
              <label htmlFor={`rename-${folder.id}`}>
                {t("workspace.renameFolder")}
              </label>
              <input
                id={`rename-${folder.id}`}
                value={folderRename.name}
                onChange={(event) =>
                  setFolderRename({ id: folder.id, name: event.target.value })
                }
              />
              <button type="submit" disabled={!folderRename.name.trim()}>
                {t("workspace.saveFolderName")}
              </button>
              <button
                type="button"
                className="quiet"
                onClick={() => setFolderRename(null)}
              >
                {t("workspace.cancel")}
              </button>
            </form>
          ) : null}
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
      .filter((page) => {
        if (parentId !== null) return page.parent_page_id === parentId;
        if (!page.parent_page_id) return true;
        return !tree?.pages.some((item) => item.id === page.parent_page_id);
      })
      .map((page) => (
        <li key={`${folderId ?? "root"}-${page.id}`}>
          <div className="tree-row">
            <button
              type="button"
              className={
                selectedPage === page.id ? "tree-page current" : "tree-page"
              }
              onClick={() => openPage(page.id)}
            >
              {page.title}
            </button>
            <button
              type="button"
              className="row-action icon-button"
              aria-expanded={menuId === page.id}
              aria-label={`${t("workspace.pageActions")} ${page.title}`}
              onClick={() =>
                setMenuId((current) => (current === page.id ? null : page.id))
              }
            >
              ···
            </button>
          </div>
          {menuId === page.id ? (
            <div className="row-menu">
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
                className="quiet"
                onClick={() => {
                  void trashPage(page.id)
                    .then(() => {
                      if (selectedPage === page.id) {
                        setSelectedPage(null);
                        rememberPage(null);
                      }
                      setMenuId(null);
                      return reload();
                    })
                    .catch((err: ApiError) => handleError(err));
                }}
              >
                {t("workspace.trashPage")}
              </button>
            </div>
          ) : null}
          <ul>{renderPages(folderId, page.id)}</ul>
        </li>
      ));
  }

  const empty =
    tree !== null && tree.folders.length === 0 && tree.pages.length === 0;

  return (
    <div className={sidebarOpen ? "shell sidebar-open" : "shell"}>
      <header className="shell-header">
        <button
          type="button"
          className="quiet sidebar-toggle"
          aria-expanded={sidebarOpen}
          aria-controls="workspace-sidebar"
          onClick={() => setSidebarOpen((value) => !value)}
        >
          {sidebarOpen ? t("workspace.hidePages") : t("workspace.showPages")}
        </button>
        <p className="brand">{t("app.name")}</p>
        <ThemeSwitch />
      </header>
      <aside
        id="workspace-sidebar"
        className="sidebar"
        aria-label={t("workspace.tree")}
      >
        <div className="sidebar-head">
          {renaming ? (
            <form onSubmit={handleRename}>
              <Field
                id="workspace-name"
                label={t("workspace.rename")}
                value={name}
                error={name.trim() ? undefined : t("validation.workspaceName")}
                onChange={setName}
              />
              <button type="submit" disabled={offline || !name.trim()}>
                {t("workspace.save")}
              </button>
              <button
                type="button"
                className="quiet"
                onClick={() => {
                  setName(workspace?.name ?? name);
                  setRenaming(false);
                }}
              >
                {t("workspace.cancel")}
              </button>
            </form>
          ) : (
            <h1 className="workspace-heading">
              <button
                type="button"
                className="workspace-name"
                onClick={() => setRenaming(true)}
              >
                {workspace?.name ?? t("workspace.title")}
              </button>
            </h1>
          )}
        </div>
        <form className="sidebar-search" onSubmit={runSearch}>
          <Field
            id="search-query"
            label={t("search.label")}
            value={query}
            onChange={setQuery}
          />
          <button type="submit" className="sr-only">
            {t("search.submit")}
          </button>
        </form>
        {searchError ? <Banner tone="error">{searchError}</Banner> : null}
        {search && search.hits.length === 0 ? (
          <p className="empty">{t("search.noHits")}</p>
        ) : null}
        {search && search.hits.length > 0 ? (
          <ul className="search-hits">
            {search.hits.map((hit) => (
              <li key={hit.page_id}>
                <button
                  type="button"
                  className="tree-page"
                  onClick={() => openPage(hit.page_id)}
                >
                  {hit.title}
                </button>
                <span>{hit.snippet}</span>
              </li>
            ))}
          </ul>
        ) : null}
        <div className="sidebar-create">
          <button
            type="button"
            className="quiet"
            onClick={() =>
              setComposer((value) => (value === "page" ? null : "page"))
            }
          >
            {t("workspace.newPage")}
          </button>
          <button
            type="button"
            className="quiet"
            onClick={() =>
              setComposer((value) => (value === "folder" ? null : "folder"))
            }
          >
            {t("workspace.newFolder")}
          </button>
        </div>
        {composer === "folder" ? (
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
            <label htmlFor="folder-parent">{t("workspace.parentFolder")}</label>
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
        ) : null}
        {composer === "page" ? (
          <form onSubmit={handleCreatePage}>
            <Field
              id="page-title-new"
              label={t("workspace.pageTitle")}
              value={pageTitle}
              onChange={setPageTitle}
            />
            <label htmlFor="page-parent-folder">
              {t("workspace.parentFolder")}
            </label>
            <select
              id="page-parent-folder"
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
        ) : null}
        <nav aria-label={t("workspace.tree")}>
          {empty ? <p className="empty">{t("workspace.empty")}</p> : null}
          <ul className="tree">
            {renderPages(null)}
            {renderFolders(null, tree?.folders ?? [])}
          </ul>
        </nav>
        <button
          type="button"
          className="quiet"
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
                    className="quiet"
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
                    className="quiet"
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
        <div className="sidebar-foot">
          <p className="who">{email}</p>
          <button
            type="button"
            className="quiet"
            onClick={() => {
              setShowDocs(true);
              setShowAi(false);
              setSearch(null);
              setSearchError(null);
              setShowTrash(false);
              setSidebarOpen(false);
            }}
          >
            {t("docs.open")}
          </button>
          <button
            type="button"
            className="quiet"
            onClick={() => {
              setShowAi(true);
              setShowDocs(false);
              setSearch(null);
              setSearchError(null);
              setShowTrash(false);
              setSidebarOpen(false);
            }}
          >
            {t("ai.open")}
          </button>
          <ThemeSwitch />
          <button
            type="button"
            className="quiet"
            onClick={() => void onLogout()}
          >
            {t("nav.logout")}
          </button>
        </div>
      </aside>
      <main id="main" className="workspace-main">
        {offline ? <Banner tone="offline">{t("state.offline")}</Banner> : null}
        {loading ? <Banner tone="info">{t("state.loading")}</Banner> : null}
        {error ? <Banner tone="error">{error}</Banner> : null}
        {success ? <Banner tone="success">{success}</Banner> : null}
        {!loading && workspace && showAi ? (
          <AiSettings
            offline={offline}
            onDenied={onDenied}
            onClose={() => setShowAi(false)}
          />
        ) : null}
        {!loading && workspace && showDocs ? (
          <DocumentsPanel
            offline={offline}
            onDenied={onDenied}
            onClose={() => setShowDocs(false)}
          />
        ) : null}
        {!loading && workspace && !showAi && !showDocs ? (
          selectedPage && tree ? (
            <PageEditor
              pageId={selectedPage}
              pages={tree.pages}
              offline={offline}
              onDenied={onDenied}
              onSaved={() => {
                void reload().catch((err: ApiError) => handleError(err));
              }}
              onOpenPage={openPage}
            />
          ) : (
            <p className="empty pick">{t("workspace.pickPage")}</p>
          )
        ) : null}
      </main>
    </div>
  );
}
