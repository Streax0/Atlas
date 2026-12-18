import { useState } from "react";
import { t } from "../i18n";
import { readTheme, saveTheme, Theme } from "../theme";

export function ThemeSwitch() {
  const [theme, setTheme] = useState<Theme>(() => readTheme());

  function toggle() {
    const next = theme === "dark" ? "light" : "dark";
    saveTheme(next);
    setTheme(next);
  }

  return (
    <button type="button" className="quiet theme-switch" onClick={toggle}>
      {theme === "dark" ? t("theme.toLight") : t("theme.toDark")}
    </button>
  );
}
