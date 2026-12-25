"""v2 - Harborne Logistics invoice HL-24117 check for Caldwell Ceramics (week commencing 16 Nov 2026).

Rebuilt after model check #14 (v1 classification = too_easy) and a read of the guide's Logistics example.
Deliverable is per consignment: Rate (GBP per pallet) | Payable (GBP), then total payable and short-pay.

Traps (each lands on several rubric lines):
  T1 strike  - Contract Schedule 2 'Hartwell Homeware 66.00' row is fully STRUCK THROUGH (Amendment No. 1,
               1 Oct 2026, removed it). The invoice's zone B 78.00 is right; applying 66.00 short-pays 3 lines.
               The September check tab (correct when done) still uses 66.00 with live formulas.
  T2 picture - uncaptioned picture of Harborne's zone-change letter (19 Oct 2026) on the Consignees tab:
               EX and TQ postcodes move zone C -> B for collections from 2 Nov 2026. Invoice and the
               consignee master still say C. 3 lines (Dartmoor Kilns x2, Exe Valley Tiles). PL stays C.
  T3 acct    - Marrick Stores live Schedule 2 account rate 70.00 vs invoiced zone C 95.00.
  T4 cancel  - HL-6108 cancelled in the despatch log (deep, no POD) but invoiced -> pay nothing.
  T5 short   - HL-6109 POD export: 13 pallets signed of 15 invoiced.
  T6 zone    - HL-6105 Brindle & Co invoiced zone C; consignee master (postcode CV) says zone B.
"""
import random, datetime as dt

D = dt.date
ZONE_RATE = {"A": 62.00, "B": 78.00, "C": 95.00}
FUEL = 0.09
# T9: zone rates are last year's rate in force on 31 Dec, uplifted by the index (clause 8.2). Zone B had two 2025 rows.
UPLIFT = 0.038
HISTORY = [("2023A", "A", D(2023, 1, 1), 55.40), ("2023B", "B", D(2023, 1, 1), 70.20), ("2023C", "C", D(2023, 1, 1), 85.10),
           ("2023C", "C", D(2023, 9, 1), 84.60), ("2024A", "A", D(2024, 1, 1), 57.60), ("2024A", "A", D(2024, 5, 1), 57.20),
           ("2024B", "B", D(2024, 1, 1), 72.80), ("2024C", "C", D(2024, 1, 1), 88.20),
           ("2025A", "A", D(2025, 1, 1), 59.70), ("2025B", "B", D(2025, 1, 1), 75.10), ("2025C", "C", D(2025, 1, 1), 91.50),
           ("2025B", "B", D(2025, 7, 1), 74.60)]
def _up(x): return round(round(x * (1 + UPLIFT) + 1e-9, 1), 2)
def first_rate(z): return _up(next(h[3] for h in HISTORY if h[0] == "2025" + z))
TRUE_RATE = {z: _up([h[3] for h in HISTORY if h[0] == "2025" + z][-1]) for z in "ABC"}
assert {z: first_rate(z) for z in "ABC"} == ZONE_RATE
ACCOUNT_LIVE = {"Marrick Stores": 70.00}
ACCOUNT_STRUCK = {"Hartwell Homeware": 66.00}
REBATE_MIN, REBATE = 10, 0.05    # clause 4.3 volume rebate - STRUCK (deleted by Amendment No. 1)
LETTER_AREAS = ("EX", "TQ")          # zone C -> B from 2 Nov 2026 (picture only)
INVOICE_NO = "HL-24117"
INV_DATE = D(2026, 11, 23)
WEEK = D(2026, 11, 16)

# consignee master: code, name, town, postcode, region, km, harborne_zone (as held), delmont zone, booking-in, hours
_named = [
 ("C-1004", "Oakleigh Tiles", "Leek", "ST13 6LP", "Midlands", 18, "A"),
 ("C-1011", "Marrick Stores", "Gateshead", "NE8 3HU", "North East", 265, "C"),
 ("C-1017", "Hartwell Homeware", "Rugby", "CV21 1QN", "Midlands", 112, "B"),
 ("C-1023", "Dartmoor Kilns", "Bovey Tracey", "TQ13 9AL", "South West", 285, "C"),
 ("C-1029", "Brindle & Co", "Coventry", "CV6 5RS", "Midlands", 98, "B"),
 ("C-1036", "Exe Valley Tiles", "Exeter", "EX2 8PW", "South West", 262, "C"),
 ("C-1042", "Garrick Trade", "Stafford", "ST16 3DE", "Midlands", 29, "A"),
 ("C-1048", "Fenwick Supply", "Northampton", "NN5 7QP", "Midlands", 131, "B"),
 ("C-1055", "Plymouth Build Supplies", "Plymouth", "PL6 7BQ", "South West", 318, "C"),
]
NAMED = {r[1]: r for r in _named}

# invoice lines: id, consignee, invoiced zone, pallets invoiced, pallets signed (None = no POD), trap
LINES = [
 ("HL-6101", "Oakleigh Tiles", "A", 10, 10, None),
 ("HL-6102", "Marrick Stores", "C", 8, 8, "T3"),
 ("HL-6103", "Hartwell Homeware", "B", 12, 12, "T1"),
 ("HL-6104", "Dartmoor Kilns", "C", 14, 14, "T2"),
 ("HL-6105", "Brindle & Co", "C", 9, 9, "T6"),
 ("HL-6106", "Hartwell Homeware", "B", 7, 7, "T1"),
 ("HL-6107", "Exe Valley Tiles", "C", 11, 11, "T2"),
 ("HL-6108", "Garrick Trade", "A", 6, None, "T4"),
 ("HL-6109", "Fenwick Supply", "B", 15, 13, "T5"),
 ("HL-6110", "Plymouth Build Supplies", "C", 8, 8, None),
 ("HL-6111", "Hartwell Homeware", "B", 10, 10, "T1"),
 ("HL-6112", "Dartmoor Kilns", "C", 5, 5, "T2"),
 ("HL-6113", "Oakleigh Tiles", "A", 6, 6, None),
 ("HL-6114", "Kilnworth Tiles", "C", 9, 9, "T8"),   # new account, not on the consignee master
]
KILN_ROW = ["Kilnworth Tiles", "Swansea", "SA6 8QT", "Wales", 260, "C"]   # code assigned after the master is built
COLLECTED = {"HL-6101": 16, "HL-6102": 16, "HL-6103": 16, "HL-6104": 17, "HL-6105": 17, "HL-6106": 18,
             "HL-6107": 18, "HL-6108": 18, "HL-6109": 19, "HL-6110": 19, "HL-6111": 20, "HL-6112": 20, "HL-6113": 20, "HL-6114": 20}

def r2(x): return round(x + 1e-9, 2)
def inv_line(l):
    rate = ZONE_RATE[l[2]]; fr = r2(l[3] * rate); fu = r2(fr * FUEL); return rate, fr, fu, r2(fr + fu)
FREIGHT_SUM = r2(sum(inv_line(l)[1] for l in LINES))
FUEL_INV = r2(FREIGHT_SUM * FUEL)
INVOICED = r2(FREIGHT_SUM + FUEL_INV)        # carrier PDF shows freight per line; fuel at invoice level

def true_zone(name):
    pc = NAMED[name][3]
    if pc[:2] in LETTER_AREAS: return "B"
    return NAMED[name][6]
def lookup_zone(name):
    """What the clerk's VLOOKUP(code, master, 7, TRUE) returns: zone of the largest master code <= the account code."""
    code = NAMED[name][0]; best = None
    for r in CONSIGNEES:
        if int(r[0][2:]) <= int(code[2:]): best = r
    return best[6]

def solve(miss=()):
    """Payable per line. miss = set of trap ids the solver misses."""
    out = {}
    for cid, name, izone, pal, signed, trap in LINES:
        if "T4" not in miss and trap == "T4":
            out[cid] = (None, 0.00); continue
        zone = NAMED[name][6]
        if "T2" not in miss: zone = true_zone(name)
        if "T6" in miss and trap == "T6": zone = izone
        if "T8" in miss and trap == "T8": zone = lookup_zone(name)
        card = ZONE_RATE if "T9" in miss else TRUE_RATE
        rate = card[zone]
        if "T2" in miss and trap == "T2": rate = card[izone]
        if name in ACCOUNT_LIVE and "T3" not in miss: rate = ACCOUNT_LIVE[name]
        if name in ACCOUNT_STRUCK and "T1" in miss: rate = ACCOUNT_STRUCK[name]
        p = pal if ("T5" in miss or signed is None) else signed
        fr = r2(p * rate)
        if "T7" in miss and p >= REBATE_MIN: fr = r2(fr - r2(fr * REBATE))
        out[cid] = (rate, r2(fr * (1 + FUEL)))
    tot = r2(sum(v[1] for v in out.values()))
    return out, tot, r2(INVOICED - tot)


# ---------------- noise ----------------
rng = random.Random(2611)
TOWNS = [("Derby", "DE", "Midlands", "A"), ("Nottingham", "NG", "Midlands", "B"), ("Leicester", "LE", "Midlands", "B"),
         ("Birmingham", "B", "Midlands", "A"), ("Wolverhampton", "WV", "Midlands", "A"), ("Crewe", "CW", "North West", "A"),
         ("Manchester", "M", "North West", "A"), ("Leeds", "LS", "Yorkshire", "B"), ("Sheffield", "S", "Yorkshire", "A"),
         ("York", "YO", "Yorkshire", "B"), ("Bristol", "BS", "South West", "B"), ("Gloucester", "GL", "South West", "B"),
         ("Reading", "RG", "South East", "B"), ("Oxford", "OX", "South East", "B"), ("Cardiff", "CF", "Wales", "B"),
         ("Swansea", "SA", "Wales", "C"), ("Norwich", "NR", "East", "C"), ("Ipswich", "IP", "East", "C"),
         ("Newcastle", "NE", "North East", "C"), ("Carlisle", "CA", "North West", "C"), ("Truro", "TR", "South West", "C"),
         ("Torquay", "TQ", "South West", "C"), ("Barnstaple", "EX", "South West", "C"), ("Plymouth", "PL", "South West", "C"),
         ("Brighton", "BN", "South East", "C"), ("Lincoln", "LN", "East", "B"), ("Preston", "PR", "North West", "B")]
PFX = ["Tile", "Build", "Home", "Bathroom", "Floor", "Trade", "Interiors", "DIY", "Supplies", "Ceramics"]
SFX = ["Centre", "Depot", "Ltd", "& Sons", "Warehouse", "Direct", "Store", "Merchants"]
CONSIGNEES = list(_named)
used = {r[1] for r in _named}
code = 1060
while len(CONSIGNEES) < 96:
    t = rng.choice(TOWNS); nm = f"{t[0]} {rng.choice(PFX)} {rng.choice(SFX)}"
    if nm in used: continue
    used.add(nm); code += rng.randint(1, 6)
    pc = f"{t[1]}{rng.randint(1, 29)} {rng.randint(1, 9)}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}{rng.choice('ABDEFGHJLNPQRSTUWXYZ')}"
    CONSIGNEES.append((f"C-{code}", nm, t[0], pc, t[2], rng.randint(20, 330), t[3]))
# realistic road distance from Longton by town (named invoice accounts keep their own)
KM = {"Derby": 56, "Nottingham": 85, "Leicester": 84, "Birmingham": 73, "Wolverhampton": 55, "Crewe": 27, "Manchester": 72, "Leeds": 137,
      "Sheffield": 82, "York": 173, "Bristol": 205, "Gloucester": 154, "Reading": 220, "Oxford": 178, "Cardiff": 232, "Swansea": 262,
      "Norwich": 285, "Ipswich": 290, "Newcastle": 280, "Carlisle": 232, "Truro": 412, "Torquay": 330, "Barnstaple": 320, "Plymouth": 356,
      "Brighton": 315, "Lincoln": 143, "Preston": 118}
_named_km = {"Leek": 18, "Gateshead": 278, "Rugby": 98, "Bovey Tracey": 312, "Coventry": 92, "Exeter": 288, "Stafford": 25, "Northampton": 126, "Plymouth": 356}
def _km(r):
    if r[1] in NAMED: return r[:5] + (_named_km[r[2]],) + r[6:]
    return r[:5] + (KM[r[2]] + r[5] % 9 - 4,) + r[6:]
CONSIGNEES = [_km(tuple(r)) for r in CONSIGNEES]
rng.shuffle(CONSIGNEES)
_c = 1000
for k, r in enumerate(CONSIGNEES):          # codes assigned in shuffled order, so invoice accounts are spread out
    _c += rng.randint(1, 5); CONSIGNEES[k] = (f"C-{_c}",) + tuple(r[1:])
NAMED = {r[1]: r for r in CONSIGNEES if r[1] in NAMED}
_codes = [int(r[0][2:]) for r in CONSIGNEES]
for k in range(len(CONSIGNEES) - 1):            # place the new account right after an A/B account, in a code gap
    if k > 40 and CONSIGNEES[k][6] in "AB" and _codes[k + 1] - _codes[k] >= 2:
        KILN = (f"C-{_codes[k] + 1}",) + tuple(KILN_ROW); break
NAMED["Kilnworth Tiles"] = KILN
assert sum(1 for r in CONSIGNEES if r[3][:2] == "SA") >= 3 and all(r[6] == "C" for r in CONSIGNEES if r[3][:2] == "SA")

CARRIERS = ["Harborne Logistics", "Delmont Freight", "Kerr Pallet Network"]
DESPATCH = []   # date, booking, carrier, consignment no, cons code, consignee, pallets, depot, status, invoice
nseq = {"Harborne Logistics": 5200, "Delmont Freight": 81000, "Kerr Pallet Network": 330000}
day = D(2026, 1, 5); bk = 40100
inv_weeks = {}
while day <= D(2026, 11, 20):
    if day.weekday() < 5:
        for _ in range(rng.randint(2, 4)):
            car = rng.choices(CARRIERS, [5, 3, 2])[0]
            c = rng.choice(CONSIGNEES)
            if c[1] in NAMED and day >= WEEK: c = rng.choice(CONSIGNEES[:40])
            nseq[car] += rng.randint(1, 3)
            cn = {"Harborne Logistics": f"HL-{nseq[car]}", "Delmont Freight": f"DF{nseq[car]}", "Kerr Pallet Network": f"KPN-{nseq[car]}"}[car]
            if car == "Harborne Logistics" and day >= WEEK: continue
            st = "Cancelled" if rng.random() < 0.025 else "Collected"
            bk += 1
            DESPATCH.append([day, f"B{bk}", car, cn, c[0], c[1], rng.randint(3, 22), rng.choice(["Main works", "Longton store"]), st])
        if day >= WEEK:
            for l in LINES:
                if COLLECTED[l[0]] == day.day:
                    c = NAMED[l[1]]; bk += 1
                    DESPATCH.append([day, f"B{bk}", "Harborne Logistics", l[0], c[0], c[1], l[3], "Main works",
                                     "Cancelled" if l[5] == "T4" else "Collected"])
    day += dt.timedelta(days=1)
# a cancelled HL booking keeps 'Collected' only via the invoice; the log alone shows the cancellation
assert "HL-6101" not in [r[3] for r in DESPATCH if r[2] == "Harborne Logistics" and r[0] < WEEK]
CANCEL_ROW = 2 + [r[3] for r in DESPATCH].index("HL-6108")

# September check (correct when done): invoice HL-23960, w/c 14 Sep 2026
SEP = [("HL-5791", "Oakleigh Tiles", "A", 9, 9), ("HL-5793", "Hartwell Homeware", "B", 6, 6),
       ("HL-5794", "Marrick Stores", "C", 7, 7), ("HL-5797", "Dartmoor Kilns", "C", 12, 12),
       ("HL-5799", "Hartwell Homeware", "B", 8, 8), ("HL-5802", "Garrick Trade", "A", 13, 12),
       ("HL-5804", "Plymouth Build Supplies", "C", 6, 6), ("HL-5806", "Fenwick Supply", "B", 15, 15)]
# Harborne consignment numbers run up to the invoice week, and the Sep check lines are the log's bookings for w/c 14 Sep
_pre = [int(r[3][3:]) for r in DESPATCH if r[2] == "Harborne Logistics" and r[0] < WEEK]
def _hl(n): return 5200 + int((n - 5200) * 893 / (max(_pre) - 5200))
for r in DESPATCH:
    if r[2] == "Harborne Logistics" and r[0] < WEEK: r[3] = f"HL-{_hl(int(r[3][3:]))}"
_wk = (D(2026, 9, 14), D(2026, 9, 18))
_in = lambda r: r[2] == "Harborne Logistics" and _wk[0] <= r[0] <= _wk[1]
_lo = max(int(r[3][3:]) for r in DESPATCH if r[2] == "Harborne Logistics" and r[0] < _wk[0])
_hi = min(int(r[3][3:]) for r in DESPATCH if r[2] == "Harborne Logistics" and _wk[1] < r[0] < WEEK)
assert _hi - _lo > len(SEP), (_lo, _hi)
DESPATCH = [r for r in DESPATCH if not _in(r)]
SEP = [(f"HL-{_lo + 1 + k * (_hi - _lo - 2) // (len(SEP) - 1)}",) + t[1:] for k, t in enumerate(SEP)]
for k, t in enumerate(SEP):
    c = NAMED[t[1]]
    DESPATCH.append([_wk[0] + dt.timedelta(days=k * 5 // len(SEP)), "", "Harborne Logistics", t[0], c[0], t[1], t[3], "Main works", "Collected"])
DESPATCH.sort(key=lambda r: r[0])
for k, r in enumerate(DESPATCH): r[1] = f"B{40101 + k}"
CANCEL_ROW = 3 + [r[3] for r in DESPATCH].index("HL-6108")

def sep_rate(name, zone):
    if name in ACCOUNT_LIVE: return ACCOUNT_LIVE[name]
    if name in ACCOUNT_STRUCK: return ACCOUNT_STRUCK[name]
    return ZONE_RATE[zone]

# AP register (noise) + HL-24117 awaiting approval
AP = []
mon = D(2026, 1, 5); n = 22010
while mon <= D(2026, 11, 9):
    n += rng.randint(42, 50)
    AP.append([f"HL-{n}", "Harborne Logistics", mon + dt.timedelta(days=7), mon, round(rng.uniform(5200, 9800), 2)])
    mon += dt.timedelta(days=7)
for m in range(1, 11):
    AP.append([f"DF-{7700 + m * 13}", "Delmont Freight", D(2026, m, 28) if m != 2 else D(2026, 2, 27), D(2026, m, 1), round(rng.uniform(6100, 9400), 2)])
    AP.append([f"KPN-I{4410 + m * 7}", "Kerr Pallet Network", D(2026, m, 26), D(2026, m, 1), round(rng.uniform(2300, 4100), 2)])
SEP_INV = r2(sum(r2(r2(p * ZONE_RATE[z]) * (1 + FUEL)) for _, _, z, p, _ in SEP))
for r in AP:
    if r[1] == "Harborne Logistics" and r[3] == D(2026, 9, 14): r[4] = SEP_INV; SEP_NO = r[0]
AP.sort(key=lambda r: r[2])
AP.append([INVOICE_NO, "Harborne Logistics", INV_DATE, WEEK, INVOICED])

golden, G_TOTAL, G_SHORT = solve()
naive, N_TOTAL, N_SHORT = solve(miss=("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9"))   # trap test: every tempting wrong answer
PAL = {l[0]: (0 if l[4] is None else l[4]) for l in LINES}

if __name__ == "__main__":
    print("invoiced", INVOICED, "golden total", G_TOTAL, "short-pay", G_SHORT)
    print("naive total", N_TOTAL, "short", N_SHORT)
    for l in LINES: print(l[0], l[1], inv_line(l), golden[l[0]], naive[l[0]])
    print("kiln", KILN, "lookup ->", lookup_zone("Kilnworth Tiles")); print("despatch rows", len(DESPATCH), "cancel row", CANCEL_ROW, "consignees", len(CONSIGNEES), "AP", len(AP))
