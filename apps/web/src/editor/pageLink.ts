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
});
