import { useCallback, useEffect, useState } from "react";
import { getMe, login, logout, register, User } from "./api";
import { t } from "./i18n";
import { AuthForm } from "./views/AuthForm";
import { WorkspaceView } from "./views/WorkspaceView";

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [booting, setBooting] = useState(true);
  const [mode, setMode] = useState<"login" | "register">("login");
  const [offline, setOffline] = useState(!navigator.onLine);
  const [denied, setDenied] = useState(false);

  useEffect(() => {
    const on = () => setOffline(false);
    const off = () => setOffline(true);
    window.addEventListener("online", on);
    window.addEventListener("offline", off);
    return () => {
      window.removeEventListener("online", on);
      window.removeEventListener("offline", off);
    };
  }, []);

  useEffect(() => {
    getMe()
      .then((value) => setUser(value))
      .catch(() => setOffline(true))
      .finally(() => setBooting(false));
  }, []);

  const handleDenied = useCallback(() => {
    setUser(null);
    setDenied(true);
  }, []);

  async function handleLogout() {
    await logout();
    setUser(null);
    setMode("login");
    setDenied(false);
  }

  return (
    <>
      <a className="skip" href="#main">
        {t("app.skip")}
      </a>
      {booting ? (
        <main id="main" className="auth">
          <h1>{t("app.name")}</h1>
          <p role="status">{t("state.loading")}</p>
        </main>
      ) : user ? (
        <WorkspaceView
          email={user.email}
          offline={offline}
          onLogout={handleLogout}
          onDenied={handleDenied}
        />
      ) : (
        <>
          {denied ? (
            <p className="banner banner-error" role="alert">
              {t("state.denied")}
            </p>
          ) : null}
          <AuthForm
            mode={mode}
            offline={offline}
            onSwitch={setMode}
            onSubmit={async (email, password) => {
              const next =
                mode === "login"
                  ? await login(email, password)
                  : await register(email, password);
              setDenied(false);
              setUser(next);
            }}
          />
        </>
      )}
    </>
  );
}
