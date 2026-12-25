"""Fellgate DSCR v20 (2026-12-02): every trap used so far in one workbook (local only).
Three feeders carry the three generation traps; see figures() for one flag per trap."""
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

# ---- export by feeder: A = main meter register (SCADA repeats ten days), B = average MW x settlement-day hours, C = statements ----
MON3 = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
A_TRUE = [round(g * .36) for g in gen_day]
HELD = []
for i in range(5, 364):
    if A_TRUE[i] - A_TRUE[i-1] >= 36 and days[i].month == days[i-1].month and len(HELD) < 10 and (not HELD or i - HELD[-1] > 30 or (days[i].month == 12 and days[HELD[-1]].month != 12)):
        HELD.append(i)
A_SCADA = [A_TRUE[i-1] if i in HELD else a for i, a in enumerate(A_TRUE)]
REG_OPEN = 664237
REGCLOSE = []
for a in A_TRUE: REGCLOSE.append((REGCLOSE[-1] if REGCLOSE else REG_OPEN) + a)
SHORT, LONG = datetime.date(YEAR, 3, 29), datetime.date(YEAR, 10, 25)
def hours(d): return 23 if d == SHORT else 25 if d == LONG else 24
B_MW = [round(g * .36 / 24, 2) for g in gen_day]
B_MW[days.index(SHORT)] = 4.60; B_MW[days.index(LONG)] = 7.55
C_TRUE = {m: round(sum(g for d, g in zip(days, gen_day) if d.month == m) * .28) for m in range(1, 13)}
REISSUE = {2: C_TRUE[2] - 94, 8: C_TRUE[8] + 61}
MISDATED = {5: C_TRUE[5] - 138, 11: C_TRUE[11] - 386}
true_m = C_TRUE
lit_m = {m: MISDATED.get(m, C_TRUE[m]) for m in C_TRUE}
def feeders(m, reg=True, clock=True, rec=True):
    return (sum(a for d, a in zip(days, A_TRUE if reg else A_SCADA) if d.month == m),
            round(sum(round(w * (hours(d) if clock else 24), 2) for d, w in zip(days, B_MW) if d.month == m), 2),
            (C_TRUE if rec else lit_m)[m])
# ---- shape adjustment by quarter (GBP/MWh); the Oct-Dec row is struck through, fallback = strike price alone ----
SHAPE = {1: 0.85, 2: -0.40, 3: -0.55, 4: -1.10}

# ---- T7: PPA 4.1 once deducted a balancing charge of GBP 1.20/MWh from the strike price; those words are STRUCK
# THROUGH inside the live clause (deleted), so revenue is metered MWh x strike price with no deduction. ----
BAL_CHARGE = 1.20

def mwh(m, **k): return round(sum(feeders(m, **k)), 2)
def month_price(m, pic=True, cap=False, bal=True, shape=True):
    """cap=True applies the deleted cap; bal=False deducts the deleted charge; shape=False applies the withdrawn Q4 row"""
    q = (m - 1) // 3 + 1
    p = PRICE_H1 if m <= 6 else (PRICE_H2_TABLE if not pic else PRICE_H2_CAPPED if cap else PRICE_H2)
    return round(p + (0 if (q == 4 and shape) else SHAPE[q]) - (0 if bal else BAL_CHARGE), 2)
def revenue(months=range(1, 13), pk={}, fk={}):
    return round(sum(mwh(m, **fk) * month_price(m, **pk) for m in months), 2)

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
DUP = [DUP_DATE + datetime.timedelta(days=23), DUP_REF, "Northern Powergrid", "Q3 2026 DUoS", "Grid charges", DUP_TOTAL, False]
L.append(DUP)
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
L.append(MRA)
RECHARGE = [datetime.date(YEAR, 9, 22), ref("ADM"), "Burges Salmon LLP", "Legal fees", "Administration", 24800.00, False]
INSURED = [datetime.date(YEAR, 8, 14), ref("OM"), "Siemens Gamesa Renewable Energy Ltd", "Main bearing replacement T07", "O&M", 21750.00, False]
L += [RECHARGE, INSURED]

# ---- T2: euro invoices, plausible sizes, among similar GBP lines ----
EUR_LINES = [
    (datetime.date(YEAR, 5, 19), "Siemens Gamesa Renewable Energy Ltd", "Unscheduled repair", "O&M", 14860.00),
    (datetime.date(YEAR, 7, 2), "Global Wind Service", "Bolt torque campaign", "O&M", 11240.00),
    (datetime.date(YEAR, 8, 26), "Rope Access Solutions", "Blade inspection", "O&M", 9370.00),
    (datetime.date(YEAR, 10, 14), "Siemens Gamesa Renewable Energy Ltd", "Unscheduled repair", "O&M", 12650.00),
    (datetime.date(YEAR, 6, 9), "Aon UK Ltd", "Construction all risks run-off premium", "Insurance", 8920.00),
    (datetime.date(YEAR, 9, 3), "Vestas Parts Ltd", "Filters and seals", "Spares", 3760.00),
    (datetime.date(YEAR, 11, 3), "DNV Services UK", "Technical adviser fee", "Administration", 6450.00),
]
for d, s, desc, cat, a in EUR_LINES:
    L.append([d, ref({"O&M": "OM", "Insurance": "INS", "Spares": "SP"}.get(cat, "ADM")), s, desc, cat, a, True])
# ---- supplier statements keyed as invoices: each = three earlier invoices of that supplier ----
STMT = []
_sr = random.Random(414)
_spec = lambda r: r[6] or r[1].startswith("JNL") or any(r is x for x in NONCASH + [MRA, RECHARGE, INSURED, DUP])
def _single(r): return sum(1 for q in L if q[1] == r[1]) == 1
for sup, cat, y, m, dd in [("RES Ops Ltd", "O&M", YEAR, 4, 30), ("ABB Service", "O&M", YEAR, 9, 30), ("Clyde Spares", "Spares", YEAR, 5, 29), ("Pennine Accountancy", "Administration", YEAR, 7, 31)]:
    dt = datetime.date(y, m, dd)
    c = sorted([r for r in L if r[2] == sup and r[4] == cat and r[0] < dt and (dt - r[0]).days < 110 and not _spec(r) and _single(r) and r[5] > 250], key=lambda r: r[0])
    src = sorted(_sr.sample(c, 3), key=lambda r: r[0])
    row = [dt, ref(src[0][1].split("-")[0]), sup, src[0][3], cat, round(sum(r[5] for r in src), 2), False]
    L.append(row); STMT.append((row, src))

L.sort(key=lambda r: (r[0], r[1]))
# renumber refs in posting order so no line's ref looks out of sequence (NPG refs keep the supplier's own format)
_rn = random.Random(3307); _map = {}; _n = 4100
for r in L:
    if r[1].startswith("NPG-"): continue
    if r[1] not in _map:
        _n += _rn.randint(1, 9); _map[r[1]] = r[1].split("-")[0] + f"-{_n}"
    r[1] = _map[r[1]]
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
_keep = [x for x, _ in STMT] + [MRA, RECHARGE, INSURED, DUP]
_srcs = [z for _, y in STMT for z in y]
for r in L:
    if any(r is z for z in _keep) or r[6]: continue
    base = r[3].split(" — line")[0]; tail = r[3][len(base):]
    if r[4] == "O&M" and base in _gen:
        x = _svc(r[0]); r[3] = f"{base} T{nr.randint(1, 14):02d}" + (f", {_when(x, 'O&M')}" if x and nr.random() < .7 else "")
    elif r[4] == "Administration" and base in _adm:
        x = _svc(r[0]); r[3] = base + (f", {_when(x, 'A')}" if x and nr.random() < .7 else "")
    elif r[4] == "Spares" and not r[1].startswith("JNL") and r[2]:
        x = _svc(r[0], 2, 9); r[3] = base + (f", {_when(x, 'Spares')}" if x and nr.random() < .75 else "") + tail
def _pick(cat, sup, lo, hi, amt):
    c = [r for r in L if r[4] == cat and r[2] == sup and lo <= r[0].month <= hi and amt[0] <= r[5] <= amt[1] and not any(r is z for z in PRIOR + HALL + _keep + _srcs) and not r[6]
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
def is_(r, xs): return any(r is x for x in xs)
OUT = []
# output-linked charges (contract rate x metered MWh), worked on the Output charges tab
OUTPUT = [("Variable availability fee", "Siemens Gamesa Renewable Energy Ltd", "O&M", 1.60)]
def outchg(cat=None, fk={}):
    tot = round(sum(mwh(m, **fk) for m in range(1, 13)), 2)
    return round(sum(round(tot * r, 2) for _, _, c, r in OUTPUT if cat in (None, c)), 2)
INS_OLD, INS_NEW = 41280.00, 38940.00     # picture: Marsh endorsement cutting the 2026 operational all risks premium
CATS = ["O&M", "Insurance", "Land lease", "Grid charges", "Administration", "Spares"]

def line_gbp(r, eur=True): return round(r[5] * EUR_GBP, 2) if (r[6] and eur) else r[5]
def opex(cat=None, eur=True, cash=True, mra=True, stmt=True, dup=True, prior=True, hall=True, rech=True, insd=True):
    """True = trap caught. mra=False drops the gearbox (deleted words applied)."""
    drop = (NONCASH if cash else []) + ([] if mra else [MRA]) + ([x for x, _ in STMT] if stmt else []) + ([DUP] if dup else []) \
        + (PRIOR if prior else []) + (HALL if hall else []) + ([RECHARGE] if rech else []) + ([INSURED] if insd else [])
    return round(sum(line_gbp(r, eur) for r in L if cat in (None, r[4]) and not is_(r, drop)), 2)

OTHER = ("Land lease", "Administration")

INT_H1, INT_H2 = 346300.00, 345650.00
# ---- debt service (agent's notice): sized so only a tariff miss flips the covenant ----
INTEREST = (INT_H1, INT_H2)
PRINCIPAL = (959500.00, 959500.00)
DS = sum(INTEREST) + sum(PRINCIPAL)
# ---- T6: the agent's statement lists payments RECEIVED in calendar 2026, including the 31 Dec 2025 interest
# instalment, which settled late on 2 Jan 2026. Facility 8.1 pays interest semi-annually on 30 Jun / 31 Dec and
# debt service is what FALLS DUE in the year, so it belongs to FY25 (the FY25 certificate already counts it). ----
INT_PRIOR = 351480.00
INT_FY25_H1 = 360820.00
assert INT_FY25_H1 + INT_PRIOR == 712300.00

PK, FK = ("pic", "cap", "bal", "shape"), ("reg", "clock", "rec")
OK_ = ("eur", "cash", "mra", "stmt", "dup", "prior", "hall", "rech", "insd")
TRAP_FLAGS = ["pic", "cap", "bal", "shape", "reg", "clock", "rec", "shortsum"] + list(OK_) + ["endorse", "ds"]
def figures(miss=()):
    """miss = names of traps fallen for. For 'cap' that means applying the deleted cap (needs the picture)."""
    pk = {k: (k in miss) if k == "cap" else (k not in miss) for k in PK}
    fk = {k: k not in miss for k in FK}; ok = {k: k not in miss for k in OK_}
    rv = lambda ms: revenue(ms, pk, fk)
    rev = rv(range(1, 12)) if "shortsum" in miss else rv(range(1, 13))
    ox = lambda c=None: round(opex(c, **ok) + outchg(c, fk) - ((INS_OLD - INS_NEW) if "endorse" not in miss and c in (None, "Insurance") else 0), 2)
    op = ox(); ds = round(DS + (INT_PRIOR if "ds" in miss else 0), 2); cf = round(rev - op, 2); dscr = cf / ds
    return dict(gen=round(sum(mwh(m, **fk) for m in range(1, 13)), 2), rev_h2=rv(range(7, 13)), rev_q4=rv([10, 11, 12]), rev_dec=rv([12]), rev=rev,
                om=ox("O&M"), ins=ox("Insurance"), grid=ox("Grid charges"), spares=ox("Spares"), admin=ox("Administration"), opex=op, cfads=cf, ds=ds, dscr=dscr,
                covenant="pass" if dscr >= COV_MIN else "breach", headroom=round(round(dscr, 2) - COV_MIN, 2))
golden = figures()
# trap test: falls for everything except the late interest (so one line is right); the stale table price means the cap is never reached
naive = figures([t for t in TRAP_FLAGS if t not in ("ds", "cap")])
KEYS = ("gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds")
def score(f):
    n = sum(abs(round(f[k]) - round(golden[k])) <= (0 if k in ("gen", "ds") else 2) for k in KEYS)
    return n + (round(f["dscr"], 2) == round(golden["dscr"], 2)) + (f["covenant"] == golden["covenant"]) + (f["headroom"] == golden["headroom"])
if __name__ == "__main__":
    print(golden); print("naive", naive, score(naive)); print("held", len(HELD), "ledger", len(L))
    for x, y in STMT: print("stmt", x[0], x[1], x[2], x[5], [(r[1], r[5]) for r in y])
    for r in PRIOR + HALL: print(r[0], r[1], r[2], "|", r[3], r[5])
    for t in TRAP_FLAGS:
        f = figures([t]); print(f"{t:9}", round(f["dscr"], 4), f["covenant"], score(f), round(score(f) / 15, 2))
