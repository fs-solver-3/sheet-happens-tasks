# Sheet task work

Before building or hardening any task in this folder, read and follow:
`/home/desktopuser/.claude/projects/-home-desktopuser-Work-sheet/memory/pre-task-guide.md`

Also read the shared lessons file `/home/desktopuser/Work/sheet/LESSONS.md`. After every settled live model check, add a row to its log and a short general lesson.

Four entry points, so you neither re-read the whole corpus nor pay for a check the free gates would have failed:

- `python3 -I builder/kb.py search <words>` — find the passage instead of reading 496 KB. `kb.py rules` lists every hard rule from source.
- `python3 -I builder/new_task.py <name> --domain <d>` — scaffold a task in the shape the harness expects, lattice spec first. Then follow its `PLAN.md`.
- `python3 -I builder/autopass.py <task-dir>` — run every free gate in cost order, stopping at the first failure. Costs no tokens. Do this until clean *before* asking to run a sim.
- `python3 -I builder/cost.py <out_dir>` — what a run actually cost in tokens and time.

## Where each result gets written

Nothing counts as learned until it is in one of these. One fact, one home — do not copy it into a second place.

| What you have | Where it goes |
|---|---|
| **A settled live model check** | 1. raw settled `host.evalStatus` run → `tasks/<task>/live/`, with a copy of that version's mirror `scores.txt`. 2. `python3 -I builder/live_compare.py <live.json> <scores.txt> --task T --version vN --effort <e> --save` → appends `builder/calibration.jsonl`. 3. a row in `LESSONS.md` §1 and the general lesson under §2/§3/§4. 4. result + next step in the task's progress memory note. |
| **"Check everything" feedback** | Fix the task. A finding a *future* task could repeat → `LESSONS.md` §5. What you answered with a reviewer note, and which cards → the task's progress memory note. No log row: it is not a model check. |
| **Human reviewer feedback after approval** | `LESSONS.md` §7, as a general polish rule. |
| **A mirror-check result** | `tasks/<task>/mirror_score.json` stays the scorer; the scores go in the task's progress memory note (per-try, mean, spread, effort). Only a *generalisable* reason for the number goes to `LESSONS.md` §2/§3. Cost of the run: `cost.py <out_dir>`. |
| **Which traps worked, and how often** | `LESSONS.md` §3 table. Local and live catch rates in separate columns. |
| **Mirror-vs-live agreement** | `builder/calibration.jsonl` (numbers, via `live_compare.py --save`) and §4 (what it means). |
| **A rule the user gave you** | A memory note, `metadata: type: feedback`, with **Why:** and **How to apply:**, plus one index line in `memory/MEMORY.md`. Quote the user's words and date it. |
| **A tool's behaviour or how to run it** | `builder/README.md`. A gotcha about running things → `LESSONS.md` §6. |
| **This task's state** (version, Desk item id, what is left) | `memory/task-<name>-progress.md`. Nothing general here. |
| **Free-gate timings** | `builder/runlog.jsonl`, written by `autopass.py`. Nothing to do by hand. |

`LESSONS.md` is the only cross-task file: write it so a session on a different domain can use the line, and name the task only as the source. Memory progress notes are the opposite — task-only, never general advice.

Work only on the task assigned to your session. Mirror checks, uploads, "Check everything", model checks and hand-in still need the user's explicit go-ahead; the guide does not grant it, and neither does `autopass.py` (it never starts a sim).

If you were given a workbook to solve as a test, ignore this file and do not open the guide or any task folder.
