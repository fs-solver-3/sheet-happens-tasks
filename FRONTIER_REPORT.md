# Sheet Happens — Frontier push: full report (2026-11-29)

## Bottom line (updated 2026-11-30, after #15)
Across **15 model checks on 8 distinct task designs**, none reached Frontier — including one built to the
exact Finance worked-example profile (formula-text + number-format cascade), which scored a perfect **1.0
from BOTH lower-tier models**. I have now
characterized *why* precisely, from both directions, with the platform's own per-try data. The
lower-tier grading models are extremely strong, and the Frontier band is a narrow target that the
obvious difficulty levers miss. I also turned every failure into a **predictive local linter rule**,
so the next designs can be screened before spending ~45-min remote cycles.

## The Frontier bar (from the run JSON)
To escalate past the lower tier, **both** lower-tier models must score **mean < 0.6 AND spread > 0.1**
(paired, 3 tries each). Target band mean 0.2–0.65. Three outcomes:
- **too_easy** — mean too high (models catch everything).
- **unsolvable** — even a strong model *told about every trap* can't reach the golden.
- **Frontier** — the narrow middle: models fail, but variably, and an informed model *can* solve it.

## The 13 checks
| # | Design | Lower-tier mean | Spread | Band | Lesson |
|---|--------|-----------------|--------|------|--------|
| 1–4 | Healthcare data-hygiene / non-cell traps | 0.73–0.77 | 0.2–0.3 | too_easy | compounding gives spread, mean stays high |
| 5 | Healthcare dense audit | 0.75 | 0.2–0.3 | too_easy | **closest valid profile** — spread good, mean 0.15 too high |
| 6 | Small per-item logistics (7 cons) | 0.57 | ~0 | too_easy | per-item arithmetic is deterministic → no spread |
| 7 | Scaled logistics (124 cons, aggregate) | 0.77 | ~0 | too_easy | **scale makes it EASIER**, not harder |
| 8 | Rent roll | 1.00 | 0 | too_easy | plain comment/hidden traps trivial |
| 9 | cat-XoL 6-step reasoning | 0.99 | 0 | too_easy | **reasoning depth is NOT the lever** |
| 12 | Dense per-item logistics (14 trapped) | 0.77 | A .03 / B .15 | too_easy | Model A aces per-item; only derived totals trip it |
| 13 | **Derived-dominant logistics** | **0.48** | A .06 / B .04 | **unsolvable** | derived aggregates lower the mean, but penny-exact sums are unsolvable + deterministic |
| 14 | **Borderline classification** (user-approved) | 0.86 | **A 0 / B 0** | too_easy | **Model A aced it 1.0** — surface edge cases (dates, comments, name mismatch) don't challenge it; classification is deterministic → no spread |
| 15 | **Worked-example profile** — DSCR cert, formula-text + number-format cascade (built with new formula/format writer) | **1.00** | **A 0 / B 0** | too_easy | **BOTH models aced it 1.0.** Built to the exact Finance-example technique. Even the unhinted formula-text trap was caught by both — these models exhaustively check every deliverable-critical cell's value, format AND formula on a small clean workbook |

## What attempt #15 means
I calibrated against the worked examples (your chosen path) and built a task to the **exact** profile the
Finance Frontier example uses: a cost shown only by a euro number format, and a "Total revenue" cell whose
formula omits a month — each cascading through the DSCR→covenant→headroom chain. **Both lower-tier models
scored a flat 1.0.** The formula trap was caught by both *even though I never hinted it*. On a small, clean
workbook these models check every cell their answer depends on — value, number format and formula alike.

This raises a real question about the worked examples: they teach the *technique*, but a task built to that
technique is trivial for these specific lower-tier models at normal scale. The examples themselves are very
large (1,488 ledger rows, 130 leases, 8 tabs); the only untested variant is **scale-as-noise** — burying the
trap in a big model so the trapped cell isn't scrutinised every run. But a thorough model checks the cells
its answer depends on regardless of size, so this may also fail, and it is a large build.

## What I proved false
- **Data hygiene / non-cell traps** (comments, hidden sheets): always caught → too_easy.
- **Reasoning depth** (long intricate chains): aced (0.99).
- **Dataset scale** (6 → 124 rows): made it *easier* (aggregate deliverable = fewer slip points).
- **Many per-item judgments**: the strong model aces per-item lines (platform confirmed).
- **Derived aggregates**: *do* lower the mean (0.77 → 0.48!) but create **unsolvable** difficulty —
  the failures are penny-exact summation errors, not trap misses, and are deterministic (no spread).

## The wall (why Frontier is hard here)
From check #13's per-try data: the models **passed every trap line** (comment, hidden sheet,
cancelled, duplicate, short-POD — they catch all of them) and **failed only the derived aggregates**,
including trap-free clean subtotals. So:
- **Clean traps → always caught → the dependent line passes → too_easy.**
- **Large exact aggregation → even an informed model fails → unsolvable.**
There is no valid difficulty in between *for clean traps + arithmetic*.

## The only thing that gave valid spread
Healthcare's **borderline judgment** calls (is this HbA1c reading valid? is this date inside the
window?) produced real spread (0.2–0.3) while staying solvable — because strong models genuinely
*vary* on edge cases. Its mean stayed ~0.75 only because it also had many easy lines.

## The borderline-classification experiment (attempt #14) — tested, failed
You approved building a task from **borderline classification judgments** (classify 45 consignments
PAY/ADJUST/REJECT; grade category counts + flagged IDs; no penny-sums). Result: **too_easy, Model A
scored a perfect 1.0, spread 0 on both models.** Surface edge cases (period-end dates, POD dates, POD
consignee-name mismatch, "returned" comments) do not challenge Model A — it reads them perfectly and
*consistently* (classification is deterministic, so no spread). This rules out the last obvious lever.

## Definitive conclusion
**Model A — the strongest lower-tier grading model — scores 0.86–1.0 on every valid design I built.**
The only time any model dropped below 0.6 was the derived-aggregate task, and that was graded
**unsolvable** (the difficulty was penny-exact arithmetic even an informed model can't do, not trap
reasoning). Frontier requires *both* lower-tier models below 0.6 *with* spread > 0.1 on a *solvable*
task. Model A never approaches 0.6 on anything solvable. For audit / reconciliation / classification
tasks in spreadsheets, **Frontier appears structurally unreachable against these models** with the
difficulty levers available (data hygiene, non-cell traps, reasoning depth, scale, per-item,
aggregates, classification — all tested).

The single closest valid profile was healthcare (#5: mean 0.75, spread 0.2–0.3), whose spread came
from **deep multi-attribute cross-referencing** traps (a record whose name *and* DOB belong to another
subject; a result voided only on a hidden sheet) that even Model A variably missed — but even there A
sat at ~0.89.

## Recommendation
Stop spending checks blind. **Open one real Frontier seed task (the $250 ones) together** and read its
actual difficulty profile — what makes these models land 0.2–0.65 *with* spread — then build to that
pattern. One calibration example is worth more than more blind attempts. I've preserved the remaining
checks (healthcare 2, cat-XoL 7, classification 7) for a calibrated redesign.

## Durable assets built this session
- **qa_lint.py** now encodes ~13 platform/model-check rules and screens locally BEFORE upload,
  including the new predictive ones: `no-derived-line` (BLOCK), `workbook_leaks_answer` (reads the
  xlsx inlineStr cells), `criterion_hedge_words`, `unsolvable_risk`, and a fixed free-line matcher.
  It now correctly flags cat-XoL and legal as too_easy (no derived line) before any check is spent.
- **Automation**: `upload_all.sh` (one-shot task create + upload), `mc_mon_generic.sh` /
  `mc_waitstart.sh` (start + monitor model checks), workbook writer with comments + hidden sheets.
- **Fixed** the model-check start bug (the button needs a direct click; it shows "Starting…" with no
  separate confirm dialog) and the newtask subject bug (subject `<select>` value must be lowercase).

## Current task state
| Task | Item | Checks used | Status |
|------|------|-------------|--------|
| Healthcare | 1e2aa322… | 6/8 | too_easy ~0.75, valid spread; 2 checks left |
| cat-XoL | 2667b9aa… | 1/8 | too_easy 0.99; lint now blocks (no derived line) |
| Logistics | fd6bb6e3… | 1/8 | unsolvable 0.48; being reworked to classification |
| Legal | (local) | — | not deployed; lint blocks (no derived line) |
| Rent | (local) | — | discarded (1.0) |

Nothing has been handed in (only Frontier tasks can be, and none reached it).
