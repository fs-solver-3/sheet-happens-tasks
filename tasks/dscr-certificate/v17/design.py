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

# ---- v16 REGISTER: on these days SCADA lost comms and repeated the previous day's figure; the main meter's closing
# register shows the true export (BSC meter advance reconciliation idea). gen_day stays the TRUE export. ----
REG_OPEN = 1846213
_held = []
for i in range(5, 364):
    if gen_day[i] - gen_day[i-1] >= 100 and days[i].month == days[i-1].month and (not _held or i - _held[-1] > 30 or (days[i].month == 12 and days[_held[-1]].month != 12)):
        _held.append(i)
HELD = _held
scada = list(gen_day)
for i in HELD: scada[i] = gen_day[i-1]
register = []
_r = REG_OPEN
for g in gen_day:
    _r += g; register.append(_r)
REGCLOSE = register

# ---- T7: PPA 4.1 once deducted a balancing charge of GBP 1.20/MWh from the strike price; those words are STRUCK
# THROUGH inside the live clause (deleted), so revenue is metered MWh x strike price with no deduction. ----
BAL_CHARGE = 1.20

def revenue(correct=True, months=range(1, 13), bal_ok=True, reg_ok=True):
    return round(sum(g * (price(d.month, correct) - (0 if bal_ok else BAL_CHARGE)) for d, g in zip(days, gen_day if reg_ok else scada) if d.month in months), 2)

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
       ("Lloyds Bank plc", "Account fees"), ("Fellgate Community Fund", "Community benefit payment"), ("BT Business", "SCADA comms line")]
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
# ---- v17: NARRATIVES. Every trade line says what it was for. PRIOR = goods/services received in 2025 (Terms 1.1: a
# year's operating costs are those for goods and services received in it); HALL = turbines outside the Project (T01-T14).
_drop = NONCASH.pop(0)
L[:] = [r for r in L if r is not _drop]
STMT = []
nr = random.Random(2604)
MON = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
PRIOR, HALL = [], []
def _svc(d, lo=3, hi=20):
    x = d - datetime.timedelta(days=nr.randint(lo, hi))
    return x if x.year == YEAR else None
def _when(x, kind):
    wk = x.isocalendar()[1]
    if kind == "Spares":
        return nr.choice([f"del'd {x:%d/%m}", f"rec'd {x.day} {MON[x.month-1]}", f"GRN wk {wk}", f"{MON[x.month-1]} delivery"])
    if kind == "O&M":
        return nr.choice([f"{MON[x.month-1]} visit", f"wk {wk}", f"attended {x:%d/%m}", f"job done {x.day} {MON[x.month-1]}"])
    return nr.choice([f"{MON[x.month-1]}", f"{MON[x.month-1]} work", f"time to {x:%d/%m}", f"wk {wk}"])
_gen = {"Unscheduled call-out", "Converter inspection", "Blade inspection", "Bolt torque campaign", "Unscheduled repair", "Crane hire", "Oil sampling"}
_adm = {"Bookkeeping", "Technical adviser fee", "Legal fees"}
for r in L:
    base = r[3].split(" — line")[0]; tail = r[3][len(base):]
    if r[4] == "O&M" and base in _gen:
        x = _svc(r[0]); r[3] = f"{base} T{nr.randint(1, 14):02d}" + (f", {_when(x, 'O&M')}" if x and nr.random() < .7 else "")
    elif r[4] == "Administration" and base in _adm:
        x = _svc(r[0]); r[3] = base + (f", {_when(x, 'A')}" if x and nr.random() < .7 else "")
    elif r[4] == "Spares" and not r[1].startswith("JNL") and r[2]:
        x = _svc(r[0], 2, 9); r[3] = base + (f", {_when(x, 'Spares')}" if x and nr.random() < .75 else "") + tail
def _pick(cat, sup, lo, hi, amt):
    c = [r for r in L if r[4] == cat and r[2] == sup and lo <= r[0].month <= hi and amt[0] <= r[5] <= amt[1] and not any(r is z for z in PRIOR + HALL)
         and sum(1 for q in L if q[1] == r[1]) == 1]
    return nr.choice(c)
for cat, sup, lo, hi, amt, txt in [
    ("Spares", "SKF UK", 2, 3, (1200, 4200), "Bearings, rec'd 18 Dec"), ("Spares", "Vestas Parts Ltd", 3, 4, (1200, 4200), "Filters and seals, GRN wk 47"),
    ("Spares", "Clyde Spares", 4, 5, (1200, 4200), "Pitch bearing parts, Nov delivery"), ("Spares", "Brammer Buck & Hickman", 1, 2, (1000, 4200), "Fixings, del'd 09/12"),
    ("Spares", "RS Components", 5, 6, (1200, 4200), "Electrical spares, del'd 27/11"),
    ("Administration", "Burges Salmon LLP", 3, 5, (900, 5200), "Legal fees, time to 12/12"), ("Administration", "Pennine Accountancy", 2, 4, (900, 5200), "Bookkeeping, Nov work"),
    ("Administration", "DNV Services UK", 1, 6, (1000, 5200), "Technical adviser fee, wk 50")]:
    r = _pick(cat, sup, lo, hi, amt); r[3] = txt; PRIOR.append(r)
for sup, lo, hi, txt in [("Rope Access Solutions", 4, 6, "Blade inspection T16"), ("RES Ops Ltd", 2, 12, "Unscheduled call-out, Hallside 33 kV switchroom"),
                        ("ABB Service", 6, 12, "Converter inspection T15"), ("Fluid Analysis Ltd", 7, 12, "Oil sampling T18")]:
    r = _pick("O&M", sup, lo, hi, (3000, 12500)); r[3] = txt; HALL.append(r)
OUT = PRIOR + HALL
def is_prior(r): return any(r is x for x in PRIOR)
def is_hall(r): return any(r is x for x in HALL)
CATS = ["O&M", "Insurance", "Land lease", "Grid charges", "Administration", "Spares"]

def line_gbp(r, eur_ok=True): return round(r[5] * EUR_GBP, 2) if (r[6] and eur_ok) else r[5]
def is_noncash(r): return any(r is x for x in NONCASH)
def opex(cat=None, eur_ok=True, cash_ok=True, mra_ok=True, prior_ok=True, hall_ok=True):
    return round(sum(line_gbp(r, eur_ok) for r in L
                     if (cat is None or (r[4] in cat if isinstance(cat, tuple) else r[4] == cat))
                     and not (cash_ok and is_noncash(r)) and not (prior_ok and is_prior(r)) and not (hall_ok and is_hall(r))), 2)

OTHER = ("Land lease", "Administration")

INT_H1, INT_H2 = 346300.00, 345650.00
# ---- debt service (agent's notice): sized so only a tariff miss flips the covenant ----
INTEREST = (INT_H1, INT_H2)
PRINCIPAL = (1055000.00, 1055000.00)
DS = sum(INTEREST) + sum(PRINCIPAL)
# ---- T6: the agent's statement lists payments RECEIVED in calendar 2026, including the 31 Dec 2025 interest
# instalment, which settled late on 2 Jan 2026. Facility 8.1 pays interest semi-annually on 30 Jun / 31 Dec and
# debt service is what FALLS DUE in the year, so it belongs to FY25 (the FY25 certificate already counts it). ----
INT_PRIOR = 351480.00
INT_FY25_H1 = 360820.00
assert INT_FY25_H1 + INT_PRIOR == 712300.00

def figures(tariff_ok=True, cash_ok=True, ds_ok=True, prior_ok=True, hall_ok=True, reg_ok=True):
    rv = lambda ms=range(1, 13): revenue(tariff_ok, ms, True, reg_ok)
    ox = lambda c=None: opex(c, True, cash_ok, True, prior_ok, hall_ok)
    rev = rv(); op = ox(); ds = DS if ds_ok else round(DS + INT_PRIOR, 2)
    cf = round(rev - op, 2); dscr = cf / ds
    return dict(gen=sum(gen_day if reg_ok else scada), rev_h1=rv(range(1, 7)), rev_h2=rv(range(7, 13)), rev_dec=rv([12]), rev_q4=rv([10, 11, 12]), rev=rev,
                om=ox("O&M"), ins=ox("Insurance"), grid=ox("Grid charges"), spares=ox("Spares"), admin=ox("Administration"), opex=op, cfads=cf, ds=ds, dscr=dscr,
                covenant="pass" if dscr >= COV_MIN else "breach", headroom=round(round(dscr, 2) - COV_MIN, 2))

golden = figures()
naive = figures(False, False, False, False, False, False)

if __name__ == "__main__":
    print("held", [(days[i].isoformat(), gen_day[i], scada[i]) for i in HELD])
    for r in OUT: print(r[0], r[1], r[2], "|", r[3], r[5])
    print("prior", round(sum(r[5] for r in PRIOR), 2), "hall", round(sum(r[5] for r in HALL), 2))
    print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in golden.items()})
    for nm, kw in [("miss picture", dict(tariff_ok=False)), ("cap", dict(tariff_ok="capped")), ("noncash", dict(cash_ok=False)), ("late int", dict(ds_ok=False)), ("prior", dict(prior_ok=False)), ("hall", dict(hall_ok=False)), ("reg", dict(reg_ok=False)), ("prior+hall", dict(prior_ok=False, hall_ok=False)), ("cap+prior+hall", dict(tariff_ok="capped", prior_ok=False, hall_ok=False))]:
        f = figures(**kw); print(f"{nm:14}", round(f["dscr"], 4), f["covenant"], f["headroom"], "same lines:", [k for k in ("gen","rev_h2","rev_q4","rev_dec","rev","om","ins","spares","admin","opex","cfads","ds","covenant","headroom") if f[k] == golden[k]])
