#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$ROOT_DIR/Backend"
FRONTEND_DIR="$ROOT_DIR/FrontEnd A/FrontEndA/phase2"
SEED_DIR="$FRONTEND_DIR/data"
FRONTEND="$FRONTEND_DIR/frontend"
PYTHON="${PYTHON:-python3}"

USERS="$BACKEND_DIR/current-users.txt"
GAMES="$BACKEND_DIR/available-games.txt"
COLLECTION="$BACKEND_DIR/game-collection.txt"

usage() {
    echo "Usage: $0 [session-input-file ...]" >&2
    echo "Without input files, the Front End runs interactively." >&2
}

if [[ "${1:-}" == "-h" || "${1:-}" == "--help" ]]; then
    usage
    exit 0
fi

if [[ ! -d "$BACKEND_DIR" || ! -d "$FRONTEND_DIR" ]]; then
    echo "Error: expected Phase06 Backend and Front End directories." >&2
    exit 1
fi

if ! make -s -C "$FRONTEND_DIR"; then
    echo "Error: Front End build failed." >&2
    exit 1
fi

state_count=0
session_number=0
for state_file in "$USERS" "$GAMES" "$COLLECTION"; do
    if [[ -f "$state_file" ]]; then
        ((state_count += 1))
    fi
done

if (( state_count == 0 )); then
    for seed in current-users.txt available-games.txt game-collection.txt; do
        if [[ ! -f "$SEED_DIR/$seed" ]]; then
            echo "Error: missing initial database $SEED_DIR/$seed" >&2
            exit 1
        fi
    done
    for pair in \
        "current-users.txt:$USERS" \
        "available-games.txt:$GAMES" \
        "game-collection.txt:$COLLECTION"; do
        source_name="${pair%%:*}"
        target="${pair#*:}"
        awk '$1 == "END" { print "END"; found = 1; exit } { print }
             END { if (!found) print "END" }' \
            "$SEED_DIR/$source_name" > "$target"
    done
elif (( state_count != 3 )); then
    echo "Error: backend database is incomplete; refusing to initialize over existing state." >&2
    exit 1
fi

TEMP_DIR="$(mktemp -d "$BACKEND_DIR/.daily.XXXXXX")"
cleanup() {
    rm -rf -- "$TEMP_DIR"
}
trap cleanup EXIT

TRANSACTIONS="$TEMP_DIR/transaction.txt"
: > "$TRANSACTIONS"

run_frontend() {
    local transaction_part="$1"
    shift
    "$FRONTEND" "$USERS" "$GAMES" "$COLLECTION" "$transaction_part" "$@"
    if [[ ! -s "$transaction_part" ]]; then
        echo "Error: Front End produced no transactions; log out before ending each session." >&2
        exit 1
    fi
    cat "$transaction_part" >> "$TRANSACTIONS"
}

if (( $# == 0 )); then
    run_frontend "$TEMP_DIR/frontend-transactions.txt"
else
    for input_file in "$@"; do
        if [[ ! -f "$input_file" ]]; then
            echo "Error: session input file not found: $input_file" >&2
            exit 1
        fi
        part="$TEMP_DIR/session-$((++session_number)).txt"
        run_frontend "$part" < "$input_file"
    done
fi

"$PYTHON" "$BACKEND_DIR/main.py" \
    "$USERS" "$GAMES" "$COLLECTION" "$TRANSACTIONS" \
    "$TEMP_DIR/new-current-users.txt" \
    "$TEMP_DIR/new-available-games.txt" \
    "$TEMP_DIR/new-game-collection.txt"

mv -- "$TEMP_DIR/new-current-users.txt" "$USERS"
mv -- "$TEMP_DIR/new-available-games.txt" "$GAMES"
mv -- "$TEMP_DIR/new-game-collection.txt" "$COLLECTION"

echo "Daily transactions applied; backend databases updated."
