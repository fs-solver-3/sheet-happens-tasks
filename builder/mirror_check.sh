#!/bin/bash
# mirror_check.sh — the "mirror check": local stand-in for the platform's live model check.
# = platform_sim.sh with Opus at MEDIUM effort + the generic agent instruction, 6 tries,
#   each in its own private folder. This is THE DEFAULT (user, 2026-12-02, all tasks); fixed here, not taken from settings.
#   (User rule 2026-12-02: ordinary effort replaces the earlier 'effort max' calibration, which caught
#    every whole-row strike/format trap and was stricter than the live tiers.)
# Usage: mirror_check.sh <workbook.xlsx> <prompt.md> <mirror_score.json|scorer.py> <out_dir> [n_tries=6]
#   Works from any session. out_dir must be OUTSIDE /home/desktopuser/Work (use your scratchpad).
#   Takes ~10-45 min and spends Opus tokens: run ONLY on the user's command.
#   Pass: the bar is in builder/bars.py (print it: python3 -I builder/bars.py). mirror_gate.py,
#   which platform_sim.sh runs at the end, imports it and prints GATE PASS/FAIL on exactly that bar.
#   RESULT RULE (user, 2026-12-02, all tasks): every result must say which effort was applied, per check and
#   really used per try (printed at the end, saved in <out_dir>/effort.txt). "Ordinary" means medium.
#   Never write only "ordinary": write "ordinary (medium)".
#   Before trusting the gate, drop any try whose answer is a usage-limit message ("hit your ... limit").
exec "$(dirname "$0")/platform_sim.sh" "$1" "$2" "$3" "$4" "${5:-6}" opus medium 1
