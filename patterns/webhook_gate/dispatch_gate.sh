#!/usr/bin/env bash
# "Wake a bot only when there is real work." A timer runs this; the bot's routine webhook is called
# only if the count of actionable items is above zero and we have not already woken it for this state.
#   WORK_DIR            folder whose *.json files are actionable items
#   WAKE_WEBHOOK_URL    the routine's webhook (secret; from the environment)
#   GATE_STATE          file remembering the last count we woke for (default ./.gate_state)
set -euo pipefail
dir="${WORK_DIR:?set WORK_DIR}"; state="${GATE_STATE:-./.gate_state}"
n="$(find "$dir" -maxdepth 1 -name '*.json' 2>/dev/null | wc -l)"
last="$(cat "$state" 2>/dev/null || echo 0)"
if [ "$n" -gt 0 ] && [ "$n" != "$last" ]; then
  curl -fsS -X POST -H 'Content-Type: application/json' \
       -d "{\"items\": $n}" "${WAKE_WEBHOOK_URL:?set WAKE_WEBHOOK_URL}" >/dev/null
fi
echo "$n" > "$state"
