# thornbury-stock-count - build plan

Domain: manufacturing. Created by builder/new_task.py.

Do these in order. Each step is cheaper than the one after it.

## 1. Read before designing
- `python3 -I builder/kb.py rules` - the hard rules, from source.
- The domain example in `guide/Project Sheet Happens Examples by Domain.md` (manufacturing). Read it, do not copy it.
- Failure-Mode Guide: "What the agents' checks don't cover" and A4 "Patterns that don't work".

## 2. Research real traps (REQUIRED before building)
Web-search real manufacturing projects for mistakes that became audit findings. For each
candidate trap record: the source link, the real mistake, the trap it becomes, and the
proof that keeps it fair. Say which sources were only read as summaries.

## 3. Settle the structure before building anything
Edit `lattice_spec.json`, then:

    python3 -I builder/score_lattice.py tasks/thornbury-stock-count/lattice_spec.json

If no passing band exists, change the structure now. This costs a second; finding out
from a mirror check costs an hour.

Structure rules that have already been paid for:
- At most 2 free lines. Five free lines put a floor of .29 under every try (LESSONS.md section 2).
- At most 1 line needing every trap at once. Four of them flattened the lattice on the trial task.
- Traps mainly from VALUES. At most ONE formatting trap, a whole row on a small lookup table.
- Unequal, independent line groups, so missing one trap does not cost the same as missing another.

## 4. Build
`design.py` -> `emit_xlsx.py` -> `workbook.xlsx`; then `prompt.md`, `rubric.json`,
`reference.md` (golden), `trap_answer.md`, `mirror_score.json`.

## 5. Free gates - run until clean
    python3 -I builder/autopass.py tasks/thornbury-stock-count

## 6. Paid checks - only on the user's explicit go-ahead
    builder/mirror_check.sh workbook.xlsx prompt.md tasks/thornbury-stock-count/mirror_score.json <out_dir> 1
    builder/mirror_check.sh workbook.xlsx prompt.md tasks/thornbury-stock-count/mirror_score.json <out_dir> 6
    python3 -I builder/cost.py <out_dir>

Mirror pass = mean < 0.6, spread > 0.1, at most 1 of 6 tries at 1.00.

## 7. After a settled live check
Add a row and a lesson to `LESSONS.md`, and run `builder/live_compare.py ... --save`.
