#!/bin/sh
# The weekly board sweep, safe to run unattended (scripts/schedule.py installs it as a weekly job).
#
#   scripts/weekly-sweep.sh
#
# 1. Sweeps the boards into jobs/sweep-latest.json and writes the dated snapshot in jobs/snapshots/.
# 2. If there are two snapshots, writes the hiring signals between the last two to
#    jobs/hiring-signals-latest.md.
# 3. Appends a line to jobs/logs/weekly-sweep.log.
#
# The titles it looks for are the ones in jobs/target-roles.json; without that file the sweep stops and logs
# a failure. It reads public job boards only. It scores nothing, records nothing in the tracker, and sends
# nothing; the weekly round ("Run this week's round") picks up jobs/sweep-latest.json from there.
set -u
cd "$(dirname "$0")/.." || exit 1
PY="${PYTHON:-python3}"
mkdir -p jobs/logs
LOG=jobs/logs/weekly-sweep.log
stamp() { date "+%Y-%m-%d %H:%M"; }

if "$PY" -I scripts/sweep-boards.py jobs/sweep-latest.json 2>jobs/logs/weekly-sweep-last.txt; then
  n=$(tail -n 3 jobs/logs/weekly-sweep-last.txt | sed -n 's/^\([0-9][0-9]*\) .*written to.*/\1/p')
  echo "$(stamp) sweep ok: ${n:-?} matching postings in jobs/sweep-latest.json" >>"$LOG"
else
  echo "$(stamp) sweep FAILED; see jobs/logs/weekly-sweep-last.txt" >>"$LOG"
  exit 1
fi

if [ "$(ls jobs/snapshots/*.json 2>/dev/null | wc -l)" -ge 2 ]; then
  if "$PY" -I scripts/hiring-signals.py >jobs/hiring-signals-latest.md 2>>jobs/logs/weekly-sweep-last.txt; then
    echo "$(stamp) hiring signals written to jobs/hiring-signals-latest.md" >>"$LOG"
  else
    echo "$(stamp) hiring signals failed; see jobs/logs/weekly-sweep-last.txt" >>"$LOG"
  fi
fi
if [ -f jobs/watchlist.txt ]; then
  if "$PY" -I scripts/careers-watch.py jobs/watchlist.txt --out jobs/watchlist-latest.json 2>>jobs/logs/weekly-sweep-last.txt; then
    echo "$(stamp) watched careers pages written to jobs/watchlist-latest.json" >>"$LOG"
  else
    echo "$(stamp) careers watch failed; see jobs/logs/weekly-sweep-last.txt" >>"$LOG"
  fi
fi

if "$PY" -I scripts/untracked.py jobs/sweep-latest.json $( [ -f jobs/watchlist-latest.json ] && echo jobs/watchlist-latest.json ) >jobs/untracked-latest.txt 2>>jobs/logs/weekly-sweep-last.txt; then
  echo "$(stamp) $(head -n 1 jobs/untracked-latest.txt) List in jobs/untracked-latest.txt" >>"$LOG"
fi
tail -n 3 "$LOG"
