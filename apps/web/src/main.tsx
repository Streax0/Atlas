import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { App } from "./App";
import { t } from "./i18n";
import { applyTheme, readTheme } from "./theme";
import "katex/dist/katex.min.css";
import "./styles.css";

applyTheme(readTheme());

document.title = t("app.name");
const description = document.querySelector('meta[name="description"]');
if (description) {
  description.setAttribute("content", t("app.description"));
}

const root = document.getElementById("root");
if (!root) {
  throw new Error(t("app.missingRoot"));
}

createRoot(root).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
