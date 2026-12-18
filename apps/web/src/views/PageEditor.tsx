import { EditorContent, useEditor } from "@tiptap/react";
import StarterKit from "@tiptap/starter-kit";
import { useEffect, useRef, useState } from "react";
import {
  ApiError,
  PageDetail,
  PageSummary,
  PageVersion,
  getPage,
  getVersions,
  restoreVersion,
  savePage,
  undoPage,
} from "../api";
import { Banner } from "../components/Banner";
import {
  clearDraft,
  newIdempotencyKey,
  readDraft,
  writeDraft,
} from "../editor/draft";
import { QuietBlockMath, QuietInlineMath } from "../editor/formulaNodes";
import { PageLink } from "../editor/pageLink";
import { t } from "../i18n";
import { AiProposalPanel } from "./AiProposalPanel";

type SaveState = "saved" | "saving" | "offline" | "conflict" | "error";
type MenuMode = "slash" | "plus" | "formula" | "link" | null;

type PageEditorProps = {
  pageId: string;
  pages: PageSummary[];
  offline: boolean;
  onDenied: () => void;
  onSaved: () => void;
  onOpenPage: (pageId: string) => void;
};

const COMMANDS = [
  { id: "text", label: "editor.blockText" },
  { id: "heading", label: "editor.blockHeading" },
  { id: "code", label: "editor.code" },
  { id: "formula", label: "editor.formula" },
  { id: "link", label: "editor.linkPage" },
] as const;

type CommandId = (typeof COMMANDS)[number]["id"];

function statusText(state: SaveState): string {
  if (state === "saving") return t("editor.saving");
  if (state === "offline") return t("editor.offline");
  if (state === "conflict") return t("editor.conflict");
  if (state === "error") return t("state.error");
  return t("editor.saved");
}

export function PageEditor({
  pageId,
  pages,
  offline,
  onDenied,
  onSaved,
  onOpenPage,
}: PageEditorProps) {
  const [page, setPage] = useState<PageDetail | null>(null);
  const [title, setTitle] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [saveState, setSaveState] = useState<SaveState>("saved");
  const [versions, setVersions] = useState<PageVersion[]>([]);
  const [linkTarget, setLinkTarget] = useState("");
  const [formula, setFormula] = useState("");
  const [conflict, setConflict] = useState<PageDetail | null>(null);
  const [menu, setMenu] = useState<MenuMode>(null);
  const [slashQuery, setSlashQuery] = useState("");
  const [slashIndex, setSlashIndex] = useState(0);
  const [hasSelection, setHasSelection] = useState(false);
  const [editorFocused, setEditorFocused] = useState(false);
  const [pageMenu, setPageMenu] = useState(false);
  const conflictRef = useRef<PageDetail | null>(null);
  const pageRef = useRef<PageDetail | null>(null);
  const titleRef = useRef("");
  const timer = useRef<number | null>(null);
  const saving = useRef(false);
  const dirty = useRef(false);
  const saveKey = useRef<string | null>(null);
  const applying = useRef(false);
  const loadedPageId = useRef<string | null>(null);
  const baseVersion = useRef(1);
  const menuRef = useRef<MenuMode>(null);
  const slashIndexRef = useRef(0);
  const slashRange = useRef<{ from: number; to: number } | null>(null);
  const onOpenPageRef = useRef(onOpenPage);
  onOpenPageRef.current = onOpenPage;

  const visibleCommands = COMMANDS.filter((item) =>
    t(item.label).toLowerCase().includes(slashQuery.toLowerCase()),
  );

  const editor = useEditor({
    extensions: [
      StarterKit.configure({ link: false }),
      QuietBlockMath,
      QuietInlineMath,
      PageLink,
    ],
    content: { type: "doc", content: [{ type: "paragraph" }] },
    immediatelyRender: false,
    editorProps: {
      attributes: {
        class: "editor-surface",
        role: "textbox",
        "aria-multiline": "true",
        "aria-label": t("editor.body"),
      },
      handleKeyDown: (_view, event) => {
        if (menuRef.current !== "slash" && menuRef.current !== "plus") {
          if (event.key === "Enter") {
            const selection = _view.state.selection;
            const after = selection.$from.nodeAfter;
            const before = selection.$from.nodeBefore;
            const link =
              after?.type.name === "pageLink"
                ? after
                : before?.type.name === "pageLink"
                  ? before
                  : null;
            if (link?.attrs.pageId) {
              event.preventDefault();
              onOpenPageRef.current(String(link.attrs.pageId));
              return true;
            }
          }
          return false;
        }
        if (event.key === "Escape") {
          event.preventDefault();
          const range = slashRange.current;
          if (menuRef.current === "slash" && range) {
            _view.dispatch(_view.state.tr.delete(range.from, range.to));
          }
          closeMenu();
          return true;
        }
        if (event.key === "ArrowDown") {
          event.preventDefault();
          setSlashIndex((value) => {
            const next = Math.min(value + 1, Math.max(visibleCount() - 1, 0));
            slashIndexRef.current = next;
            return next;
          });
          return true;
        }
        if (event.key === "ArrowUp") {
          event.preventDefault();
          setSlashIndex((value) => {
            const next = Math.max(value - 1, 0);
            slashIndexRef.current = next;
            return next;
          });
          return true;
        }
        if (event.key === "Enter") {
          event.preventDefault();
          const command = commandAt(slashIndexRef.current);
          if (command) runCommand(command);
          return true;
        }
        return false;
      },
    },
    onUpdate: () => {
      if (!applying.current) {
        scheduleSave();
        refreshSlash();
      }
    },
    onSelectionUpdate: ({ editor: current }) => {
      const { selection } = current.state;
      setHasSelection(!selection.empty && selection.$from.parent.isTextblock);
    },
    onFocus: () => setEditorFocused(true),
    onBlur: () => setEditorFocused(false),
  });

  function visibleCount(): number {
    const query = slashQueryRef.current.toLowerCase();
    return COMMANDS.filter((item) =>
      t(item.label).toLowerCase().includes(query),
    ).length;
  }

  const slashQueryRef = useRef("");

  function commandAt(index: number): CommandId | null {
    const query = slashQueryRef.current.toLowerCase();
    const items = COMMANDS.filter((item) =>
      t(item.label).toLowerCase().includes(query),
    );
    return items[index]?.id ?? null;
  }

  function closeMenu() {
    menuRef.current = null;
    setMenu(null);
    setSlashQuery("");
    slashQueryRef.current = "";
    setSlashIndex(0);
    slashIndexRef.current = 0;
    slashRange.current = null;
  }

  function refreshSlash() {
    if (!editor || applying.current) return;
    const { selection } = editor.state;
    if (!selection.empty || selection.$from.parent.type.name !== "paragraph") {
      if (menuRef.current === "slash") closeMenu();
      return;
    }
    const text = selection.$from.parent.textBetween(
      0,
      selection.$from.parentOffset,
      undefined,
      "\ufffc",
    );
    const match = text.match(/(?:^|\s)\/([^\s]*)$/);
    if (!match) {
      if (menuRef.current === "slash") closeMenu();
      return;
    }
    const query = match[1] ?? "";
    const from = selection.from - query.length - 1;
    slashRange.current = { from, to: selection.from };
    slashQueryRef.current = query;
    setSlashQuery(query);
    setSlashIndex(0);
    slashIndexRef.current = 0;
    menuRef.current = "slash";
    setMenu("slash");
  }

  function insertAfterCurrent(content: Record<string, unknown>) {
    if (!editor) return;
    const { $from } = editor.state.selection;
    const insertAt =
      $from.depth >= 1 ? $from.after(1) : editor.state.doc.content.size;
    editor.chain().focus().insertContentAt(insertAt, content).run();
    scheduleSave();
  }

  function runCommand(command: CommandId) {
    if (!editor) return;
    const range = slashRange.current;
    if (range) {
      editor.chain().focus().deleteRange(range).run();
    }
    slashRange.current = null;
    if (command === "formula") {
      menuRef.current = "formula";
      setMenu("formula");
      return;
    }
    if (command === "link") {
      menuRef.current = "link";
      setMenu("link");
      return;
    }
    closeMenu();
    if (command === "text") {
      editor.chain().focus().setParagraph().run();
      scheduleSave();
      return;
    }
    if (command === "heading") {
      editor.chain().focus().setHeading({ level: 2 }).run();
      scheduleSave();
      return;
    }
    insertAfterCurrent({ type: "codeBlock" });
    editor.chain().focus().run();
  }

  function scheduleSave() {
    if (!pageRef.current || !editor || loadedPageId.current !== pageId) {
      return;
    }
    dirty.current = true;
    if (!saveKey.current) {
      saveKey.current = newIdempotencyKey();
    }
    const draft = {
      title: titleRef.current,
      content: editor.getJSON() as Record<string, unknown>,
      baseVersion: baseVersion.current,
      idempotencyKey: saveKey.current,
    };
    writeDraft(pageId, draft);
    if (timer.current) {
      window.clearTimeout(timer.current);
    }
    timer.current = window.setTimeout(() => {
      void flushSave();
    }, 450);
  }

  async function flushSave() {
    const current = pageRef.current;
    if (
      !current ||
      !editor ||
      !dirty.current ||
      saving.current ||
      conflictRef.current ||
      loadedPageId.current !== current.id ||
      current.id !== pageId
    ) {
      return;
    }
    if (!saveKey.current) {
      saveKey.current = newIdempotencyKey();
    }
    const draft = {
      title: titleRef.current,
      content: editor.getJSON() as Record<string, unknown>,
      baseVersion: baseVersion.current,
      idempotencyKey: saveKey.current,
    };
    writeDraft(pageId, draft);
    if (!navigator.onLine || offline) {
      setSaveState("offline");
      return;
    }
    saving.current = true;
    setSaveState("saving");
    try {
      const saved = await savePage(current.id, {
        base_version: draft.baseVersion,
        idempotency_key: draft.idempotencyKey,
        title: draft.title.trim() || current.title,
        content: draft.content,
      });
      pageRef.current = saved;
      baseVersion.current = saved.version;
      setPage(saved);
      const unchanged =
        titleRef.current === draft.title &&
        JSON.stringify(editor.getJSON()) === JSON.stringify(draft.content);
      dirty.current = !unchanged;
      if (unchanged) {
        saveKey.current = null;
        clearDraft(pageId);
        setSaveState("saved");
      } else {
        saveKey.current = newIdempotencyKey();
        scheduleSave();
      }
      conflictRef.current = null;
      setConflict(null);
      onSaved();
      const nextVersions = await getVersions(saved.id);
      setVersions(nextVersions);
    } catch (err) {
      const apiError = err as ApiError;
      if (apiError.code === "unauthenticated") {
        onDenied();
        return;
      }
      if (apiError.code === "version_conflict" && apiError.current) {
        conflictRef.current = apiError.current;
        setConflict(apiError.current);
        setSaveState("conflict");
        return;
      }
      if (!navigator.onLine) {
        setSaveState("offline");
        return;
      }
      setSaveState("error");
      setError(apiError.message || t("state.error"));
    } finally {
      saving.current = false;
    }
  }

  useEffect(() => {
    let cancelled = false;
    loadedPageId.current = null;
    applying.current = true;
    dirty.current = false;
    if (timer.current) {
      window.clearTimeout(timer.current);
      timer.current = null;
    }
    setLoading(true);
    setError(null);
    conflictRef.current = null;
    setConflict(null);
    closeMenu();
    getPage(pageId)
      .then(async (loaded) => {
        if (cancelled) {
          return;
        }
        const draft = readDraft(pageId);
        pageRef.current = loaded;
        setPage(loaded);
        const nextTitle = draft?.title ?? loaded.title;
        titleRef.current = nextTitle;
        setTitle(nextTitle);
        applying.current = true;
        editor?.commands.setContent(
          (draft?.content ?? loaded.content) as Record<string, unknown>,
        );
        applying.current = false;
        loadedPageId.current = pageId;
        dirty.current = Boolean(draft);
        saveKey.current = draft?.idempotencyKey ?? null;
        baseVersion.current = draft?.baseVersion ?? loaded.version;
        setVersions(await getVersions(pageId));
        if (draft && draft.baseVersion !== loaded.version) {
          conflictRef.current = loaded;
          setConflict(loaded);
          setSaveState("conflict");
          return;
        }
        setSaveState(draft ? "saving" : "saved");
        if (draft) {
          void flushSave();
        }
      })
      .catch((err: ApiError) => {
        if (cancelled) return;
        if (err.code === "unauthenticated") {
          onDenied();
          return;
        }
        setError(t("state.error"));
      })
      .finally(() => {
        if (!cancelled) setLoading(false);
      });
    return () => {
      cancelled = true;
    };
  }, [pageId, editor]);

  useEffect(() => {
    if (!offline) {
      void flushSave();
    } else if (dirty.current) {
      setSaveState("offline");
    }
  }, [offline, pageId]);

  useEffect(() => {
    if (!conflict) return;
    const button =
      document.querySelector<HTMLButtonElement>(".conflict button");
    button?.focus();
  }, [conflict]);

  useEffect(() => {
    const retry = window.setInterval(() => {
      if (dirty.current && navigator.onLine && !conflictRef.current) {
        void flushSave();
      }
    }, 2000);
    return () => window.clearInterval(retry);
  }, [pageId]);

  useEffect(() => {
    const node = editor?.view.dom;
    if (!node) return;
    const open = (event: Event) => {
      const page = (event as CustomEvent<string>).detail;
      if (page) onOpenPage(page);
    };
    node.addEventListener("atlas-open-page", open);
    return () => node.removeEventListener("atlas-open-page", open);
  }, [editor, onOpenPage]);

  function applyServer(next: PageDetail) {
    pageRef.current = next;
    baseVersion.current = next.version;
    setPage(next);
    titleRef.current = next.title;
    setTitle(next.title);
    applying.current = true;
    editor?.commands.setContent(next.content);
    applying.current = false;
    dirty.current = false;
    saveKey.current = null;
    clearDraft(pageId);
    conflictRef.current = null;
    setConflict(null);
    setSaveState("saved");
  }

  async function keepMine() {
    if (!conflict || !editor) return;
    pageRef.current = { ...conflict };
    dirty.current = true;
    saveKey.current = newIdempotencyKey();
    baseVersion.current = conflict.version;
    pageRef.current = { ...conflict };
    writeDraft(pageId, {
      title: titleRef.current,
      content: editor.getJSON() as Record<string, unknown>,
      baseVersion: conflict.version,
      idempotencyKey: saveKey.current,
    });
    conflictRef.current = null;
    setConflict(null);
    await flushSave();
  }

  function showConflict(current: PageDetail) {
    conflictRef.current = current;
    setConflict(current);
    setSaveState("conflict");
  }

  function moveBlock(direction: -1 | 1) {
    if (!editor) return;
    const { state } = editor;
    const index = state.selection.$from.index(0);
    const target = index + direction;
    if (target < 0 || target >= state.doc.childCount) return;
    const positions: number[] = [];
    state.doc.forEach((_node, offset) => {
      positions.push(offset);
    });
    const from = positions[index];
    const node = state.doc.child(index);
    const tr = state.tr.delete(from, from + node.nodeSize);
    const mappedTarget =
      direction === 1
        ? positions[target] - node.nodeSize + state.doc.child(target).nodeSize
        : positions[target];
    tr.insert(mappedTarget, node);
    editor.view.dispatch(tr);
    scheduleSave();
  }

  function deleteBlock() {
    if (!editor || editor.state.doc.childCount <= 1) return;
    const index = editor.state.selection.$from.index(0);
    const positions: number[] = [];
    editor.state.doc.forEach((_node, offset) => {
      positions.push(offset);
    });
    const node = editor.state.doc.child(index);
    editor.view.dispatch(
      editor.state.tr.delete(
        positions[index],
        positions[index] + node.nodeSize,
      ),
    );
    scheduleSave();
  }

  if (loading) {
    return <Banner tone="info">{t("state.loading")}</Banner>;
  }
  if (error && !page) {
    return <Banner tone="error">{error}</Banner>;
  }
  if (!page) {
    return <p className="empty">{t("editor.missing")}</p>;
  }

  return (
    <section className="editor" aria-labelledby="page-title">
      <div className="page-bar">
        <p className="save-state" role="status" aria-live="polite">
          {statusText(saveState)}
        </p>
        <button
          type="button"
          className="quiet icon-button"
          aria-expanded={pageMenu}
          aria-controls="page-menu"
          aria-label={t("editor.pageMenu")}
          onClick={() => setPageMenu((value) => !value)}
        >
          ···
        </button>
      </div>
      {pageMenu ? (
        <div id="page-menu" className="page-menu">
          <button
            type="button"
            className="quiet"
            onClick={() => {
              if (!pageRef.current) return;
              void undoPage(pageRef.current.id, pageRef.current.version)
                .then((next) => {
                  applyServer(next);
                  onSaved();
                })
                .catch((err: ApiError) => {
                  if (err.code === "version_conflict" && err.current) {
                    showConflict(err.current);
                    return;
                  }
                  setError(err.message || t("state.error"));
                });
            }}
          >
            {t("editor.undo")}
          </button>
          <section aria-labelledby="backlinks-title">
            <h2 id="backlinks-title">{t("editor.backlinks")}</h2>
            {page.backlinks.length === 0 ? (
              <p className="empty">{t("editor.noBacklinks")}</p>
            ) : (
              <ul>
                {page.backlinks.map((item) => (
                  <li key={item.page_id}>
                    <button
                      type="button"
                      className="quiet"
                      onClick={() => onOpenPage(item.page_id)}
                    >
                      {item.title}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>
          <section aria-labelledby="versions-title">
            <h2 id="versions-title">{t("editor.versions")}</h2>
            <ol>
              {versions.map((item) => (
                <li key={item.id}>
                  <span>
                    {t("editor.version")} {item.version}: {item.title}
                  </span>
                  <button
                    type="button"
                    className="quiet"
                    onClick={() => {
                      if (!pageRef.current) return;
                      void restoreVersion(
                        pageRef.current.id,
                        item.id,
                        pageRef.current.version,
                      )
                        .then((next) => {
                          applyServer(next);
                          onSaved();
                          return getVersions(next.id);
                        })
                        .then(setVersions)
                        .catch((err: ApiError) => {
                          if (err.code === "version_conflict" && err.current) {
                            showConflict(err.current);
                            return;
                          }
                          setError(err.message || t("state.error"));
                        });
                    }}
                  >
                    {t("editor.restoreVersion")}
                  </button>
                </li>
              ))}
            </ol>
          </section>
        </div>
      ) : null}
      <input
        id="page-title"
        className="page-title"
        aria-label={t("editor.title")}
        value={title}
        onChange={(event) => {
          titleRef.current = event.target.value;
          setTitle(event.target.value);
          scheduleSave();
        }}
      />
      {error ? <Banner tone="error">{error}</Banner> : null}
      {conflict ? (
        <div
          className="conflict"
          role="alertdialog"
          aria-labelledby="conflict-title"
        >
          <h2 id="conflict-title">{t("editor.conflict")}</h2>
          <p>{t("editor.conflictLead")}</p>
          <p>
            {t("editor.serverText")}:{" "}
            {conflict.plain_text || t("editor.emptyPage")}
          </p>
          <button type="button" onClick={() => applyServer(conflict)}>
            {t("editor.keepServer")}
          </button>
          <button type="button" onClick={() => void keepMine()}>
            {t("editor.keepMine")}
          </button>
        </div>
      ) : null}
      {editorFocused && hasSelection ? (
        <div
          className="selection-bar"
          role="toolbar"
          aria-label={t("editor.toolbar")}
        >
          <button
            type="button"
            className="quiet"
            onMouseDown={(event) => event.preventDefault()}
            onClick={() => editor?.chain().focus().toggleBold().run()}
          >
            {t("editor.bold")}
          </button>
        </div>
      ) : null}
      <div className="block-rail">
        <button
          type="button"
          className="quiet add-block"
          aria-expanded={menu === "plus"}
          aria-label={t("editor.addBlock")}
          title={t("editor.addBlock")}
          onMouseDown={(event) => event.preventDefault()}
          onClick={() => {
            menuRef.current = "plus";
            setMenu("plus");
            setSlashQuery("");
            slashQueryRef.current = "";
            setSlashIndex(0);
          }}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <rect
              x="2.4"
              y="2.4"
              width="11.2"
              height="11.2"
              rx="2.4"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.2"
            />
            <path
              d="M8 5.2v5.6M5.2 8h5.6"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.2"
              strokeLinecap="round"
            />
          </svg>
        </button>
        <button
          type="button"
          className="quiet"
          aria-label={t("editor.moveUp")}
          title={t("editor.moveUp")}
          onMouseDown={(event) => event.preventDefault()}
          onClick={() => moveBlock(-1)}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <path
              d="M4 10.2 8 6.2l4 4"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.3"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
        <button
          type="button"
          className="quiet"
          aria-label={t("editor.moveDown")}
          title={t("editor.moveDown")}
          onMouseDown={(event) => event.preventDefault()}
          onClick={() => moveBlock(1)}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <path
              d="M4 5.8 8 9.8l4-4"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.3"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
        <button
          type="button"
          className="quiet"
          aria-label={t("editor.deleteBlock")}
          title={t("editor.deleteBlock")}
          onMouseDown={(event) => event.preventDefault()}
          onClick={() => deleteBlock()}
        >
          <svg viewBox="0 0 16 16" aria-hidden="true">
            <path
              d="M3.6 5h8.8M6.2 5V3.8h3.6V5M5.2 5l.5 7.2h4.6L10.8 5"
              fill="none"
              stroke="currentColor"
              strokeWidth="1.2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
        </button>
      </div>
      {menu === "slash" || menu === "plus" ? (
        <ul
          className="slash-menu"
          role="listbox"
          aria-label={t("editor.addBlock")}
        >
          {visibleCommands.map((item, index) => (
            <li key={item.id}>
              <button
                type="button"
                role="option"
                aria-selected={index === slashIndex}
                className={index === slashIndex ? "active" : undefined}
                onClick={() => runCommand(item.id)}
              >
                {t(item.label)}
              </button>
            </li>
          ))}
        </ul>
      ) : null}
      {menu === "formula" ? (
        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault();
            if (!formula.trim()) return;
            insertAfterCurrent({
              type: "blockMath",
              attrs: { latex: formula.trim() },
            });
            setFormula("");
            closeMenu();
          }}
        >
          <label htmlFor="formula-input">{t("editor.formula")}</label>
          <input
            id="formula-input"
            value={formula}
            onChange={(event) => setFormula(event.target.value)}
          />
          <button type="submit">{t("editor.confirmFormula")}</button>
          <button type="button" className="quiet" onClick={closeMenu}>
            {t("workspace.cancel")}
          </button>
        </form>
      ) : null}
      {menu === "link" ? (
        <form
          className="composer"
          onSubmit={(event) => {
            event.preventDefault();
            const target = pages.find((item) => item.id === linkTarget);
            if (!target || !editor) return;
            editor
              .chain()
              .focus()
              .insertContent({
                type: "pageLink",
                attrs: { pageId: target.id, label: target.title },
              })
              .run();
            scheduleSave();
            setLinkTarget("");
            closeMenu();
          }}
        >
          <label htmlFor="link-target">{t("editor.linkPage")}</label>
          <select
            id="link-target"
            value={linkTarget}
            onChange={(event) => setLinkTarget(event.target.value)}
          >
            <option value="">{t("editor.choosePage")}</option>
            {pages
              .filter((item) => item.id !== pageId)
              .map((item) => (
                <option key={item.id} value={item.id}>
                  {item.title}
                </option>
              ))}
          </select>
          <button type="submit">{t("editor.confirmLink")}</button>
          <button type="button" className="quiet" onClick={closeMenu}>
            {t("workspace.cancel")}
          </button>
        </form>
      ) : null}
      <div
        className="page-body"
        onClickCapture={(event) => {
          const node = event.target;
          const element =
            node instanceof Element
              ? node
              : node instanceof Node
                ? node.parentElement
                : null;
          const linked = element
            ?.closest("[data-page-link]")
            ?.getAttribute("data-page-link");
          if (linked) {
            onOpenPage(linked);
          }
        }}
      >
        <EditorContent editor={editor} />
      </div>
      <AiProposalPanel
        page={page}
        offline={offline}
        onDenied={onDenied}
        onPage={(next) => {
          applyServer(next);
          onSaved();
        }}
      />
    </section>
  );
}
