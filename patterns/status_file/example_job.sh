#!/usr/bin/env bash
# A scheduled job wrapped in the status-file pattern: run the work, then record OK or FAIL.
# A systemd timer calls this; nobody (and no bot) needs to read its logs unless the status says FAIL.
set -uo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
job="example-load"
if out="$(./do_the_work.sh 2>&1)"; then
  "$here/write_status.sh" OK "$job" "loaded rows=$(printf '%s' "$out" | wc -l)"
else
  "$here/write_status.sh" FAIL "$job" "$(printf '%s' "$out" | tail -n 1 | cut -c1-200)"
  exit 1
fi
