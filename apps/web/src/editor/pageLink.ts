import { Node, mergeAttributes } from "@tiptap/core";

export const PageLink = Node.create({
  name: "pageLink",
  group: "inline",
  inline: true,
  atom: true,
  selectable: true,

  addAttributes() {
    return {
      pageId: { default: null },
      label: { default: "" },
    };
  },

  parseHTML() {
    return [{ tag: "span[data-page-link]" }];
  },

  renderHTML({ node, HTMLAttributes }) {
    return [
      "span",
      mergeAttributes(HTMLAttributes, {
        "data-page-link": node.attrs.pageId,
        class: "page-link",
        role: "link",
        tabindex: "0",
      }),
      node.attrs.label,
    ];
  },

  addKeyboardShortcuts() {
    return {
      Enter: ({ editor }) => {
        const node = editor.state.selection.$from.nodeAfter;
        const selected = editor.state.selection.$from.nodeBefore;
        const link =
          node?.type.name === "pageLink"
            ? node
            : selected?.type.name === "pageLink"
              ? selected
              : null;
        if (!link?.attrs.pageId) {
          return false;
        }
        editor.view.dom.dispatchEvent(
          new CustomEvent("atlas-open-page", {
            bubbles: true,
            detail: String(link.attrs.pageId),
          }),
        );
        return true;
      },
    };
  },
});
