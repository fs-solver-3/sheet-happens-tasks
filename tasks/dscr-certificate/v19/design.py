"""Fellgate Wind Farm — FY26 DSCR certificate. Rebuild v3 (2026-12-01), built to the Failure-Mode Guide.

Three independent traps, each from a different group, at most one formatting trap:
 T1 TARIFF (reference table the workbook's own formulas use): Meter log revenue = MWh x VLOOKUP(month, Tariff).
    The Tariff tab's Jul-Dec strike (53.04, a 2% budget figure) breaks the Terms indexation rule; the rule
    worked through the Schedule 3 index on the same tab gives 52.00 x 135.9 / 130.0 = 54.36.
 T2 EURO (unit shown only by number format, a handful deep in a ~500-line AP ledger, plausible sizes).
 T3 RE-POSTED BREAKDOWN: one grid invoice is posted as a total line AND as its itemised lines under the same
    ref; a remittance advice proves one payment.
Rubric lines are mostly single-trap; only CFADS / DSCR / headroom combine traps.
"""
import datetime, random
rng = random.Random(7321)
YEAR = 2026
EUR_GBP = 0.85
COV_MIN = 1.20
LOCKUP_BELOW = 1.15

# ---- PPA tariff + Schedule 3 index ----
IDX = {}
base = {2024: 122.9, 2025: 127.6, 2026: 132.9}
_ir = random.Random(5150)
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        IDX[(y, m)] = round(base[y] + (m - 1) * 0.42 + _ir.uniform(-0.15, 0.15), 1)
IDX[(2024, 3)] = 125.0
IDX[(2025, 3)] = 130.0
IDX[(2026, 3)] = 135.9
PRICE_H1 = round(50.00 * IDX[(2025, 3)] / IDX[(2024, 3)], 2)        # 52.00 (from 1 Jul 2025)
PRICE_H2_NOTICE = round(PRICE_H1 * IDX[(2026, 3)] / IDX[(2025, 3)], 2)  # 54.36 indexed (calculation agent's picture)
RESET_CAP = 0.03                                                      # PPA 4.3 3% cap -- STRUCK THROUGH on Terms (deleted)
PRICE_H2 = PRICE_H2_NOTICE                                            # 54.36 payable from 1 Jul 2026
PRICE_H2_CAPPED = round(PRICE_H1 * (1 + RESET_CAP), 2)                # 53.56 decoy: applies the deleted cap
PRICE_H2_TABLE = round(PRICE_H1 * 1.02, 2)                            # 53.04 stale budget figure on Tariff
assert PRICE_H1 == 52.00 and PRICE_H2 == 54.36 and PRICE_H2_CAPPED == 53.56 and PRICE_H2_TABLE == 53.04

def price(month, correct=True):
    """correct: True = indexed 54.36; False = table 53.04; 'capped' = deleted cap applied, 53.56"""
    if month <= 6: return PRICE_H1
    return PRICE_H2_CAPPED if correct == "capped" else (PRICE_H2 if correct else PRICE_H2_TABLE)

# ---- 365 daily meter readings (MWh) — same series as before ----
start = datetime.date(YEAR, 1, 1)
days = [start + datetime.timedelta(days=i) for i in range(365)]
gen_day = []
for d in days:
    b = 300 + 120 * (-1 if 4 <= d.month <= 9 else 1)
    gen_day.append(max(120, b + rng.randint(-90, 90)))

# ---- v19 STATEMENTS of metered export, one or more per month. PPA 3.2: the latest statement for a month replaces
# earlier ones. Two replacement statements carry an issue date typed EARLIER than the statement they replace; two facts
# prove it (they quote that statement's number, and the correction note they quote was only raised afterwards).
MON3 = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
true_m = {m: sum(g for d, g in zip(days, gen_day) if d.month == m) for m in range(1, 13)}
# genuine re-issues dated properly, and the two misdated ones: (month, wrong first-issue MWh)
REISSUE = {2: true_m[2] - 214, 8: true_m[8] + 131}
MISDATED = {5: true_m[5] - 388, 11: true_m[11] - 1064}
lit_m = {m: MISDATED.get(m, true_m[m]) for m in true_m}
# ---- shape adjustment by quarter (GBP/MWh); the Oct-Dec row is struck through, fallback = strike price alone ----
SHAPE = {1: 0.85, 2: -0.40, 3: -0.55, 4: -1.10}

# ---- T7: PPA 4.1 once deducted a balancing charge of GBP 1.20/MWh from the strike price; those words are STRUCK
# THROUGH inside the live clause (deleted), so revenue is metered MWh x strike price with no deduction. ----
BAL_CHARGE = 1.20

def mwh(m, rec_ok=True): return (true_m if rec_ok else lit_m)[m]
def month_price(m, shape_ok=True):
    q = (m - 1) // 3 + 1
    return round((PRICE_H1 if m <= 6 else PRICE_H2) + (0 if (q == 4 and shape_ok) else SHAPE[q]), 2)
def revenue(shape_ok=True, months=range(1, 13), rec_ok=True):
    return round(sum(mwh(m, rec_ok) * month_price(m, shape_ok) for m in months), 2)

# ---- AP ledger ----
# row: [date, ref, supplier, description, category, amount, is_eur]
L = []
lr = random.Random(8812)
def day(m, lo=1, hi=28): return datetime.date(YEAR, m, lr.randint(lo, hi))
seq = {"n": 4100}
def ref(prefix):
    seq["n"] += lr.randint(1, 9)
    return f"{prefix}-{seq['n']}"

for m in range(1, 13):   # O&M monthly service fee: genuine 2-line invoices
    r = ref("SGRE"); d = day(m, 3, 8)
    L.append([d, r, "Siemens Gamesa Renewable Energy Ltd", f"Service agreement fee {datetime.date(YEAR,m,1):%b %Y}", "O&M", 28650.00, False])
    L.append([d, r, "Siemens Gamesa Renewable Energy Ltd", "Consumables and travel", "O&M", round(lr.uniform(900, 3400), 2), False])
OM_SUP = [("RES Ops Ltd", "Unscheduled call-out"), ("ABB Service", "Converter inspection"), ("Rope Access Solutions", "Blade inspection"),
          ("Global Wind Service", "Bolt torque campaign"), ("Siemens Gamesa Renewable Energy Ltd", "Unscheduled repair"),
          ("Ainscough Crane Hire", "Crane hire"), ("Fluid Analysis Ltd", "Oil sampling")]
for i in range(86):
    s, desc = lr.choice(OM_SUP)
    L.append([day(lr.randint(1, 12)), ref("OM"), s, desc, "O&M", round(lr.uniform(700, 16500), 2), False])
for m in range(1, 13):
    L.append([day(m, 10, 20), ref("NGESO"), "National Grid ESO", f"TNUoS {datetime.date(YEAR,m,1):%b %Y}", "Grid charges", round(lr.uniform(8200, 9600), 2), False])
NPG = {}
for q, mm in ((1, 4), (2, 7), (3, 10), (4, 12)):
    r = f"NPG-26-{q}{lr.randint(100,999)}"; d = day(mm, 5, 20)
    parts = [("capacity charge", round(lr.uniform(11000, 12500), 2)), ("unit charge", round(lr.uniform(5200, 6900), 2)),
             ("reactive power charge", round(lr.uniform(2100, 3300), 2))]
    NPG[q] = (r, d, parts)
    for nm, a in parts:
        L.append([d, r, "Northern Powergrid", f"Q{q} 2026 DUoS {nm}", "Grid charges", a, False])
DUP_REF, DUP_DATE, DUP_PARTS = NPG[3]
DUP_TOTAL = round(sum(a for _, a in DUP_PARTS), 2)
for q, mm in ((1, 1), (2, 4), (3, 7), (4, 10)):
    L.append([day(mm, 1, 5), ref("FE"), "Fellgate Estates", f"Land rent Q{q} 2026", "Land lease", 31500.00, False])
INS = [("Marsh Ltd", "Operational all risks premium", 41280.00), ("Marsh Ltd", "Business interruption premium", 18760.00),
       ("Aon UK Ltd", "Third party liability premium", 9840.00), ("Aon UK Ltd", "Directors and officers premium", 6215.00),
       ("Marsh Ltd", "Policy endorsement", 1480.00)]
for s, desc, a in INS:
    L.append([day(lr.randint(1, 12)), ref("INS"), s, desc, "Insurance", a, False])
for m in range(1, 13):
    L.append([day(m, 20, 28), ref("K2"), "K2 Management Ltd", f"Asset management fee {datetime.date(YEAR,m,1):%b %Y}", "Administration", 7850.00, False])
for m in range(3, 13):
    L.append([day(m, 1, 10), ref("NCC"), "Northumberland County Council", "Business rates instalment", "Administration", 14210.00, False])
ADM = [("Pennine Accountancy", "Bookkeeping"), ("DNV Services UK", "Technical adviser fee"), ("Burges Salmon LLP", "Legal fees"),
       ("Lloyds Bank plc", "Account fees"), ("Northgate Office Supplies", "Stationery and postage"), ("BT Business", "SCADA comms line")]
for i in range(58):
    s, desc = lr.choice(ADM)
    L.append([day(lr.randint(1, 12)), ref("ADM"), s, desc, "Administration", round(lr.uniform(120, 5200), 2), False])
SP = [("Vestas Parts Ltd", "Filters and seals"), ("Clyde Spares", "Pitch bearing parts"), ("Brammer Buck & Hickman", "Fixings"),
      ("RS Components", "Electrical spares"), ("SKF UK", "Bearings"), ("Hydraulic Supplies Ltd", "Hydraulic hoses")]
for i in range(205):
    s, desc = lr.choice(SP)
    L.append([day(lr.randint(1, 12)), ref("SP"), s, desc, "Spares", round(lr.uniform(85, 4200), 2), False])
for i in range(70):    # genuine multi-line spares invoices (extra lines don't add to anything)
    s, desc = lr.choice(SP); r = ref("SP"); d = day(lr.randint(1, 12))
    for k in range(lr.randint(2, 3)):
        L.append([d, r, s, desc + f" — line {k+1}", "Spares", round(lr.uniform(60, 1800), 2), False])

# ---- T3: journals. Cash journals (bank charges, card spend) count; NON-CASH journals (provision, accrual,
# prepayment release) are not cash flow and are left out of CFADS by any project-finance professional. ----
for q, mm in ((1, 3), (2, 6), (3, 9), (4, 12)):
    L.append([datetime.date(YEAR, mm, 30 if mm in (6, 9) else 31), ref("JNL"), "Lloyds Bank plc", f"Bank charges Q{q} 2026", "Administration", round(lr.uniform(180, 260), 2), False])
for m in (2, 5, 8, 11):
    L.append([day(m), ref("JNL"), "Company card", "Card spend - site consumables", "Spares", round(lr.uniform(40, 300), 2), False])
NONCASH = [
    [datetime.date(YEAR, 1, 31), ref("JNL"), "Marsh Ltd", "Insurance prepayment release", "Insurance", 12600.00, False],
    [datetime.date(YEAR, 12, 31), ref("JNL"), "", "Stock adjustment - obsolete spares write-down", "Spares", 6380.00, False],
    [datetime.date(YEAR, 12, 31), ref("JNL"), "", "Blade repair provision T11", "O&M", 18500.00, False],
]
L += NONCASH

# ---- T5: gearbox replacement met from the Maintenance Reserve Account. Terms 9.1 once excluded MRA-funded
# costs, but that words are STRUCK THROUGH inside the live CFADS clause (deleted), so the cost stays in. ----
MRA = [datetime.date(YEAR, 9, 17), ref("OM"), "Siemens Gamesa Renewable Energy Ltd", "Gearbox replacement T07 - met from Maintenance Reserve Account", "O&M", 20940.00, False]
# MRA line dropped in v16

# ---- T2: euro invoices, plausible sizes, among similar GBP lines ----
EUR_LINES = []
for d, s, desc, cat, a in EUR_LINES:
    L.append([d, ref({"O&M": "OM", "Insurance": "INS", "Spares": "SP"}.get(cat, "ADM")), s, desc, cat, a, True])

L.sort(key=lambda r: (r[0], r[1]))
# renumber refs in posting order so no line's ref looks out of sequence (NPG refs keep the supplier's own format)
_rn = random.Random(3307); _map = {}; _n = 4100
for r in L:
    if r[1].startswith("NPG-"): continue
    if r[1] not in _map:
        _n += _rn.randint(1, 9); _map[r[1]] = r[1].split("-")[0] + f"-{_n}"
    r[1] = _map[r[1]]
_drop = NONCASH.pop(0)
L[:] = [r for r in L if r is not _drop]
OUT = []
# output-linked charges (contract rate x metered MWh), worked on the Output charges tab
OUTPUT = [("Variable availability fee", "Siemens Gamesa Renewable Energy Ltd", "O&M", 1.60)]
def outchg(cat=None, rec_ok=True):
    tot = sum(mwh(m, rec_ok) for m in range(1, 13))
    return round(sum(round(tot * r, 2) for _, _, c, r in OUTPUT if cat in (None, c)), 2)
INS_OLD, INS_NEW = 41280.00, 38940.00     # picture: Marsh endorsement cutting the 2026 operational all risks premium
CATS = ["O&M", "Insurance", "Land lease", "Grid charges", "Administration", "Spares"]

def line_gbp(r, eur_ok=True): return round(r[5] * EUR_GBP, 2) if (r[6] and eur_ok) else r[5]
def is_noncash(r): return any(r is x for x in NONCASH)
def opex(cat=None, eur_ok=True, cash_ok=True, mra_ok=True):
    return round(sum(line_gbp(r, eur_ok) for r in L
                     if (cat is None or (r[4] in cat if isinstance(cat, tuple) else r[4] == cat))
                     and not (cash_ok and is_noncash(r))), 2)

OTHER = ("Land lease", "Administration")

INT_H1, INT_H2 = 346300.00, 345650.00
# ---- debt service (agent's notice): sized so only a tariff miss flips the covenant ----
INTEREST = (INT_H1, INT_H2)
PRINCIPAL = (965000.00, 965000.00)
DS = sum(INTEREST) + sum(PRINCIPAL)
# ---- T6: the agent's statement lists payments RECEIVED in calendar 2026, including the 31 Dec 2025 interest
# instalment, which settled late on 2 Jan 2026. Facility 8.1 pays interest semi-annually on 30 Jun / 31 Dec and
# debt service is what FALLS DUE in the year, so it belongs to FY25 (the FY25 certificate already counts it). ----
INT_PRIOR = 351480.00
INT_FY25_H1 = 360820.00
assert INT_FY25_H1 + INT_PRIOR == 712300.00

def figures(shape_ok=True, cash_ok=True, ds_ok=True, rec_ok=True, pic_ok=True):
    rv = lambda ms=range(1, 13): revenue(shape_ok, ms, rec_ok)
    ox = lambda c=None: round(opex(c, True, cash_ok, True) + outchg(c, rec_ok) - ((INS_OLD - INS_NEW) if pic_ok and c in (None, "Insurance") else 0), 2)
    rev = rv(); op = ox(); ds = DS if ds_ok else round(DS + INT_PRIOR, 2)
    cf = round(rev - op, 2); dscr = cf / ds
    return dict(gen=sum(mwh(m, rec_ok) for m in range(1, 13)), rev_h1=rv(range(1, 7)), rev_h2=rv(range(7, 13)), rev_dec=rv([12]), rev_q4=rv([10, 11, 12]), rev=rev,
                om=ox("O&M"), ins=ox("Insurance"), grid=ox("Grid charges"), spares=ox("Spares"), admin=ox("Administration"), opex=op, cfads=cf, ds=ds, dscr=dscr,
                covenant="pass" if dscr >= COV_MIN else "breach", headroom=round(round(dscr, 2) - COV_MIN, 2))

golden = figures()
naive = figures(False, False, False, False, False)

if __name__ == "__main__":
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in golden.items()})
    import itertools
    T = ("shape_ok", "rec_ok", "pic_ok", "cash_ok", "ds_ok")
    for miss in [()] + [(t,) for t in T] + [("shape_ok", "rec_ok"), ("shape_ok", "pic_ok"), ("rec_ok", "pic_ok"), ("shape_ok", "rec_ok", "pic_ok")]:
        f = figures(**{t: False for t in miss}); K = ("gen","rev_h2","rev_q4","rev_dec","rev","om","ins","spares","admin","opex","cfads","ds")
        ok = [k for k in K if abs(round(f[k]) - round(golden[k])) <= (0 if k in ("gen", "ds") else 2)]
        n = len(ok) + sum((round(f["dscr"], 2) == round(golden["dscr"], 2), f["covenant"] == golden["covenant"], f["headroom"] == golden["headroom"]))
        print(f"{'+'.join(miss) or 'none':26}", round(f["dscr"], 4), f["covenant"], f["headroom"], n, round(n / 15, 2))
