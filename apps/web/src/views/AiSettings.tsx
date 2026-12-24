import { FormEvent, useEffect, useState } from "react";
import {
  AiSettings as AiSettingsData,
  AiUsage,
  ApiError,
  getAiSettings,
  getAiUsage,
  saveAiSettings,
} from "../api";
import { Banner } from "../components/Banner";
import { Field } from "../components/Field";
import { t } from "../i18n";

function formatDollars(micros: number): string {
  const whole = Math.trunc(micros / 1_000_000);
  const frac = String(Math.abs(micros % 1_000_000))
    .padStart(6, "0")
    .replace(/0+$/, "");
  return frac ? `${whole}.${frac}` : String(whole);
}

function dollarsToMicros(value: string): number | null {
  const normalized = value.trim().replace(",", ".");
  if (!/^\d+(\.\d{1,6})?$/.test(normalized)) return null;
  const [whole, fraction = ""] = normalized.split(".");
  const micros = Number(whole) * 1_000_000 + Number(fraction.padEnd(6, "0"));
  // Keep in sync with the API bound (1,000,000 USD in micros).
  if (!Number.isSafeInteger(micros) || micros > 1_000_000_000_000) return null;
  return micros;
}

type AiSettingsProps = {
  offline: boolean;
  onDenied: () => void;
  onClose: () => void;
};

export function AiSettings({ offline, onDenied, onClose }: AiSettingsProps) {
  const [settings, setSettings] = useState<AiSettingsData | null>(null);
  const [usage, setUsage] = useState<AiUsage | null>(null);
  const [consent, setConsent] = useState(false);
  const [apiKey, setApiKey] = useState("");
  const [cap, setCap] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    Promise.all([getAiSettings(), getAiUsage()])
      .then(([next, nextUsage]) => {
        setSettings(next);
        setConsent(next.consent_granted);
        setCap(
          next.monthly_cap_micros === null
            ? ""
            : formatDollars(next.monthly_cap_micros),
        );
        setUsage(nextUsage);
      })
      .catch((err: ApiError) => {
        if (err.code === "unauthenticated") {
          onDenied();
          return;
        }
        setError(err.message || t("state.error"));
      });
  }, [onDenied]);

  async function handleSave(event: FormEvent) {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setSuccess(null);
    const trimmedCap = cap.trim();
    let monthlyCap: number | null = null;
    if (trimmedCap !== "") {
      const parsed = dollarsToMicros(trimmedCap);
      if (parsed === null) {
        setSaving(false);
        setError(t("ai.capInvalid"));
        return;
      }
      monthlyCap = parsed;
    }
    try {
      const next = await saveAiSettings({
        consent_granted: consent,
        api_key: apiKey.trim() ? apiKey.trim() : undefined,
        monthly_cap_micros: monthlyCap,
      });
      setCap(
        next.monthly_cap_micros === null
          ? ""
          : formatDollars(next.monthly_cap_micros),
      );
      setSettings(next);
      setApiKey("");
      setSuccess(t("ai.saved"));
      setUsage(await getAiUsage());
    } catch (err) {
      const apiError = err as ApiError;
      if (apiError.code === "unauthenticated") {
        onDenied();
        return;
      }
      setError(apiError.message || t("state.error"));
    } finally {
      setSaving(false);
    }
  }

  if (!settings && !error) {
    return <Banner tone="info">{t("state.loading")}</Banner>;
  }

  return (
    <section className="ai-settings" aria-labelledby="ai-settings-title">
      <h2 id="ai-settings-title">{t("ai.title")}</h2>
      {error ? <Banner tone="error">{error}</Banner> : null}
      {success ? <Banner tone="success">{success}</Banner> : null}
      <p>{t("ai.consentLead")}</p>
      <p>
        {t("ai.recipient")}: {settings?.recipient ?? "OpenAI"}
      </p>
      <p>
        {t("ai.sent")}: {(settings?.sent_fields ?? []).join(", ")}
      </p>
      <form onSubmit={(event) => void handleSave(event)}>
        <label className="check">
          <input
            type="checkbox"
            checked={consent}
            onChange={(event) => setConsent(event.target.checked)}
          />
          {t("ai.consent")}
        </label>
        <Field
          id="ai-key"
          label={t("ai.key")}
          type="password"
          value={apiKey}
          autoComplete="off"
          hint={
            settings?.key_configured
              ? `${t("ai.keySaved")} ${settings.key_last4 ?? ""}`
              : t("ai.keyMissing")
          }
          onChange={setApiKey}
        />
        <Field
          id="ai-cap"
          label={t("ai.cap")}
          value={cap}
          hint={t("ai.capHint")}
          onChange={setCap}
        />
        <button type="submit" disabled={offline || saving}>
          {saving ? t("state.saving") : t("ai.save")}
        </button>
        <button type="button" className="quiet" onClick={onClose}>
          {t("ai.close")}
        </button>
      </form>
      <h3>{t("ai.usage")}</h3>
      {usage && usage.entries.length === 0 ? (
        <p className="empty">{t("ai.usageEmpty")}</p>
      ) : null}
      {usage && usage.entries.length > 0 ? (
        <ul>
          {usage.entries.map((entry) => (
            <li key={entry.id}>
              {entry.model}: {entry.input_tokens} / {entry.output_tokens}
              {entry.cost_micros === null
                ? ""
                : ` · ${formatDollars(entry.cost_micros)} $`}
            </li>
          ))}
        </ul>
      ) : null}
    </section>
  );
}
