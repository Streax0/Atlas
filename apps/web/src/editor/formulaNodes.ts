import { BlockMath, InlineMath } from "@tiptap/extension-mathematics";
import katex from "katex";
import { t } from "../i18n";

const katexBase = {
  throwOnError: true,
  trust: false,
  strict: "ignore" as const,
};

function paintMath(
  target: HTMLElement,
  latex: string,
  displayMode: boolean,
): void {
  target.replaceChildren();
  target.classList.remove("formula-error");
  target.removeAttribute("role");
  try {
    katex.render(latex, target, { ...katexBase, displayMode });
  } catch {
    target.classList.add("formula-error");
    target.setAttribute("role", "status");
    target.textContent = t("editor.formulaError");
  }
}

export const QuietBlockMath = BlockMath.extend({
  addNodeView() {
    return ({ node }) => {
      const wrapper = document.createElement("div");
      const inner = document.createElement("div");
      wrapper.className = "formula-block";
      wrapper.dataset.type = "block-math";
      wrapper.setAttribute("data-latex", node.attrs.latex);
      wrapper.appendChild(inner);
      paintMath(inner, node.attrs.latex, true);
      return {
        dom: wrapper,
        update: (updated) => {
          if (updated.type.name !== "blockMath") {
            return false;
          }
          wrapper.setAttribute("data-latex", updated.attrs.latex);
          paintMath(inner, updated.attrs.latex, true);
          return true;
        },
      };
    };
  },
});

export const QuietInlineMath = InlineMath.extend({
  addNodeView() {
    return ({ node }) => {
      const wrapper = document.createElement("span");
      wrapper.className = "formula-inline";
      wrapper.dataset.type = "inline-math";
      wrapper.setAttribute("data-latex", node.attrs.latex);
      paintMath(wrapper, node.attrs.latex, false);
      return {
        dom: wrapper,
        update: (updated) => {
          if (updated.type.name !== "inlineMath") {
            return false;
          }
          wrapper.setAttribute("data-latex", updated.attrs.latex);
          paintMath(wrapper, updated.attrs.latex, false);
          return true;
        },
      };
    };
  },
});
