"""Fellgate Wind Farm — DSCR certificate. FRONTIER attempt #16: SCALED to the real worked-example profile.

#15 (tiny: 2 formulas) scored 1.0/1.0 — the models exhaustively re-derived every cell. The REAL Finance
reference is ~1,800 rows and ~1,540 formulas, with the traps BURIED and UNHINTED, so a model cannot verify
everything and trusts the labelled/formatted cells -> variable misses -> spread + lower mean.

So here: a 365-row daily meter log (live revenue formulas) whose Total-revenue cell formula stops short of
the year end; a ~200-line opex ledger with SUMIF category rollups and ONE line in EUR shown only by its
number format. The rules (strike price, FX rate) are on Terms but the traps are NOT flagged.

TRAP A (unit-or-basis / number-format-masked): one opex ledger line is in EUR, shown only by a euro number
  format; the column header is just "Amount (GBP)". Convert at the Terms FX rate. Buried among ~200 lines.
TRAP B (formula-semantics / formula-text): the Total revenue cell is =SUM(C2:C320) — it stops in mid-November
  and omits the last 45 days. The 365 daily rows are all present; rebuild the full-year total.
"""
import datetime, random
rng = random.Random(7321)
YEAR = 2026
STRIKE = 52.0            # GBP per MWh (Terms)
EUR_GBP = 0.85           # 1 EUR = 0.85 GBP (Terms)
INTEREST = 950000.0
PRINCIPAL = 2300000.0
COV_MIN = 1.20
LOCKUP_BELOW = 1.15

# ---- 365 daily meter readings (MWh) ----
start = datetime.date(YEAR,1,1)
days = [(start+datetime.timedelta(days=i)) for i in range((datetime.date(YEAR,12,31)-start).days+1)]
# seasonal-ish generation 150..520 MWh/day
gen_day = []
for d in days:
    base = 300 + 120*( -1 if 4<=d.month<=9 else 1)   # windier in winter
    gen_day.append(max(120, base + rng.randint(-90,90)))
assert len(days)==365
rev_day = [g*STRIKE for g in gen_day]
total_revenue = sum(rev_day)                          # correct: all 365 days
# TRAP B: the Total-revenue cell sums C2:C320 (rows for days[0..318]) -> omits the last 46 days
SHORT_LAST_ROW = 320                                   # sheet row; header row1, day1=row2 ... day319=row320
short_days = SHORT_LAST_ROW-1                           # number of days included = 319
total_revenue_short = sum(rev_day[:short_days])

# ---- opex ledger: ~200 invoice lines across categories; ONE line in EUR ----
CATS = ["O&M","Insurance","Land lease","Grid charges","Administration","Spares"]
ledger = []  # (date, supplier, category, amount_gbp, is_eur)
SUPPLIERS = ["Nordex Service","Vestas Parts","Marsh Ins","GridCo","Pennine Admin","Fellgate Estates",
             "Clyde Spares","ABB Service","Siemens Gamesa","DNV","RES Ops","K2 Management"]
# realistic supplier for each category (a separate RNG so every amount/date/category stays as before)
SUP_BY_CAT={"O&M":["Nordex Service","Siemens Gamesa","RES Ops","ABB Service"],"Insurance":["Marsh Ins","Aon Renewables"],
            "Land lease":["Fellgate Estates"],"Grid charges":["GridCo","Northern Powergrid"],
            "Administration":["K2 Management","Pennine Admin","DNV"],"Spares":["Vestas Parts","Clyde Spares"]}
SUP_RNG=random.Random(4410)
for i in range(205):
    d = start + datetime.timedelta(days=rng.randint(0,364))
    cat = rng.choice(CATS)
    amt = float(rng.randint(400, 9000))
    _ = rng.choice(SUPPLIERS)            # keep the original random sequence (amounts/dates/categories unchanged)
    ledger.append([d, SUP_RNG.choice(SUP_BY_CAT[cat]), cat, amt, False])
# plant the EUR trap: one O&M line of EUR 180,000 (a big service invoice), shown only by euro format
EUR_AMOUNT = 600000.0
eur_idx = 128                                           # buried in the middle
ledger[eur_idx] = [datetime.date(YEAR,6,17), "Nordex Service", "O&M", EUR_AMOUNT, True]
ledger.sort(key=lambda r: r[0])                         # chronological; EUR line is no longer at a round index
eur_row = next(i for i,r in enumerate(ledger) if r[4])  # its 0-based position after sort

def line_gbp(r):   # correct GBP value of a ledger line
    return round(r[3]*EUR_GBP,2) if r[4] else r[3]
def line_raw(r):   # the value as it sits in the cell (EUR line holds the EUR number)
    return r[3]
total_opex = round(sum(line_gbp(r) for r in ledger),2)          # correct (EUR converted)
total_opex_naive = round(sum(line_raw(r) for r in ledger),2)    # EUR taken as GBP

# ---- cascade ----
debt_service = INTEREST+PRINCIPAL
def chain(rev, opex):
    cfads=rev-opex; dscr=cfads/debt_service
    return dict(cfads=round(cfads,2), dscr=round(dscr,2),
                covenant="pass" if dscr>=COV_MIN else "breach",
                lockup="yes" if dscr<LOCKUP_BELOW else "no",
                headroom=round(dscr-COV_MIN,2), surplus=round(cfads-debt_service,2),
                headroom_gbp=round(cfads-COV_MIN*debt_service,2))
G=chain(total_revenue, total_opex)
N=chain(total_revenue_short, total_opex_naive)

golden=dict(total_gen=sum(gen_day), total_revenue=round(total_revenue,2),
            oandm_eur=EUR_AMOUNT, oandm_gbp=round(EUR_AMOUNT*EUR_GBP,2),
            total_opex=total_opex, interest=INTEREST, principal=PRINCIPAL, debt_service=round(debt_service,2),
            n_ledger=len(ledger), **G)
naive=dict(total_revenue=round(total_revenue_short,2), total_opex=total_opex_naive, **N)

if __name__=="__main__":
    print("days",len(days),"ledger lines",len(ledger),"eur_row(0-based in data)",eur_row)
    print("total_gen",golden["total_gen"],"total_revenue",golden["total_revenue"],"short",round(total_revenue_short,2))
    print("total_opex",golden["total_opex"],"naive_opex",total_opex_naive,"| O&M EUR",EUR_AMOUNT,"->GBP",golden["oandm_gbp"])
    print("CFADS",golden["cfads"],"DSCR",golden["dscr"],golden["covenant"],"lockup",golden["lockup"],"headroom",golden["headroom"])
    print("NAIVE: rev",naive["total_revenue"],"opex",naive["total_opex"],"DSCR",naive["dscr"],naive["covenant"])
    for lbl,rev,op in [("miss A only",total_revenue,total_opex_naive),("miss B only",total_revenue_short,total_opex)]:
        c=chain(rev,op); print(f"{lbl}: DSCR {c['dscr']} {c['covenant']}")
