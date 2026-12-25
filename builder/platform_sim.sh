#!/bin/bash
# platform_sim.sh — local stand-in for the platform's mid-tier/frontier model check.
# Mirrors the platform harness seen in model-check transcripts: the solver gets ONLY the task prompt,
# the workbook sits as workbook.xlsx in its working folder ("app"), it has a terminal + file viewer
# (Read can display images), openpyxl is available. No hints, no project memory (runs from scratch dir).
#
# LOCAL TEST RULE (user, 2026-12-02): every try runs in its own private folder via isolate.sh; never bypass it.
# Usage: platform_sim.sh <workbook.xlsx> <prompt.md> <scorer.py> <out_dir> [n_tries=6] [model=opus] [effort=medium|high|max] [agent=0|1]
#   agent=1 appends a GENERIC OpenHands-style agent instruction (no task hints) to mimic the platform harness.
#   scorer = a task's mirror_score.json (scored by builder/mirror_score.py) OR a scorer.py that prints "<score> failed [...]".
#   out_dir MUST be outside /home/desktopuser/Work (e.g. your session scratchpad) so no project memory/CLAUDE.md leaks into the solver.
# Gate (user rules 2026-12-02 and 2026-12-07, all tasks): mean < 0.5, spread > 0.1, at most 1 try at 1.00. Bars: builder/bars.py.
set -u
WB=$1; PR=$2; SC=$3; OUT=$4; N=${5:-6}; M=${6:-opus}; EF=${7:-medium}; AG=${8:-0}
EXTRA=(); [ "$EF" != default ] && EXTRA+=(--effort "$EF")
[ "$AG" = 1 ] && EXTRA+=(--append-system-prompt "You are an autonomous agent working in a Linux sandbox with a terminal and a file viewer. Explore the files you are given thoroughly and verify your work before you give your final answer.")
HERE=$(cd "$(dirname "$0")" && pwd)
OUTABS=$(realpath -m "$OUT")
case "$OUTABS/" in /home/desktopuser/Work/*) echo "REFUSED: out_dir $OUTABS is inside the project; use your session scratchpad (sims would see project memory)"; exit 2;; esac
[ -f "$WB" ] && [ -f "$PR" ] && [ -f "$SC" ] || { echo "REFUSED: workbook, prompt or scorer not found"; exit 2; }
# New output folder for every check (user rule 2026-12-02): an existing folder must be empty, and .started claims it.
mkdir -p "$OUTABS" || exit 2
if [ -n "$(ls -A "$OUTABS")" ] || ! mkdir "$OUTABS/.started" 2>/dev/null; then
  echo "REFUSED: out_dir $OUTABS was already used; choose a new folder name (nothing was changed)"; exit 2; fi
WB=$(readlink -f "$WB"); PR=$(readlink -f "$PR"); SC=$(readlink -f "$SC"); OUT=$OUTABS
score(){ case "$SC" in *.json) python3 "$HERE/mirror_score.py" "$SC" "$1";; *) python3 "$SC" "$1";; esac; }
: > "$OUT/scores.txt"
run(){ k=$1; d=$OUT/t$k; mkdir -p "$d/app"; cp "$WB" "$d/app/workbook.xlsx"; cp "$PR" "$d/brief.txt"
  ( PYTHONPATH=/home/desktopuser/.local/lib/python3-extra timeout -k 10 2700 \
      "$HERE/isolate.sh" "$d" claude -p --model "$M" "${EXTRA[@]}" --allowedTools "Bash,Read,Write,Edit,Glob,Grep" < "$d/brief.txt" > "$d/answer.md" 2> "$d/err.txt" )
  echo "t$k $M $(score "$d/answer.md")" >> "$OUT/scores.txt"; }
for k in $(seq 1 "$N"); do run "$k" & done; wait
python3 "$HERE/mirror_gate.py" "$OUT/scores.txt"
# Every result must say which effort was used (user rule 2026-12-02): asked for, and really used (from transcripts).
{ echo "EFFORT asked: $EF (default = Claude setting); really used per try:"
  for k in $(seq 1 "$N"); do echo "  t$k $(python3 "$HERE/mirror_effort.py" "$OUT/t$k/transcript" | cut -d' ' -f2-)"; done; } | tee "$OUT/effort.txt"
echo ALLDONE >> "$OUT/scores.txt"
