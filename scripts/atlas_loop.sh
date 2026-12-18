#!/usr/bin/env bash
# Pętla zewnętrzna dla ATLAS: uruchamia `grok -p` w świeżym kontekście, dopóki
# docs/engineering/CURRENT_STATE.md ma linię "LOOP: CONTINUE".
# Pamięć projektu jest w plikach (stan, handoff, NEXT_PROMPT), nie w kontekście.
#
# Zmienne środowiskowe:
#   ATLAS_MAX_ITER=20        limit iteracji
#   ATLAS_ALWAYS_APPROVE=0   1 = dodaje --always-approve (TYLKO w izolowanym środowisku!)
#   ATLAS_LOG_DIR=.atlas-logs
#   ATLAS_MODEL=             opcjonalnie: model (-m)
# Awaryjny stop: utwórz plik .atlas-stop w katalogu projektu.
set -u

cd "$(dirname "$0")/.." || exit 2
STATE="docs/engineering/CURRENT_STATE.md"
HANDOFF="docs/engineering/SESSION_HANDOFF.md"
PLAN="docs/engineering/APPROVED_PLAN.md"
MAX_ITER="${ATLAS_MAX_ITER:-20}"
LOG_DIR="${ATLAS_LOG_DIR:-.atlas-logs}"

command -v grok >/dev/null 2>&1 || { echo "Brak 'grok' w PATH." >&2; exit 2; }
for f in "$STATE" "$HANDOFF" "$PLAN"; do
  [ -f "$f" ] || { echo "Brak pliku: $f" >&2; exit 2; }
done

loop_value() { grep -m1 -E '^LOOP:' "$STATE" | sed -E 's/^LOOP:[[:space:]]*//' | awk '{print $1}'; }
plan_status() { grep -m1 -E '^- \*\*Status:\*\*' "$PLAN" | sed -E 's/^- \*\*Status:\*\*[[:space:]]*//' | awk '{print $1}'; }
fingerprint() {
  { cat "$STATE" "$HANDOFF" "$PLAN"; git rev-parse HEAD 2>/dev/null; git status --porcelain 2>/dev/null; } | sha256sum | cut -d' ' -f1
}

if [ "$(plan_status)" != "ACCEPTED" ]; then
  echo "APPROVED_PLAN.md nie ma statusu ACCEPTED — zakończ Etap 0 i zatwierdź plan." >&2
  exit 3
fi
if [ "$(loop_value)" != "CONTINUE" ]; then
  echo "LOOP w CURRENT_STATE.md to '$(loop_value)', nie CONTINUE. Ustaw CONTINUE, jeśli chcesz wystartować." >&2
  exit 3
fi

FLAGS=(--no-alt-screen --no-auto-update --output-format plain)
[ -n "${ATLAS_MODEL:-}" ] && FLAGS+=(-m "$ATLAS_MODEL")
if [ "${ATLAS_ALWAYS_APPROVE:-0}" = "1" ]; then
  FLAGS+=(--always-approve)
  echo "UWAGA: --always-approve włączone. Używaj tylko w izolowanym środowisku bez produkcyjnych poświadczeń." >&2
else
  echo "Bez ATLAS_ALWAYS_APPROVE=1 tryb headless może zatrzymywać się na zatwierdzeniach narzędzi." >&2
fi

BOOT='Przeczytaj AGENTS.md. Następnie wykonaj jedną iterację zgodnie z docs/engineering/AUTONOMY_PROTOCOL.md i skillem atlas-autonomous-loop: przeczytaj CURRENT_STATE.md, APPROVED_PLAN.md oraz sekcję NEXT_PROMPT w SESSION_HANDOFF.md, sprawdź warunki stopu, wykonaj NEXT_PROMPT z pełną głębokością i dowodami, zaktualizuj stan, ledger, traceability i handoff, zapisz nowy NEXT_PROMPT i ustaw linię LOOP w CURRENT_STATE.md. Nie kończ pracy, jeśli nie zapisałeś stanu.'

mkdir -p "$LOG_DIR"
prev="$(fingerprint)"; stalled=0; failures=0; i=0
while [ "$i" -lt "$MAX_ITER" ]; do
  [ -e .atlas-stop ] && { echo "Wykryto .atlas-stop — kończę."; exit 0; }
  i=$((i+1))
  log="$LOG_DIR/iter-$(printf '%03d' "$i")-$(date +%Y%m%d-%H%M%S).log"
  echo "=== Iteracja $i/$MAX_ITER → $log"
  grok -p "$BOOT" "${FLAGS[@]}" 2>&1 | tee "$log"
  rc=${PIPESTATUS[0]}
  if [ "$rc" -ne 0 ]; then
    failures=$((failures+1)); echo "grok zakończył się kodem $rc ($failures z 2 dozwolonych kolejnych błędów)" >&2
    [ "$failures" -ge 2 ] && { echo "Dwa kolejne błędy — stop." >&2; exit 4; }
  else
    failures=0
  fi
  status="$(loop_value)"
  echo "LOOP po iteracji: ${status:-<brak>}"
  [ "$status" = "CONTINUE" ] || { echo "Pętla zatrzymana przez agenta: ${status:-brak linii LOOP}."; exit 0; }
  now="$(fingerprint)"
  if [ "$now" = "$prev" ]; then
    stalled=$((stalled+1)); echo "Brak zmian w stanie/repo ($stalled z 2)." >&2
    [ "$stalled" -ge 2 ] && { echo "Brak postępu przez 2 iteracje — stop." >&2; exit 5; }
  else
    stalled=0
  fi
  prev="$now"
done
echo "Osiągnięto limit iteracji ($MAX_ITER)."
