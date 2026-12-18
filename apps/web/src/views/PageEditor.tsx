import { EditorContent, useEditor } from "@tiptap/react";
import { Mathematics } from "@tiptap/extension-mathematics";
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
import { PageLink } from "../editor/pageLink";
import { t } from "../i18n";

type SaveState = "saved" | "saving" | "offline" | "conflict" | "error";

type PageEditorProps = {
  pageId: string;
  pages: PageSummary[];
  offline: boolean;
  onDenied: () => void;
  onSaved: () => void;
  onOpenPage: (pageId: string) => void;
};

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
  const conflictRef = useRef<PageDetail | null>(null);
  const pageRef = useRef<PageDetail | null>(null);
  const titleRef = useRef("");
  const timer = useRef<number | null>(null);
  const saving = useRef(false);
  const dirty = useRef(false);
  const saveKey = useRef<string | null>(null);
  const applying = useRef(false);
  const baseVersion = useRef(1);

  const editor = useEditor({
    extensions: [
      StarterKit.configure({ link: false }),
      Mathematics.configure({
        katexOptions: { throwOnError: false, trust: false, strict: "ignore" },
      }),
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
    },
    onUpdate: () => {
      if (!applying.current) {
        scheduleSave();
      }
    },
  });

  function scheduleSave() {
    if (!pageRef.current || !editor) {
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
      conflictRef.current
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
    setLoading(true);
    setError(null);
    conflictRef.current = null;
    setConflict(null);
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
    <section className="editor" aria-labelledby="page-title-label">
      <label id="page-title-label" htmlFor="page-title">
        {t("editor.title")}
      </label>
      <input
        id="page-title"
        value={title}
        onChange={(event) => {
          titleRef.current = event.target.value;
          setTitle(event.target.value);
          scheduleSave();
        }}
      />
      <p className="save-state" role="status" aria-live="polite">
        {statusText(saveState)}
      </p>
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
      <div className="toolbar" role="toolbar" aria-label={t("editor.toolbar")}>
        <button
          type="button"
          onClick={() => editor?.chain().focus().toggleBold().run()}
        >
          {t("editor.bold")}
        </button>
        <button
          type="button"
          onClick={() =>
            editor
              ?.chain()
              .focus()
              .insertContent({ type: "codeBlock", content: [] })
              .run()
          }
        >
          {t("editor.code")}
        </button>
        <button type="button" onClick={() => moveBlock(-1)}>
          {t("editor.moveUp")}
        </button>
        <button type="button" onClick={() => moveBlock(1)}>
          {t("editor.moveDown")}
        </button>
        <button type="button" onClick={() => deleteBlock()}>
          {t("editor.deleteBlock")}
        </button>
        <button
          type="button"
          onClick={() => {
            if (!pageRef.current) return;
            void undoPage(pageRef.current.id, pageRef.current.version)
              .then((next) => {
                applyServer(next);
                onSaved();
              })
              .catch((err: ApiError) => {
                if (err.code === "version_conflict" && err.current) {
                  setConflict(err.current);
                  setSaveState("conflict");
                  return;
                }
                setError(err.message || t("state.error"));
              });
          }}
        >
          {t("editor.undo")}
        </button>
      </div>
      <div className="formula-row">
        <label htmlFor="formula-input">{t("editor.formula")}</label>
        <input
          id="formula-input"
          value={formula}
          onChange={(event) => setFormula(event.target.value)}
        />
        <button
          type="button"
          onClick={() => {
            if (!formula.trim() || !editor) return;
            editor
              .chain()
              .focus()
              .insertContent({
                type: "blockMath",
                attrs: { latex: formula.trim() },
              })
              .run();
            setFormula("");
            scheduleSave();
          }}
        >
          {t("editor.insertFormula")}
        </button>
      </div>
      <div className="formula-row">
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
        <button
          type="button"
          onClick={() => {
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
          }}
        >
          {t("editor.insertLink")}
        </button>
      </div>
      <div
        onClick={(event) => {
          const target = (event.target as HTMLElement).closest(
            "[data-page-link]",
          );
          const linked = target?.getAttribute("data-page-link");
          if (linked) {
            onOpenPage(linked);
          }
        }}
        onKeyDown={(event) => {
          if (event.key !== "Enter") return;
          const target = (event.target as HTMLElement).closest(
            "[data-page-link]",
          );
          const linked = target?.getAttribute("data-page-link");
          if (linked) {
            event.preventDefault();
            onOpenPage(linked);
          }
        }}
      >
        <EditorContent editor={editor} />
      </div>
      <section aria-labelledby="backlinks-title">
        <h2 id="backlinks-title">{t("editor.backlinks")}</h2>
        {page.backlinks.length === 0 ? (
          <p className="empty">{t("editor.noBacklinks")}</p>
        ) : (
          <ul>
            {page.backlinks.map((item) => (
              <li key={item.page_id}>{item.title}</li>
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
                        setConflict(err.current);
                        setSaveState("conflict");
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
    </section>
  );
}
