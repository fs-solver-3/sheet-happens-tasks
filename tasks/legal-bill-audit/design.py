"""Marden & Cole — August 2026 client bill for the Harwick Shipping arbitration (Legal).
Turn the month's pre-bill into the bill under the engagement letter. COMPOUNDING: the fees must be
priced at the AGREED rates (engagement letter), not the system's standard-rate Value column, so every
fee line + total fees + total bill + cap remaining hinge on that one decision.
Traps (2 non-cell):
  1. One partner time entry was written off at review, recorded only in a CELL COMMENT -> not billed.
     (excluded candidate; cell-comment)
  2. The Value column prices at STANDARD rates; the engagement letter fixes lower AGREED rates on the
     Rates tab. (wrong source; cell-value)  -- the big compounding trap.
  3. One disbursement (the July transcript, 1,500) was already billed last month, shown only on a
     HIDDEN 'Prior billing' sheet -> excluded from this bill. (withheld figure; hidden-sheet)
"""
CAP = 70000
BILLED_TO_DATE = 48000   # fees billed to date (Billing history)

# fee earner: name, grade, billable_hours, written_off_hours, standard_rate, agreed_rate
FEE_EARNERS = [
    ("R. Reyes",   "Partner",   8.0, 2.5, 620, 550),   # a 2.5h entry written off (comment)
    ("N. Okafor",  "Associate", 19.5, 0.0, 360, 320),
    ("P. Lund",    "Trainee",   14.0, 0.0, 230, 205),
    ("J. Davies",  "Paralegal", 9.0,  0.0, 160, 140),
]
# disbursement: name, amount, already_billed(bool, hidden)
DISB = [
    ("Hearing transcript (August)", 1740, False),
    ("Expert report",               3200, False),
    ("Courier",                     120,  False),
    ("Hearing transcript (July)",   1500, True),   # already billed last month -> exclude (hidden sheet)
]

def agreed_fee(fe): return round(fe[2] * fe[5])       # billable hours x agreed rate
def std_fee_raw(fe): return round((fe[2] + fe[3]) * fe[4])  # (billable+writtenoff) x standard

fees = [(fe[0], fe[2], agreed_fee(fe)) for fe in FEE_EARNERS]
total_hours = round(sum(fe[2] for fe in FEE_EARNERS), 1)
total_fees = sum(f[2] for f in fees)
disb_billable = [(d[0], d[1]) for d in DISB if not d[2]]
total_disb = sum(d[1] for d in disb_billable)
total_bill = total_fees + total_disb
cap_remaining = CAP - BILLED_TO_DATE - total_fees

golden = dict(fees=fees, total_hours=total_hours, total_fees=total_fees,
              disb=disb_billable, total_disb=total_disb, total_bill=total_bill,
              cap_remaining=cap_remaining)

# naive: standard rates from Value column, bills the written-off entry, includes the already-billed disb
naive_fees = [(fe[0], round(fe[2]+fe[3],1), std_fee_raw(fe)) for fe in FEE_EARNERS]
naive_total_hours = round(sum(fe[2]+fe[3] for fe in FEE_EARNERS),1)
naive_total_fees = sum(f[2] for f in naive_fees)
naive_disb = [(d[0], d[1]) for d in DISB]  # includes July
naive_total_disb = sum(d[1] for d in naive_disb)
naive = dict(fees=naive_fees, total_hours=naive_total_hours, total_fees=naive_total_fees,
             disb=naive_disb, total_disb=naive_total_disb,
             total_bill=naive_total_fees+naive_total_disb,
             cap_remaining=CAP-BILLED_TO_DATE-naive_total_fees)

if __name__ == "__main__":
    print("fees", fees, "total_fees", total_fees, "total_hours", total_hours)
    print("disb", disb_billable, "total_disb", total_disb)
    print("total_bill", total_bill, "cap_remaining", cap_remaining)
    assert total_fees == 4400+6240+2870+1260 == 14770
    assert total_disb == 1740+3200+120 == 5060
    assert total_bill == 19830
    assert cap_remaining == 70000-48000-14770 == 7230
    print("NAIVE total_fees", naive_total_fees, "total_bill", naive["total_bill"], "cap_rem", naive["cap_remaining"])
    print("OK")
