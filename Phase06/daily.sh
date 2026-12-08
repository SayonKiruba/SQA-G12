#!/usr/bin/env bash
# daily.sh - one simulated day of the Digital Games Distribution System (Phase 6)
#
#   1. runs the Front End once per transaction session; each session writes its
#      own Daily Transaction File
#   2. concatenates the session files into one Merged Daily Transaction File
#   3. runs the Back End on the merged file, producing the New Current User
#      Accounts, New Available Games and New Games Collection files
#
# Usage:  ./daily.sh [-s STATE_DIR] [-o OUT_DIR] [session.inp ...]
#   session.inp   one Front End session per file (typed input, ending in logout).
#                 With no files the Front End runs interactively; after each
#                 session you are asked whether to run another one.
#   -s STATE_DIR  folder holding the current master files (default: ./state).
#                 If it has none, they are created from data/initial/. After a
#                 successful run they are replaced by the Back End's new files.
#   -o OUT_DIR    folder that receives a copy of everything this run produced
#                 (default: ./runs/daily_<date>_<time>).
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/Backend"
FRONTEND_DIR="$ROOT_DIR/FrontEnd A/FrontEndA/phase2"
FRONTEND="$FRONTEND_DIR/frontend"
INITIAL_DIR="$ROOT_DIR/data/initial"
PYTHON="${PYTHON:-python3}"

STATE_DIR="$ROOT_DIR/state"
OUT_DIR=""

usage() {
    sed -n '2,21p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'
}
die() { echo "daily.sh: $*" >&2; exit 1; }

while getopts ":s:o:h" opt; do
    case "$opt" in
        s) STATE_DIR="$OPTARG" ;;
        o) OUT_DIR="$OPTARG" ;;
        h) usage; exit 0 ;;
        *) usage >&2; exit 2 ;;
    esac
done
shift $((OPTIND - 1))

[[ -d "$BACKEND_DIR" && -d "$FRONTEND_DIR" ]] || die "Backend or Front End folder not found next to this script."
[[ -n "$OUT_DIR" ]] || OUT_DIR="$ROOT_DIR/runs/daily_$(date +%Y-%m-%d_%H%M%S)"
for input_file in "$@"; do
    [[ -f "$input_file" ]] || die "session input file not found: $input_file"
done

make -s -C "$FRONTEND_DIR" >/dev/null || die "Front End build failed."

USERS="$STATE_DIR/current-users.txt"
GAMES="$STATE_DIR/available-games.txt"
COLLECTION="$STATE_DIR/game-collection.txt"

# --- make sure the three master files exist (all or none) ---
mkdir -p "$STATE_DIR"
present=0
for f in "$USERS" "$GAMES" "$COLLECTION"; do [[ -f "$f" ]] && present=$((present + 1)); done
if (( present == 0 )); then
    for name in current-users.txt available-games.txt game-collection.txt; do
        [[ -f "$INITIAL_DIR/$name" ]] || die "missing initial file $INITIAL_DIR/$name"
        # keep everything up to and including the END line
        awk '{ print } $1 == "END" { found = 1; exit } END { if (!found) print "END" }' \
            "$INITIAL_DIR/$name" > "$STATE_DIR/$name"
    done
elif (( present != 3 )); then
    die "$STATE_DIR holds only some of the master files; fix or delete it."
fi

mkdir -p "$OUT_DIR/inputs" "$OUT_DIR/session-transactions" "$OUT_DIR/start-of-day"
cp "$USERS" "$GAMES" "$COLLECTION" "$OUT_DIR/start-of-day/"

MERGED="$OUT_DIR/merged-daily-transactions.txt"
: > "$MERGED"
n=0

run_session() {   # run_session <session-number> ; Front End reads stdin
    local part
    part="$OUT_DIR/session-transactions/session-$(printf '%02d' "$1").atf"
    : > "$part"
    "$FRONTEND" "$USERS" "$GAMES" "$COLLECTION" "$part"
    if [[ -s "$part" ]]; then
        cat "$part" >> "$MERGED"
    else
        echo "daily.sh: session $1 wrote no transactions (never logged in, or never logged out)." >&2
    fi
}

if (( $# == 0 )); then
    while :; do
        n=$((n + 1))
        echo "=== Interactive session $n (log in, work, then 'logout') ==="
        run_session "$n" || true
        read -r -p "Run another session? [y/N] " again || again=n
        [[ "$again" =~ ^[Yy] ]] || break
    done
else
    for input_file in "$@"; do
        n=$((n + 1))
        saved="$OUT_DIR/inputs/$(basename "$input_file")"
        [[ -e "$saved" ]] && saved="$OUT_DIR/inputs/$(printf '%02d' "$n")-$(basename "$input_file")"
        cp "$input_file" "$saved"
        echo "=== Session $n: $(basename "$input_file") ==="
        run_session "$n" < "$input_file" > "$OUT_DIR/session-transactions/session-$(printf '%02d' "$n").screen.txt" \
            || die "Front End failed on $input_file"
    done
fi

[[ -s "$MERGED" ]] || die "no transactions were produced; master files left unchanged."

# --- Back End: write to the output folder first, replace master files only on success ---
NEW_USERS="$OUT_DIR/new-current-users.txt"
NEW_GAMES="$OUT_DIR/new-available-games.txt"
NEW_COLLECTION="$OUT_DIR/new-game-collection.txt"
"$PYTHON" "$BACKEND_DIR/main.py" "$USERS" "$GAMES" "$COLLECTION" "$MERGED" \
    "$NEW_USERS" "$NEW_GAMES" "$NEW_COLLECTION" 2>&1 | tee "$OUT_DIR/backend.log"
[[ ${PIPESTATUS[0]} -eq 0 ]] || die "Back End failed; master files left unchanged."

cp "$NEW_USERS" "$USERS"
cp "$NEW_GAMES" "$GAMES"
cp "$NEW_COLLECTION" "$COLLECTION"
echo "Daily run complete: $n session(s). Output saved in $OUT_DIR"
