import { AiProposal } from "./api";

export type AiProposalState = {
  requestId: string | null;
  proposal: AiProposal | null;
};

const PREFIX = "atlas:ai-proposal:";
const EMPTY: AiProposalState = { requestId: null, proposal: null };

function storageKey(pageId: string): string {
  return `${PREFIX}${pageId}`;
}

export function readAiProposalState(pageId: string): AiProposalState {
  try {
    const raw = window.sessionStorage.getItem(storageKey(pageId));
    if (!raw) return EMPTY;
    const parsed = JSON.parse(raw) as Partial<AiProposalState>;
    return {
      requestId: typeof parsed.requestId === "string" ? parsed.requestId : null,
      proposal:
        parsed.proposal && typeof parsed.proposal === "object"
          ? (parsed.proposal as AiProposal)
          : null,
    };
  } catch {
    return EMPTY;
  }
}

export function writeAiProposalState(
  pageId: string,
  state: AiProposalState,
): void {
  try {
    if (!state.requestId && !state.proposal) {
      window.sessionStorage.removeItem(storageKey(pageId));
      return;
    }
    window.sessionStorage.setItem(storageKey(pageId), JSON.stringify(state));
  } catch {
    // Storage may be unavailable; the panel still works for this mount.
  }
}
