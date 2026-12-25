#!/usr/bin/env python3
"""new_task.py - start a task with the shape the harness already expects.

Task folders grew ad hoc, so the tools disagree about filenames and schemas and
each new task re-invents the layout. This writes the convention the finished
tasks converged on, with stubs valid enough that autopass.py runs on day one,
and it puts the lattice spec first: the structure can be rejected in a second,
before any workbook exists.

Usage:
    new_task.py <name> --domain healthcare
    new_task.py <name> --domain logistics --at /path/to/dir
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# measured catch rates, METHOD.md section 3 / LESSONS.md section 3
CATCH = {"comment": 0.78, "value": 0.39, "format": 0.06}

LATTICE = {
    "_comment": "Fill this in BEFORE building. score_lattice.py says whether a "
                "passing band exists. free = lines met whenever the basic work is "
                "right; keep it to 2 or fewer. 'all' = lines needing every trap at "
                "once; keep it at 0 or 1 (LESSONS.md section 2).",
    "traps": ["value-a", "value-b", "format-row"],
    "lines": {"free": 2, "value-a": 5, "value-b": 4, "format-row": 6, "all": 1},
    "catch_prob": {"value-a": CATCH["value"], "value-b": CATCH["value"],
                   "format-row": CATCH["format"]},
}

RUBRIC = {"criteria": [
    "Gives <metric> as <value> and no other figure for it.",
    "The answer table shows <metric> as <value> and no other figure for it.",
]}

RUBRIC_SPEC = [{"type": "answer", "trap": None}, {"type": "trap", "trap": "value-a"}]

MIRROR_SCORE = {
    "_comment": "One entry per rubric line, in rubric order. Kinds: "
                "{label,value,tol} | {regex,equals} | {regex,value,tol} | "
                "{present:re} | {absent:re} | {near:[id_re,how_re],window,unless}. "
                "Print 4 decimals (builder/README.md).",
    "lines": [{"label": "<metric>", "value": 0, "tol": 0.5}],
}

PLAN = """# {name} - build plan

Domain: {domain}. Created by builder/new_task.py.

Do these in order. Each step is cheaper than the one after it.

## 1. Read before designing
- `python3 -I builder/kb.py rules` - the hard rules, from source.
- The domain example in `guide/Project Sheet Happens Examples by Domain.md` ({domain}). Read it, do not copy it.
- Failure-Mode Guide: "What the agents' checks don't cover" and A4 "Patterns that don't work".

## 2. Research real traps (REQUIRED before building)
Web-search real {domain} projects for mistakes that became audit findings. For each
candidate trap record: the source link, the real mistake, the trap it becomes, and the
proof that keeps it fair. Say which sources were only read as summaries.

## 3. Settle the structure before building anything
Edit `lattice_spec.json`, then:

    python3 -I builder/score_lattice.py {dirname}/lattice_spec.json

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
    python3 -I builder/autopass.py {dirname}

## 6. Paid checks - only on the user's explicit go-ahead
    builder/mirror_check.sh workbook.xlsx prompt.md {dirname}/mirror_score.json <out_dir> 1
    builder/mirror_check.sh workbook.xlsx prompt.md {dirname}/mirror_score.json <out_dir> 6
    python3 -I builder/cost.py <out_dir>

Mirror pass = mean < 0.5, spread > 0.1, at most 1 of 6 tries at 1.00 (bars: builder/bars.py).

## 7. After a settled live check
Add a row and a lesson to `LESSONS.md`, and run `builder/live_compare.py ... --save`.
"""

FILES = {
    "lattice_spec.json": lambda **k: json.dumps(LATTICE, indent=1),
    "rubric.json": lambda **k: json.dumps(RUBRIC, indent=1),
    "rubric_spec.json": lambda **k: json.dumps(RUBRIC_SPEC, indent=1),
    "mirror_score.json": lambda **k: json.dumps(MIRROR_SCORE, indent=1),
    "prompt.md": lambda **k: "<the colleague's own words. No golden figure. Say where "
                             "the answer goes: 'in your reply'.>\n",
    "reference.md": lambda **k: "# Golden answer\n\n<one defensible figure per rubric line>\n",
    "trap_answer.md": lambda **k: "# What a try that falls for every trap produces\n",
    "PLAN.md": lambda **k: PLAN.format(**k),
}


def main(argv):
    if not argv or argv[0].startswith("-"):
        sys.exit(__doc__)
    name = argv[0]
    domain = argv[argv.index("--domain") + 1] if "--domain" in argv else "<domain>"
    at = argv[argv.index("--at") + 1] if "--at" in argv else os.path.join(ROOT, "tasks", name)
    at = os.path.abspath(at)

    if os.path.exists(at) and os.listdir(at):
        sys.exit("refusing: %s exists and is not empty" % at)
    os.makedirs(at, exist_ok=True)

    dirname = os.path.relpath(at, ROOT)
    for fn, maker in FILES.items():
        open(os.path.join(at, fn), "w").write(maker(name=name, domain=domain, dirname=dirname))
    print("created %s" % dirname)
    for fn in sorted(FILES):
        print("  %s" % fn)

    print("\nlattice on the stub structure:\n")
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "score_lattice.py"),
                    os.path.join(at, "lattice_spec.json")], cwd=ROOT)
    print("\nNext: read %s/PLAN.md and do step 1." % dirname)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
