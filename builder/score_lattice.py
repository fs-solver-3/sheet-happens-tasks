#!/usr/bin/env python3
"""score_lattice.py — the gate that decides whether a Sheet Happens task can pass.

Given a rubric classified by which traps each line depends on, this enumerates every
score an agent can land on (every pattern of traps caught/missed), then tests the tier
bars from METHOD.md against the reachable rungs. It tells you, before you build the
workbook, whether a passing band exists and how wide it is.

A task spec is JSON (or the inline default below):

    {
      "traps": ["superseded", "aggregation", "fact-outside"],   # trap ids, any order
      "lines": {
        "free":        5,          # lines met whenever the basic work is right
        "superseded":  2,          # lines wrong iff that trap is missed
        "aggregation": 2,
        "fact-outside":4,
        "all":         4           # 'total' lines needing EVERY trap at once
      },
      "catch_prob": {              # optional: per-trap probability an agent catches it,
        "superseded":  0.06,       # from METHOD.md channel rates (comment .78 / value .39 / fmt .06)
        "aggregation": 0.39,
        "fact-outside":0.78
      }
    }

Usage:
    python3 score_lattice.py                 # runs the AQ-SHEET-02220 self-test
    python3 score_lattice.py spec.json       # plan a real task
    python3 score_lattice.py spec.json --tier mid --tries 3
"""
import itertools
import json
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Tier bars: ONE source for every bar, builder/bars.py (print it with
# `python3 -I builder/bars.py`). They used to be restated here and in
# mirror_gate.py and a dozen memory notes, so a change meant a dozen edits.
from bars import LIVE as TIERS, TRIAL_TARGET  # noqa: E402


def load_spec(path):
    if path:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    # self-test: AQ-SHEET-02220 (METHOD.md §2)
    return {
        "traps": ["trap1", "trap2", "trap3"],
        "lines": {"free": 5, "trap1": 2, "trap2": 2, "trap3": 4, "all": 4},
        "catch_prob": {"trap1": 0.39, "trap2": 0.39, "trap3": 0.06},
    }


def total_lines(lines):
    return sum(lines.values())


def score_for(caught, traps, lines):
    """Score = share of rubric lines met, given the set of traps `caught`."""
    total = total_lines(lines)
    met = lines.get("free", 0)
    for t in traps:
        if t in caught:
            met += lines.get(t, 0)
    if all(t in caught for t in traps):
        met += lines.get("all", 0)
    return met / total


def score_for_detail(caught, lines_detail):
    """Score when the rubric is a list of {requires:[trap ids]} — a line is met iff every
    trap it requires is caught. This is the honest model when some lines depend on two traps."""
    total = len(lines_detail)
    met = sum(1 for ln in lines_detail if all(t in caught for t in ln.get("requires", [])))
    return met / total


def all_rungs(traps, lines, lines_detail=None):
    """Every distinct score an agent can reach, with the trap-sets that produce it."""
    rungs = {}
    for r in range(len(traps) + 1):
        for caught in itertools.combinations(traps, r):
            cs = set(caught)
            s = (score_for_detail(cs, lines_detail) if lines_detail
                 else score_for(cs, traps, lines))
            s = round(s, 6)
            rungs.setdefault(s, []).append(cs)
    return dict(sorted(rungs.items()))


def sample_sd(xs):
    n = len(xs)
    if n < 2:
        return 0.0
    m = sum(xs) / n
    return math.sqrt(sum((x - m) ** 2 for x in xs) / (n - 1))


def passing_combos(rungs_scores, tier, tries):
    """Every multiset of `tries` rungs whose mean & SD clear the tier bar."""
    bar = TIERS[tier]
    good = []
    for combo in itertools.combinations_with_replacement(rungs_scores, tries):
        avg = sum(combo) / tries
        sd = sample_sd(combo)
        if avg < bar["avg_under"] and sd > bar["spread_over"]:
            good.append((combo, avg, sd))
    return good


def expected_scores(spec, rungs, tries):
    """If catch_prob is given, show the most likely try-scores per model and whether
    they'd pass — a rough forecast, not a guarantee (agents aren't independent)."""
    cp = spec.get("catch_prob")
    if not cp:
        return None
    traps = spec["traps"]
    # probability of each trap-set, then fold to scores
    score_p = {}
    for caught_bits in itertools.product([0, 1], repeat=len(traps)):
        caught = {t for t, b in zip(traps, caught_bits) if b}
        p = 1.0
        for t, b in zip(traps, caught_bits):
            p *= cp.get(t, 0.5) if b else (1 - cp.get(t, 0.5))
        s = round(score_for(caught, traps, spec["lines"]), 6)
        score_p[s] = score_p.get(s, 0.0) + p
    return dict(sorted(score_p.items()))


def main():
    args = [a for a in sys.argv[1:]]
    tier = TRIAL_TARGET
    tries = 3
    path = None
    i = 0
    while i < len(args):
        if args[i] == "--tier":
            tier = args[i + 1]; i += 2
        elif args[i] == "--tries":
            tries = int(args[i + 1]); i += 2
        else:
            path = args[i]; i += 1

    spec = load_spec(path)
    traps = spec["traps"]
    lines_detail = spec.get("lines_detail")
    if lines_detail is not None:
        total = len(lines_detail)
        free = sum(1 for ln in lines_detail if not ln.get("requires"))
        lines = {"free": free, "all": 0}  # for the summary prints below
    else:
        lines = spec["lines"]
        total = total_lines(lines)
    rungs = all_rungs(traps, lines, lines_detail)

    print("=" * 66)
    print("SCORE LATTICE  (%d rubric lines, %d traps)" % (total, len(traps)))
    print("=" * 66)
    free = lines.get("free", 0)
    print("free lines: %d/%d = %.0f%%   (METHOD: keep a small minority)"
          % (free, total, 100 * free / total))
    if free / total > 0.25:
        print("  !! free ratio high — Desk flagged 29%% as 'Always met'. Rebalance to traps.")
    if lines.get("all", 0):
        print("all-trap total lines: %d — cliff from the one-miss rung straight to 1.000."
              % lines.get("all", 0))
        print("  !! drop these for a FRONTIER target; survivable for mid (METHOD §2).")
    print()
    print("Reachable rungs (score : how):")
    for s, sets in rungs.items():
        how = " / ".join("+".join(sorted(c)) if c else "miss all" for c in sets)
        print("  %.3f  <- %s" % (s, how))

    gaps = list(rungs.keys())
    adj = min((gaps[i + 1] - gaps[i] for i in range(len(gaps) - 1)), default=0)
    print("\nsmallest gap between adjacent rungs: %.3f" % adj)
    if adj and sample_sd([0, adj]) < TIERS[tier]["spread_over"]:
        print("  note: two tries one rung apart give SD %.3f (< %.2f bar) — a passing"
              % (sample_sd([gaps[0], gaps[0] + adj]), TIERS[tier]["spread_over"]))
        print("        model must span at least TWO rungs across its tries.")

    print("\n" + "-" * 66)
    print("TIER TEST: %s  (avg < %.2f, SD > %.2f, over %d tries)"
          % (tier, TIERS[tier]["avg_under"], TIERS[tier]["spread_over"], tries))
    print("-" * 66)
    good = passing_combos(list(rungs.keys()), tier, tries)
    if not good:
        print("NO passing combination of rungs exists. This task cannot land %s" % tier)
        print("as specified. Change the lattice (trap weights / free ratio / all-lines).")
    else:
        print("%d passing rung-combinations. Widest-margin examples:" % len(good))
        # sort by distance from both bars (robustness)
        def margin(c):
            _, avg, sd = c
            return min(TIERS[tier]["avg_under"] - avg, sd - TIERS[tier]["spread_over"])
        for combo, avg, sd in sorted(good, key=margin, reverse=True)[:6]:
            print("  tries %s -> avg %.3f  SD %.3f" %
                  (" ".join("%.2f" % x for x in combo), avg, sd))

    forecast = expected_scores(spec, rungs, tries)
    if forecast:
        print("\nForecast from catch_prob (per single try):")
        for s, p in forecast.items():
            print("  P(score=%.3f) = %.1f%%" % (s, 100 * p))

    if path is None:
        print("\n[self-test] AQ-SHEET-02220 expected rungs: 0.294 0.412 0.529 0.647 1.000")
        got = [round(x, 3) for x in rungs.keys()]
        ok = got == [0.294, 0.412, 0.529, 0.647, 1.0]
        print("[self-test] %s" % ("PASS" if ok else "FAIL got %s" % got))


if __name__ == "__main__":
    main()
