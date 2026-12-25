import { FormEvent, useEffect, useState } from "react";
import { ApiError } from "../api";
import { Banner } from "../components/Banner";
import { Field } from "../components/Field";
import { ThemeSwitch } from "../components/ThemeSwitch";
import { t } from "../i18n";

type Mode = "login" | "register";

type AuthFormProps = {
  mode: Mode;
  offline: boolean;
  onSwitch: (mode: Mode) => void;
  onSubmit: (email: string, password: string) => Promise<void>;
};

export function AuthForm({ mode, offline, onSwitch, onSubmit }: AuthFormProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string | null>(null);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    setFieldErrors({});
    setFormError(null);
    setPassword("");
  }, [mode]);

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setFormError(null);
    const nextErrors: Record<string, string> = {};
    if (!email.trim()) {
      nextErrors.email = t("validation.email");
    }
    if (!password) {
      nextErrors.password = t("validation.password");
    }
    if (mode === "register" && password && password.length < 12) {
      nextErrors.password = t("validation.passwordShort");
    }
    setFieldErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      return;
    }
    setProcessing(true);
    try {
      await onSubmit(email.trim(), password);
    } catch (error) {
      const apiError = error as ApiError;
      if (apiError.fields) {
        setFieldErrors(apiError.fields);
      }
      if (apiError.code === "login_throttled") {
        setFormError(t("error.throttled"));
      } else if (apiError.code === "invalid_credentials") {
        setFormError(t("error.generic"));
      } else if (!apiError.code || apiError.code === "http_error") {
        // fetch odrzucony (brak API) albo nieparsowalna odpowiedz.
        setFormError(t("error.requestFailed"));
      } else {
        // Serwer zwrocil kodowany blad (email_taken, validation_error,
        // csrf_rejected, internal_error) - pokaz jego komunikat.
        setFormError(apiError.message || t("state.error"));
      }
    } finally {
      setProcessing(false);
    }
  }

  return (
    <main id="main" className="auth">
      <div className="auth-bar">
        <p className="brand">{t("app.name")}</p>
        <ThemeSwitch />
      </div>
      <h1>{t(mode === "login" ? "login.title" : "register.title")}</h1>
      <p className="lead">
        {t(mode === "login" ? "login.lead" : "register.lead")}
      </p>
      {offline ? <Banner tone="offline">{t("state.offline")}</Banner> : null}
      {formError ? <Banner tone="error">{formError}</Banner> : null}
      {processing ? <Banner tone="info">{t("state.processing")}</Banner> : null}
      <form onSubmit={handleSubmit} noValidate>
        <Field
          id="email"
          label={t(mode === "login" ? "login.email" : "register.email")}
          type="email"
          value={email}
          autoComplete="username"
          error={fieldErrors.email}
          onChange={setEmail}
        />
        <Field
          id="password"
          label={t(mode === "login" ? "login.password" : "register.password")}
          type="password"
          value={password}
          autoComplete={mode === "login" ? "current-password" : "new-password"}
          hint={mode === "register" ? t("register.passwordHint") : undefined}
          error={fieldErrors.password}
          onChange={setPassword}
        />
        <button type="submit" disabled={processing || offline}>
          {t(mode === "login" ? "login.submit" : "register.submit")}
        </button>
      </form>
      <button
        type="button"
        className="linkish"
        onClick={() => onSwitch(mode === "login" ? "register" : "login")}
      >
        {t(mode === "login" ? "login.toRegister" : "register.toLogin")}
      </button>
    </main>
  );
}
