#!/usr/bin/env python3
"""bars.py - the ONE place the score bars are written down.

Every bar used to be restated in prose in a dozen memory notes and hard-coded
again in score_lattice.py and mirror_gate.py. A change meant a dozen edits
landing together, and sessions reading whichever copy they found first. Import
from here instead, and keep the prose notes pointing at this file.

    python3 -I builder/bars.py        # print every bar, with its source

Sources: the recovered Trial Instructions (guide/Instructions.md) for the live
tier bars, METHOD.md for what a pass was observed at, and the user's rule of
2026-12-02 for the mirror bar. Spread is always the SAMPLE standard deviation
(statistics.stdev, n-1) on UNROUNDED scores, for the same model - never max-min.
"""
import statistics

# --- live model check: what the dashboard needs ------------------------------
# avg_under: the ceiling that model's mean must beat. spread_over: the sample-SD
# floor. Both must hold for the SAME model, across that model's own tries.
LIVE = {
    # Trial Instructions §2: the medium-tier agent must average < 0.6 AND spread
    # > 0.1 over its own tries. This is the bar a trial task is aimed at.
    "trial":    {"avg_under": 0.60, "spread_over": 0.10, "need": "medium-tier agent"},
    "lower":    {"avg_under": 0.60, "spread_over": 0.10, "need": "2 of 2 models"},
    # METHOD.md recorded an actual mid pass at avg 0.696, looser than the
    # documented 0.6 - and hcd-q2-recharge then passed mid at mean .69 / SD .18.
    "mid":      {"avg_under": 0.70, "spread_over": 0.10, "need": "2 of 2 models (observed)"},
    "frontier": {"avg_under": 0.70, "spread_over": 0.10, "need": "1 of 3 models"},
}
TRIAL_TARGET = "trial"

# Full tasks are accepted at Frontier only (from 2026-11-17).
ACCEPTED_TIER = "frontier"
# A model whose average lands within this of a cut-off gets 5 tries, not 3.
EDGE_MARGIN = 0.05
# A frontier model that does not finish its tries does not count: plan for 2 of 3.
CHECKS_PER_TASK = 8

# --- mirror check: the local copy of the live check ---------------------------
# User rule, 2026-12-02 (it replaced "every try <0.6, none at 1.00"); mean bar
# tightened to 0.5 by the user on 2026-12-07 ("much better mean under 0.5 /
# remember them for the future"): medium-effort mirror tries score lower than
# high/xhigh-effort tries, which catch more and land more 1.00s, so the medium
# mean needs that margin. Stricter than the live frontier bar on purpose.
MIRROR = {"mean_under": 0.50, "spread_over": 0.10, "max_ones": 1, "tries": 6,
          "effort": "medium"}
# One try cannot show spread. Claude's working reading of a single-try pass
# (the user has not defined it): score under the mirror mean bar.
SINGLE_TRY_UNDER = 0.50


def sample_sd(xs):
    """Spread, as live computes it: sample standard deviation, never max-min."""
    return statistics.stdev(xs) if len(xs) > 1 else 0.0


def mirror_pass(scores):
    """(pass, mean, spread, tries at 1.00) for a list of mirror try scores."""
    mean = statistics.mean(scores)
    sd = sample_sd(scores)
    ones = sum(x >= 0.9999 for x in scores)
    ok = (mean < MIRROR["mean_under"] and sd > MIRROR["spread_over"]
          and ones <= MIRROR["max_ones"])
    return ok, mean, sd, ones


def mirror_text():
    return ("mean <%.1f, spread >%.1f, at most %d of %d tries at 1.00"
            % (MIRROR["mean_under"], MIRROR["spread_over"],
               MIRROR["max_ones"], MIRROR["tries"]))


def live_text(tier):
    b = LIVE[tier]
    return ("%s averages <%.1f with spread >%.1f over its own tries"
            % (b["need"], b["avg_under"], b["spread_over"]))


if __name__ == "__main__":
    print("LIVE model check (the dashboard's own bars)")
    for t, b in LIVE.items():
        mark = "  <- accepted" if t == ACCEPTED_TIER else ""
        print("  %-9s mean <%.2f  spread >%.2f  %s%s"
              % (t, b["avg_under"], b["spread_over"], b["need"], mark))
    print("  %d checks per task; a model within %.2f of a cut-off gets 5 tries, not 3."
          % (CHECKS_PER_TASK, EDGE_MARGIN))
    print("\nMIRROR check (local, builder/mirror_check.sh)")
    print("  %s, at %s effort, in private folders." % (mirror_text(), MIRROR["effort"]))
    print("  One try first: pass = score <%.1f (no spread from one try)." % SINGLE_TRY_UNDER)
    print("\nSpread is the SAMPLE standard deviation (n-1) on unrounded scores,")
    print("for one model's own tries. Never max-min.")
