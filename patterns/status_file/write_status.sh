#!/usr/bin/env bash
# Write one-line status for a job. Usage:  write_status.sh <STATE> <job-name> "<detail>"
#   STATE: OK | FAIL | DONE | IDLE | WAITING | RETIRED
# Output file: $STATUS_DIR/<job-name>.status   (default ./status)
# Format:      STATE <UTC ISO timestamp> <job-name> <detail>
# The file is replaced atomically, so a reader never sees half a line.
set -euo pipefail
state="${1:?state}"; job="${2:?job}"; detail="${3:-}"
dir="${STATUS_DIR:-./status}"
mkdir -p "$dir"
tmp="$(mktemp "$dir/.${job}.XXXXXX")"
printf '%s %s %s %s\n' "$state" "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$job" "$detail" > "$tmp"
mv -f "$tmp" "$dir/${job}.status"
