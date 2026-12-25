#!/usr/bin/env python3
"""autopass.py - run the local harness in cost order and stop at the first real failure.

The harness checks existed but only as a prose list, so each session ran them by hand
and could skip one. This runs them cheapest-first: a stage that costs nothing rejects
a task before a stage that costs minutes, and the paid sims are never reached unless
everything free has already passed. Every stage is timed and appended to runlog.jsonl,
so the cost of getting a task to Frontier is on the record.

It never starts a sim or a mirror check: those need the user's explicit go-ahead
(model-check-needs-user-ok, local-frontier-gate-before-upload). It prints the command.

Usage:
    autopass.py <task-dir>            # run the free gates, stop at the first failure
    autopass.py <task-dir> --all      # keep going after a failure, report everything
    autopass.py <task-dir> --dry-run  # show the plan and which inputs are missing
    autopass.py <task-dir> --json
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bars  # the one place the score bars are written down

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RUNLOG = os.path.join(HERE, "runlog.jsonl")
ENV = dict(os.environ)
ENV.setdefault("PYTHONPATH", os.path.expanduser("~/.local/lib/python3-extra"))

# name, argv (relative to builder/), input that must exist, blocking
STAGES = [
    ("lattice",  ["score_lattice.py", "{task}/lattice_spec.json"], "lattice_spec.json", True),
    ("gate_lint", ["gate_lint.py", "{task}"],                      None,                True),
    ("qa_lint",  ["qa_lint.py", "{task}"],                         None,                True),
    ("recalc",   ["recalc_gate.py", "{task}/workbook.xlsx"],       "workbook.xlsx",     True),
    ("pictures", ["picture_check.py", "{task}"],                   "workbook.xlsx",     False),
]


# Whole uppercase words only. Matching case-insensitively on substrings picked
# "ok" out of "Workbook" and reported an openpyxl warning as qa_lint's verdict.
VERDICT_RE = re.compile(r"\b(RESULT|BLOCK\w*|FAIL\w*|REFUS\w*|PASS\w*|OK)\b")
VERDICT_LOOSE = re.compile(r"no passing band|\bband\b|\bblocking\b|\bwarnings?\b", re.I)


def verdict(out):
    """Pull the most useful one-line verdict out of a tool's output."""
    lines = [l.strip() for l in out.splitlines() if l.strip()]
    for pat in (VERDICT_RE, VERDICT_LOOSE):
        for l in reversed(lines):
            if pat.search(l):
                return l[:160]
    return lines[-1][:160] if lines else ""


def run(task, name, argv, timeout=900):
    cmd = [sys.executable, "-I", os.path.join(HERE, argv[0])] + \
          [a.format(task=task) for a in argv[1:]]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, env=ENV,
                           timeout=timeout, cwd=ROOT)
        out = (p.stdout or "") + (p.stderr or "")
        code = p.returncode
    except subprocess.TimeoutExpired:
        out, code = "timed out after %ds" % timeout, 124
    return {"stage": name, "exit": code, "ok": code == 0,
            "seconds": round(time.time() - t0, 1),
            "verdict": verdict(out), "output": out}


def log(task, rows):
    with open(RUNLOG, "a") as f:
        for r in rows:
            f.write(json.dumps({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
                                "task": os.path.basename(task.rstrip("/")),
                                "stage": r["stage"], "ok": r["ok"],
                                "exit": r["exit"], "seconds": r["seconds"],
                                "verdict": r["verdict"]}) + "\n")


def main(argv):
    flags = {a for a in argv if a.startswith("--")}
    pos = [a for a in argv if not a.startswith("--")]
    if not pos:
        sys.exit(__doc__)
    task = os.path.abspath(pos[0])
    if not os.path.isdir(task):
        sys.exit("not a task directory: " + task)

    plan = []
    for name, cmdv, need, blocking in STAGES:
        have = need is None or os.path.exists(os.path.join(task, need))
        plan.append((name, cmdv, need, blocking, have))

    if "--dry-run" in flags:
        print("plan for %s (cheapest first)\n" % os.path.basename(task))
        for name, _c, need, blocking, have in plan:
            print("  %-9s %-9s %s" % (
                name, "blocking" if blocking else "advisory",
                "ready" if have else "SKIP - no %s" % need))
        print("\nFree gates only. The paid steps stay manual:")
        print("  1 try   : builder/mirror_check.sh <wb> <prompt.md> <task>/mirror_score.json <out> 1")
        print("  6 tries : builder/mirror_check.sh <wb> <prompt.md> <task>/mirror_score.json <out> 6")
        return 0

    rows, stopped = [], None
    for name, cmdv, need, blocking, have in plan:
        if not have:
            print("· %-9s skipped (no %s)" % (name, need))
            continue
        r = run(task, name, cmdv)
        rows.append(r)
        mark = "OK  " if r["ok"] else ("FAIL" if blocking else "warn")
        print("%s %-9s %5.1fs  %s" % (mark, name, r["seconds"], r["verdict"]))
        if not r["ok"] and blocking and "--all" not in flags:
            stopped = name
            break

    log(task, rows)

    if "--json" in flags:
        print(json.dumps(rows, indent=1))
        return 0 if not stopped else 1

    spent = sum(r["seconds"] for r in rows)
    print("\n%d stage(s), %.1fs of machine time, 0 model tokens." % (len(rows), spent))

    is_blocking = {n: b for n, _c, _need, b, _h in plan}
    failed = [r["stage"] for r in rows if not r["ok"] and is_blocking[r["stage"]]]
    warned = [r["stage"] for r in rows if not r["ok"] and not is_blocking[r["stage"]]]
    if warned:
        print("Advisory warnings: %s" % ", ".join(warned))
    if failed:
        print("\nBlocking failures: %s. Nothing further is worth paying for until the"
              % ", ".join(failed))
        print("free gates are clean. Re-run one stage on its own to read its full output.")
        return 1
    if stopped:
        print("\nStopped at %s. Fix it and run again - nothing further is worth paying for"
              % stopped)
        print("until the free gates are clean. Full output:")
        print("  python3 -I builder/autopass.py %s --all" % os.path.relpath(task, ROOT))
        return 1
    print("\nFree gates clean. Next, and only on the user's go-ahead, the ONE ordinary try:")
    print("  builder/mirror_check.sh <workbook.xlsx> <prompt.md> %s/mirror_score.json <out_dir> 1"
          % os.path.relpath(task, ROOT))
    print(f"then the 6-try mirror if it scores under {bars.SINGLE_TRY_UNDER}. Cost of a finished run:")
    print("  python3 -I builder/cost.py <out_dir>")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
