"""Pennine Mutual property catastrophe excess-of-loss recovery (Insurance).
Storm Fenn, March 2026. Work out the recovery from the cat XoL treaty.
COMPOUNDING by design: the event-aggregation rule decides recovery + all 3 reinsurer shares +
limit remaining at once, so a model that misses it loses ~6 lines. Traps (2 non-cell):
  1. Retention applies ONCE per event (event = same named storm within 72 consecutive hours),
     and the event rule lives on a separate 'Event clause' tab. Per-loss, NO claim beats the
     600,000 retention, so a per-loss reading recovers nil. (either-or rule; cell-value on another tab)
  2. CL-3304 was revised up by the loss adjuster after the register was frozen, in pasted
     correspondence. (superseded content; pasted-email)
  3. CL-3306 (8 March) is the same storm but OUTSIDE the 72-hour window -> a separate event, below
     its own retention, so it is excluded from this recovery. (excluded candidate; cell-value)
  4. Prior recoveries this treaty year (300,000) sit on a HIDDEN 'Recoveries' sheet and reduce the
     limit remaining. (withheld figure; hidden-sheet)
"""
RETENTION = 600000      # each loss, but once per event
LIMIT     = 2500000     # treaty-year limit, no reinstatement
PRIOR_REC = 300000      # hidden Recoveries sheet
LINES = [("Arnholt Re", 45), ("Calderwick Re", 35), ("Saltmere Re", 20)]

# claim: id, register_gross, adj_gross(None=unchanged), loss_dt, cause, in_event(72h)
CLAIMS = [
    ("CL-3301", 120000, None,   "3 Mar 2026 06:00", "Storm Fenn", True),
    ("CL-3302", 240000, None,   "3 Mar 2026 20:00", "Storm Fenn", True),
    ("CL-3303", 510000, None,   "4 Mar 2026 10:00", "Storm Fenn", True),
    ("CL-3304", 300000, 365000, "4 Mar 2026 22:00", "Storm Fenn", True),   # adjuster revised -> 365,000
    ("CL-3305", 480000, None,   "5 Mar 2026 04:00", "Storm Fenn", True),
    ("CL-3306", 200000, None,   "8 Mar 2026 09:00", "Storm Fenn", False),  # outside 72h -> separate event
]

def gross(c):  # the governing gross: adjuster figure wins when present
    return c[2] if c[2] is not None else c[1]

event_claims = [c for c in CLAIMS if c[5]]
gross_loss = sum(gross(c) for c in event_claims)
recovery = max(0, min(gross_loss - RETENTION, LIMIT))
shares = [(name, pct, round(recovery * pct / 100)) for name, pct in LINES]
limit_remaining = LIMIT - PRIOR_REC - recovery

golden = dict(
    claim_gross=[(c[0], gross(c)) for c in event_claims],
    gross_loss=gross_loss, retention=RETENTION, recovery=recovery,
    shares=shares, limit_remaining=limit_remaining,
    excluded=["CL-3306"],
)

# naive: per-loss retention, register figures, include every Storm Fenn claim (incl. 8 March)
naive_claims = [c for c in CLAIMS if c[4] == "Storm Fenn"]
naive_gross = sum(c[1] for c in naive_claims)               # register figures, all storm claims
naive_recovery = sum(max(0, c[1] - RETENTION) for c in naive_claims)  # per loss -> 0 (none beats 600k)
naive_shares = [(name, pct, round(naive_recovery * pct / 100)) for name, pct in LINES]
naive = dict(claim_gross=[(c[0], c[1]) for c in naive_claims], gross_loss=naive_gross,
             retention=RETENTION, recovery=naive_recovery, shares=naive_shares,
             limit_remaining=LIMIT - 0 - naive_recovery)

if __name__ == "__main__":
    print("event claims:", [(c[0], gross(c)) for c in event_claims])
    print("gross_loss", gross_loss, "recovery", recovery)
    print("shares", shares)
    print("limit_remaining", limit_remaining)
    assert gross_loss == 120000+240000+510000+365000+480000 == 1715000
    assert recovery == 1715000-600000 == 1115000
    assert [s[2] for s in shares] == [501750, 390250, 223000]
    assert limit_remaining == 2500000-300000-1115000 == 1085000
    print("NAIVE recovery", naive_recovery, "gross", naive_gross, "limit_rem", naive["limit_remaining"])
    print("OK")
