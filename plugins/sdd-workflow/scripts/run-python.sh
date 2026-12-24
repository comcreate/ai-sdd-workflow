#!/bin/sh
# Find a working Python 3 interpreter and run a plugin script with it.
# Usage: run-python.sh <script.py> [args...]   (script path is relative to this directory)
# Tries python3, python, then "py -3" (Windows launcher). A candidate counts only if it
# really runs Python 3: the Windows Store "python3" stub exists on PATH but fails to run.
# Exit codes of the script pass through (pre-tool-use.py relies on exit 2).
# No interpreter found: message on stderr, exit 1 (non-blocking for hooks).

here=$(cd "$(dirname "$0")" && pwd) || exit 1
script=$1
[ -n "$script" ] || { echo "[AI-SDD] run-python.sh: script name required" >&2; exit 1; }
shift
case "$script" in
    /* | [A-Za-z]:* ) target=$script ;;
    *) target=$here/$script ;;
esac

ok='import sys; sys.exit(0 if sys.version_info[0] == 3 else 1)'
for cand in python3 python; do
    if command -v "$cand" >/dev/null 2>&1 && "$cand" -c "$ok" >/dev/null 2>&1; then
        exec "$cand" "$target" "$@"
    fi
done
if command -v py >/dev/null 2>&1 && py -3 -c "$ok" >/dev/null 2>&1; then
    exec py -3 "$target" "$@"
fi
echo "[AI-SDD] Warning: Python 3 not found (tried python3, python, py -3). Hook skipped; install Python 3.7+." >&2
exit 1
