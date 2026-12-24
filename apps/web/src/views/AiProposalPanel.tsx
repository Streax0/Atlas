import { FormEvent, useEffect, useState } from "react";
import {
  AiProposal,
  AiSettings,
  ApiError,
  PageDetail,
  acceptAiProposal,
  cancelAiRequest,
  getAiRequest,
  getAiSettings,
  listAiProposals,
  rejectAiProposal,
  startAiProposal,
  undoAiProposal,
} from "../api";
import { readAiProposalState, writeAiProposalState } from "../aiProposalState";
import { Banner } from "../components/Banner";
import { t } from "../i18n";

type AiProposalPanelProps = {
  page: PageDetail;
  offline: boolean;
  onDenied: () => void;
  onPage: (page: PageDetail) => void;
};

function requestError(code: string | null): string {
  if (code === "provider_timeout") return t("ai.timeout");
  if (
    code === "key_required" ||
    code === "key_secret_missing" ||
    code === "provider_auth"
  ) {
    return t("ai.keyProblem");
  }
  if (code === "consent_required") return t("ai.consentBlocked");
  if (code === "rate_limited" || code === "spend_limited") return t("ai.limit");
  return t("ai.failed");
}

export function AiProposalPanel({
  page,
  offline,
  onDenied,
  onPage,
}: AiProposalPanelProps) {
  const [settings, setSettings] = useState<AiSettings | null>(null);
  const [instruction, setInstruction] = useState("");
  const [requestId, setRequestId] = useState<string | null>(null);
  const [proposal, setProposal] = useState<AiProposal | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);
  const [open, setOpen] = useState(false);

  useEffect(() => {
    const stored = readAiProposalState(page.id);
    const restored =
      stored.proposal &&
      (stored.proposal.status === "pending" ||
        stored.proposal.status === "accepted")
        ? stored.proposal
        : null;
    setOpen(false);
    setProposal(restored);
    setRequestId(stored.requestId);
    setBusy(Boolean(stored.requestId));
    setError(null);
    setInstruction("");
    getAiSettings()
      .then(setSettings)
      .catch((err: ApiError) => {
        if (err.code === "unauthenticated") onDenied();
        else setError(err.message || t("state.error"));
      });
    listAiProposals(page.id)
      .then((result) => {
        const pending = result.proposals.find(
          (item) => item.status === "pending",
        );
        if (pending) {
          setProposal(pending);
          writeAiProposalState(page.id, {
            requestId: stored.requestId,
            proposal: pending,
          });
        }
      })
      .catch((err: ApiError) => {
        if (err.code === "unauthenticated") onDenied();
      });
  }, [onDenied, page.id]);

  useEffect(() => {
    if (!requestId) return;
    let cancelled = false;
    const timer = window.setInterval(() => {
      void getAiRequest(requestId)
        .then((request) => {
          if (cancelled || request.status === "running") return;
          window.clearInterval(timer);
          setBusy(false);
          setRequestId(null);
          writeAiProposalState(page.id, { requestId: null, proposal });
          if (request.status === "completed" && request.proposal) {
            setProposal(request.proposal);
            writeAiProposalState(page.id, {
              requestId: null,
              proposal: request.proposal,
            });
            return;
          }
          if (request.status === "cancelled") {
            setError(t("ai.cancelled"));
            return;
          }
          setError(requestError(request.error_code));
        })
        .catch((err: ApiError) => {
          if (cancelled) return;
          window.clearInterval(timer);
          setBusy(false);
          if (err.code === "unauthenticated") onDenied();
          else setError(err.message || t("state.error"));
        });
    }, 250);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, [requestId, onDenied, page.id, proposal]);

  function handleError(err: ApiError) {
    if (err.code === "unauthenticated") {
      onDenied();
      return;
    }
    setError(err.message || t("state.error"));
  }

  async function handleStart(event: FormEvent) {
    event.preventDefault();
    setError(null);
    setProposal(null);
    if (!instruction.trim()) {
      setError(t("ai.needInstruction"));
      return;
    }
    setBusy(true);
    try {
      const started = await startAiProposal(page.id, instruction.trim());
      writeAiProposalState(page.id, { requestId: started.id, proposal: null });
      setRequestId(started.id);
    } catch (err) {
      setBusy(false);
      handleError(err as ApiError);
    }
  }

  if (!open) {
    return (
      <div className="ai-proposal-entry">
        <button type="button" className="quiet" onClick={() => setOpen(true)}>
          {t("ai.proposalTitle")}
        </button>
      </div>
    );
  }

  return (
    <section className="ai-proposal" aria-labelledby="ai-proposal-title">
      <h2 id="ai-proposal-title">{t("ai.proposalTitle")}</h2>
      <button type="button" className="quiet" onClick={() => setOpen(false)}>
        {t("ai.hideProposal")}
      </button>
      <p>{t("ai.consentLead")}</p>
      <p>
        {t("ai.recipient")}: {settings?.recipient ?? "OpenAI"}
      </p>
      <p>
        {t("ai.sent")}:{" "}
        {settings?.consent_granted ? t("ai.willSend") : t("ai.willNotSend")}
      </p>
      <p>
        {t("ai.previewTitle")}: {page.title}
      </p>
      <p>{t("ai.previewText")}</p>
      <p>{t("ai.previewSource")}</p>
      <pre className="ai-preview">
        {page.plain_text || t("editor.emptyPage")}
      </pre>
      <p>{t("ai.keptBlocks")}</p>
      <p>
        {t("ai.previewInstruction")}: {instruction || t("ai.needInstruction")}
      </p>
      {error ? <Banner tone="error">{error}</Banner> : null}
      <form onSubmit={(event) => void handleStart(event)}>
        <label htmlFor="ai-instruction">{t("ai.instruction")}</label>
        <textarea
          id="ai-instruction"
          value={instruction}
          onChange={(event) => setInstruction(event.target.value)}
        />
        <button type="submit" disabled={offline || busy}>
          {busy ? t("ai.working") : t("ai.prepare")}
        </button>
        {requestId ? (
          <button
            type="button"
            className="quiet"
            onClick={() => {
              void cancelAiRequest(requestId).catch((err: ApiError) =>
                handleError(err),
              );
            }}
          >
            {t("ai.cancel")}
          </button>
        ) : null}
      </form>
      {proposal ? (
        <div className="ai-diff">
          <h3>{t("ai.diff")}</h3>
          <p>
            {t("ai.current")}: {proposal.base_title}
          </p>
          <pre>{proposal.base_text}</pre>
          <p>
            {t("ai.proposed")}: {proposal.proposed_title}
          </p>
          <pre>{proposal.proposed_text}</pre>
          <pre>{proposal.diff_text}</pre>
          {proposal.status === "pending" ? (
            <>
              <button
                type="button"
                disabled={offline}
                onClick={() => {
                  void acceptAiProposal(proposal.id)
                    .then((result) => {
                      setProposal(result.proposal);
                      writeAiProposalState(page.id, {
                        requestId: null,
                        proposal: result.proposal,
                      });
                      onPage(result.page);
                    })
                    .catch((err: ApiError) => handleError(err));
                }}
              >
                {t("ai.accept")}
              </button>
              <button
                type="button"
                className="quiet"
                disabled={offline}
                onClick={() => {
                  void rejectAiProposal(proposal.id)
                    .then((next) => {
                      setProposal(next);
                      writeAiProposalState(page.id, {
                        requestId: null,
                        proposal: next,
                      });
                    })
                    .catch((err: ApiError) => handleError(err));
                }}
              >
                {t("ai.reject")}
              </button>
            </>
          ) : null}
          {proposal.status === "accepted" ? (
            <button
              type="button"
              disabled={offline}
              onClick={() => {
                void undoAiProposal(proposal.id)
                  .then((result) => {
                    setProposal(result.proposal);
                    writeAiProposalState(page.id, {
                      requestId: null,
                      proposal: result.proposal,
                    });
                    onPage(result.page);
                  })
                  .catch((err: ApiError) => handleError(err));
              }}
            >
              {t("ai.undo")}
            </button>
          ) : null}
        </div>
      ) : null}
    </section>
  );
}
