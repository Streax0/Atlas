import { t } from "./i18n";

export function App() {
  return (
    <main className="boot">
      <h1>{t("app.name")}</h1>
      <p>{t("boot.ready")}</p>
    </main>
  );
}
