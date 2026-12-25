# Sheet Happens task builder

Local, one-command tooling to build a Sheet Happens task that can pass — the 90% of the
work that isn't clicking in the Desk. The browser steps (upload, model check, Hand in) stay
manual, by AfterQuery's rules and because their checkpoint blocks automating them.

Grounded in `../METHOD.md` (the AQ-SHEET-02220 post-mortem) and the official guides recovered
to `../guide/` (Trial Instructions, Failure-Mode, Examples by Domain, Data Studio).

## Environment

This box has no pip and no system node. Both are installed locally:

```bash
export PATH="$HOME/.local/node/bin:$PATH"          # node 20 (for any browser scripts)
export PYTHONPATH="$HOME/.local/lib/python3-extra" # openpyxl 3.1.5 + et_xmlfile
```

## Tools (built, tested)

| Script | What it does | Status |
|---|---|---|
| `score_lattice.py` | Enumerates every score an agent can reach from your rubric's trap structure and tests the tier bars it imports from `bars.py`. Tells you *before building* whether a passing band exists and how wide. | ✅ reproduces AQ-SHEET-02220 lattice (self-test PASS) |
| `gate_lint.py <bundle>` | Runs every locally-checkable §6.1 submission gate: char limits, rubric shape (15–50, one must-pass, weights≥5), trap families/channels against the official codes, ≤25 evidence cells, no golden number in the prompt, workbook ≥3 tabs, `<strike val="0">` guard, **any strikethrough at all (cell font or partial rich text) blocks — struck-through traps banned since 2026-12-07**, `fullCalcOnLoad` guard, date-format guard. | ✅ validated on `examples/finance_demo` |
| `autopass.py <task-dir>` | Runs every free gate in cost order (lattice → gate_lint → qa_lint → recalc → pictures) and stops at the first blocking failure, so a task is never sent to a paid sim while something free still fails. Times each stage into `runlog.jsonl`. Never starts a sim or mirror check. `--all` to see everything, `--dry-run` for the plan. | ✅ run on `examples/finance_demo` |
| `kb.py search <words>` | Searches LESSONS.md, METHOD.md, this README, FRONTIER_REPORT.md, the memory notes and the official guides, chunked by heading, and returns only the matching passages with their source. The corpus is 56 files / 496 KB ≈ 126k tokens to read whole (CLAUDE.md included, so the "where each result gets written" routing is searchable). `kb.py rules` prints every hard rule from source; `kb.py sources` lists the corpus. | ✅ |
| `new_task.py <name> --domain <d>` | Scaffolds `tasks/<name>/` in the convention the finished tasks converged on (lattice_spec, rubric + rubric_spec, mirror_score, prompt, reference, trap_answer) plus a `PLAN.md` of the ordered build steps, then runs the lattice on the stub so the structure is tested before anything is built. | ✅ |
| `bars.py` | **The one place every score bar is written down** — live tier bars, the mirror pass bar, the single-try reading, the spread formula. `score_lattice.py` and `mirror_gate.py` import from it, so a number changes in one file and both tools follow. `python3 -I builder/bars.py` prints them all with their source. | ✅ |
| `cost.py <path>` | Token and wall-clock cost of any run, read from the usage records already in Claude transcripts — a mirror `out_dir` (per try and total), a transcript folder, or `--session` for this project's own sessions. Nothing else measured what a round of hardening costs. | ✅ |

## Mirror check (local copy of the live model check) — any session

`mirror_check.sh <workbook.xlsx> <prompt.md> <task>/mirror_score.json <out_dir> [n=6]`

- 6 Opus tries (`claude -p`, ORDINARY/default effort since 2026-12-02 (user rule; was effort max), generic
  OpenHands-style agent instruction), each given ONLY the
  prompt with the workbook at `app/workbook.xlsx`; terminal + image-viewing Read, openpyxl + Pillow 13
  (`~/.local/lib/python3-extra`). Engine: `platform_sim.sh` (options: tries, model, effort, agent).
- Calibrated on Fellgate v12: mean 0.78, 2 of 6 tries at 1.00 = live mid-tier model A (1.0/0.33/1.0).
- **Pass: the bar is in `bars.py` — `python3 -I builder/bars.py` prints it.** `mirror_gate.py` imports it, so the printed bar and the enforced bar cannot drift apart.
- **DEFAULT (user, 2026-12-02, all tasks): 6 tries, private folders, MEDIUM effort.** Medium is fixed in `mirror_check.sh`
  and no longer follows the Claude setting. "Ordinary/default effort" below means medium.
- **LOCAL TEST RULE (user, 2026-12-02, all tasks): every try runs in its own private folder.** `platform_sim.sh`
  starts each try through `isolate.sh` (bwrap): empty `/tmp` and home, only its own `/tmp/app/workbook.xlsx`. It
  cannot see the project, other sessions, other tries or old transcripts, and it refuses to run without bwrap. Never
  bypass it. Transcripts are saved in `<out_dir>/tN/transcript/`.
- **Use a new `out_dir` name for every check (user, 2026-12-02).** A folder that is not empty is refused before anything
  is written, so old answers are never overwritten. A stopped check also needs a new name.
- `out_dir` must be OUTSIDE `/home/desktopuser/Work` (use your session scratchpad), or it refuses —
  solvers started inside the project would see project memory.
- Scoring: each task writes a `mirror_score.json` (rubric lines in order) scored by `mirror_score.py`.
  Example: `../tasks/dscr-certificate/mirror_score.json`. Line kinds: `{"label","value","tol"}`,
  `{"regex","equals"}`, `{"regex","value","tol"}`, plus (2026-12-02) `{"present": re}`,
  `{"near": [id_re, how_re], "window": n, "unless": re}` for patient-level trap lines (strict like the
  live grader: the answer must name the item AND its handling) and `{"absent": re}`; kinds can be combined.
  Patient-level example: `../tasks/dm-coverage-audit/mirror_score.json` (39 lines, golden 1.00, trap test 0.10).
- Live calibration (DM coverage v10b, model check #2 = Frontier): live frontier B .08/.26/.08, frontier C
  .56/1.00/1.00 (C caught the struck Definitions rules 2 of 3), mid B .08–.13, lower .10–.36. Local
  normal-effort Opus (strict scorer) .26/.36/.28/.49, struck rules caught 0 of 4 -> normal effort is
  weaker than live frontier C on strikethrough. The user nonetheless set the mirror check to ordinary effort
  (2026-12-02); for a max-effort run call `platform_sim.sh ... 6 opus max 1` directly.
- **Gate output (2026-12-03):** `mirror_gate.py` judges on EXACT scores (it rebuilds lines passed / lines from the failed
  list when a scorer prints 2 decimals). Rounded scores had shown three false PASSes at spread 0.0996. It also prints advice
  that never changes the gate: result without the top/bottom try (FRAGILE), number of miss patterns, and which lines change.
  Task scorers should print 4 decimals.
- **After a live check:** save the settled `host.evalStatus` run (no tokens) and run
  `live_compare.py <live.json> <mirror scores.txt> --task T --version vN --effort medium --save`. It shows which models
  qualify, mirror vs frontier mean, and the lines where they differ, and adds a row to `calibration.jsonl`.
- Live calibration (Calder, medium, private folders): v10 mirror 12 tries mean .26 vs live frontier 9 tries .24 (too_hard);
  v21 mirror .37 / SD .18 vs live frontier .38 (2 finished models, all tries SD .15) = **FRONTIER** (one model .18/.55/.55,
  mean .42, SD .21). Mean matched within .06 both times. Spread did not: live needs it inside ONE model, and 4 of 5 finished
  frontier models had SD of .05 or less (rounded). A frontier model may not finish its tries; it then does not count, so plan for 2, not 3.
  Two versions of one task only: Fellgate v14 shows a mirror pass can still miss the live mid tier.
- Slow (~15–60 min) and costly: run ONLY when the user commands it.
- **Every result must state the effort applied (user, 2026-12-02)**, e.g. "ordinary (medium)". Printed at the end and saved in
  `<out_dir>/effort.txt`; for old runs use `mirror_effort.py <transcript folder>`.
- **Report when it ends (user rule, all tasks):** each try's score, the mean (with spread, count of 1.00 tries
  and gate PASS/FAIL), and per try which rubric lines passed/missed and which traps were caught/missed.

## Picture check

`picture_check.py <task-dir> [--out dir]` — for picture traps: the evidence sheet really carries a picture (evidence may list several comma-separated refs; it passes if any ref's sheet holds a picture — fixed 2026-12-06, it used to read the whole list as one sheet name and block falsely)
(read from the raw xlsx), it decodes with Pillow, it is readable (≥500 px short side, not shrunk below 70%),
no cell/comment/sheet name points at it, and every image is saved so the builder VIEWS it and confirms the
decisive figures match the golden (no OCR on this box). Also runs as `qa_lint.py` rule 14.

## Recalculation check

`recalc_gate.py <workbook.xlsx>` — headless LibreOffice recalculates every formula cell and compares it with
the saved value, printing `'Sheet'!C22: saved X, recalculates to Y` like the platform's pre-check.
Also runs automatically as `qa_lint.py` rule 13 (blocking).

## Tools (planned — build against a real task)

- `build_workbook.py` — deterministic `.xlsx` from a task spec, with the strike / date-format /
  `fullCalcOnLoad` guards baked in so `gate_lint` passes clean.
- `verify_from_workbook.py` — re-derive the golden answer from the saved file alone (values,
  strikethrough, comments), the check METHOD.md calls the important one.
- `bake_cached_values.py` / `check_recalc.py` — write computed values, confirm no error cells.

## Task bundle format

A task is a directory (see `examples/finance_demo/`):

```
prompt.txt            your own writing — the colleague's request
golden.txt            the golden answer in the exact deliverable format
trap_answer.txt       the trap test answer (falls for the traps)
rubric.json           [{text, tolerance, source, weight, must_pass}]
traps.json            [{id, what, wrong_answer, evidence[], family, channel, recipe}]
workbook.xlsx         the file the agent receives
golden_figures.json   {label: number} — for the no-leak check
```

## Official codes (from the recovered Trial Instructions)

**Trap families:** wrong-source · decoy-value · excluded-candidate · hidden-member ·
non-cell-fact · unit-or-basis · withheld-figure · either-or-rule · aggregation ·
formula-semantics · dirty-data · hidden-state · superseded-content · format-and-other

**Evidence channels:** cell-value · formula-text · cell-comment · header-comment ·
hidden-row-col · filtered-row · embedded-image · image-only-sheet · pasted-email ·
defined-name · number-format-masked · colour-as-rule · footnote-cell · pasted-web-page ·
hidden-sheet · supporting-file

## What stays yours (AfterQuery rules)

The prompt, "Your review", hours and the AI-use note must be your own writing (the Desk's
AI-detection gate enforces it). You run the model check and click Hand in. The builder never
touches the dashboard.

## reviewer_note.sh — reviewer-note states (posting: use the page)
**User rule 2026-12-07: add notes by clicking through the Checks panel, not with this script.** Use `list` to read states.
`builder/reviewer_note.sh <itemId> list` prints each non-pass check: `waived` = a note is saved ("Acknowledged for this version"), `warn` = no note held.
`builder/reviewer_note.sh <itemId> <check> <note-file>` saves one note through `host.checkOverride {taskId, check, reason}` — the exact call the card's "Keep the note" button makes — then lists again. `<check>` is the key without the `advisory:` prefix (e.g. `warn_rubric_set`, `warn_rubric_padding`, `warn_workbook_generated`, `warn_workbook_size_profile`, `warn_workbook_typed_calculations`).
`warn_workbook_verify` is **refused by the server** (`code: Refused`), even though the page says "Your note is kept". That card can't hold a note. Do not run this tool while Check everything, workbook verify or a model check is running. Any task edit clears saved notes, so save them again after each upload.

## writing_check.sh — live "own words" check without Check everything
`builder/writing_check.sh <itemId> <prompt|reference|aiUse> <file>` sends the text to the Desk's `host.writingCheck` (the call the Instruction tab makes after an edit) and prints GREEN (`clear`) or AMBER (`flagged`, "reads as AI-written"). Nothing is saved on the Desk, so it can be run on drafts before uploading.
