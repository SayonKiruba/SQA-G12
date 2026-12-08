#!/usr/bin/env bash
# weekly.sh - five simulated days of operation (Phase 6)
#
# Runs daily.sh five times, once per folder sessions/day1 ... sessions/day5.
# Day 1 starts from data/initial/; every later day starts from the master files
# the previous day's Back End run wrote. Results are saved in weekly_output/dayN/.
#
# Usage:  ./weekly.sh [-i DAY]
#   -i DAY   run that day (1-5) interactively instead of from its session files
#            (you type the sessions yourself; answer y/N to run more sessions).
set -euo pipefail

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
DAILY="$ROOT_DIR/daily.sh"
SESSIONS_DIR="$ROOT_DIR/sessions"
STATE_DIR="$ROOT_DIR/weekly_state"
OUTPUT_DIR="$ROOT_DIR/weekly_output"
INTERACTIVE_DAY=0

while getopts ":i:h" opt; do
    case "$opt" in
        i) INTERACTIVE_DAY="$OPTARG" ;;
        h) sed -n '2,12p' "${BASH_SOURCE[0]}" | sed 's/^# \{0,1\}//'; exit 0 ;;
        *) echo "Usage: $0 [-i DAY]" >&2; exit 2 ;;
    esac
done
if ! [[ "$INTERACTIVE_DAY" =~ ^[0-5]$ ]]; then
    echo "weekly.sh: -i needs a day from 1 to 5" >&2; exit 2
fi

# start the week from the initial files, with no leftovers from an earlier week
rm -rf "$STATE_DIR" "$OUTPUT_DIR"
mkdir -p "$OUTPUT_DIR"

for day in 1 2 3 4 5; do
    echo "################ DAY $day ################"
    if (( day == INTERACTIVE_DAY )); then
        "$DAILY" -s "$STATE_DIR" -o "$OUTPUT_DIR/day$day"
    else
        shopt -s nullglob
        inputs=("$SESSIONS_DIR/day$day"/*.inp)
        shopt -u nullglob
        (( ${#inputs[@]} > 0 )) || { echo "weekly.sh: no session files in sessions/day$day" >&2; exit 1; }
        "$DAILY" -s "$STATE_DIR" -o "$OUTPUT_DIR/day$day" "${inputs[@]}"
    fi
done
echo "Week complete. Daily results are in $OUTPUT_DIR/day1 ... day5"
