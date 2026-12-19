#!/usr/bin/env bash
# Prints the error a Claude Code run ended on (one line, 500 characters at most), from the
# execution file of anthropics/claude-code-action. Prints nothing when there is none.
# Only the error message is read: the rest of the file must not reach a public log.
set -euo pipefail

file="${1:-}"
[ -n "$file" ] && [ -f "$file" ] || exit 0
jq -rs '[flatten[] | select(.type? == "result" and .is_error == true)] | last | .result // empty' \
  "$file" 2>/dev/null | tr '\r\n' '  ' | cut -c1-500 || true
