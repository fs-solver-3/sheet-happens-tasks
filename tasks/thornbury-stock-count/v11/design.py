"""design.py - Thornbury Hydraulics Plant 2 FY26 year-end count: all data, planted traps, golden and trap answers.
Everything downstream (emit_xlsx.py, gen_parts.py) reads from here, so no count is typed twice."""
import random, datetime as dt
from decimal import Decimal as Dm, ROUND_HALF_UP

R = random.Random(20261130)
D = dt.date
COUNT_DAY = D(2026, 11, 30)
FREEZE = "14:00"

def money(x):
    return Dm(str(x)).quantize(Dm("0.01"), rounding=ROUND_HALF_UP)

# ---------------------------------------------------------------- item master
FAMS = [  # prefix, description stem, category, uom, cost range, qty range, pack
    ("HB", "Bearing housing", "Machined parts", "EA", (22, 60), (40, 320), 1),
    ("SP", "Shaft pin", "Machined parts", "EA", (1.1, 4.8), (300, 2600), 1),
    ("FL", "Flange", "Machined parts", "EA", (30, 95), (20, 160), 1),
    ("HV", "Seal kit", "Seals", "EA", (4.2, 16), (120, 900), 1),
    ("BF", "Bolt", "Fasteners", "EA", (0.06, 0.42), (1500, 9000), 1),
    ("HC", "Cylinder tube", "Cylinders", "EA", (70, 190), (20, 180), 1),
    ("PV", "Pump valve body", "Valves", "EA", (48, 120), (20, 260), 1),
    ("GK", "Gasket", "Seals", "EA", (0.3, 1.9), (300, 2400), 50),
    ("MB", "Manifold block", "Manifolds", "EA", (38, 140), (20, 160), 1),
    ("OR", "O-ring", "Seals", "EA", (0.04, 0.35), (2000, 12000), 100),
    ("CV", "Check valve", "Valves", "EA", (12, 46), (40, 400), 1),
    ("HS", "Hose assembly", "Hoses", "EA", (9, 38), (30, 380), 1),
]
items = {}   # code -> dict
def add_item(code, desc, cat, uom, cost, pack, make):
    assert code not in items, code
    per = 100 if cost < 1 else 1
    price = money(Dm(str(cost)) * per)                  # ERP standard price per price unit, 2 dp
    items[code] = dict(code=code, desc=desc, cat=cat, uom=uom, cost=price / per, price=price, per=per, pack=pack, make=make)

SIZES = ["10", "12", "16", "20", "25", "32", "40", "50", "63", "80"]
for pre, stem, cat, uom, (lo, hi), _, pack in FAMS:
    used = set()
    for i in range(27):
        while True:
            n = R.randint(1000, 9999) if pre not in ("BF",) else None
            code = f"{pre}-{n}" if n else f"BF-M{R.choice(['6','8','10','12','16'])}x{R.choice(['20','25','30','35','40','50','60'])}"
            if code not in used and code not in items:
                break
        used.add(code)
        desc = f"{stem} {R.choice(SIZES)}mm" if pre not in ("BF",) else f"Hex bolt {code[3:].replace('x',' x ')} 8.8 zinc"
        make = "Make" if cat in ("Machined parts", "Manifolds") else "Buy"
        add_item(code, desc, cat, uom, round(R.uniform(lo, hi), 2), pack, make)

# planted items (fixed codes); drop any random code that collides first
PLANT = {
    "HB-2210": ("Bearing housing 63mm", "Machined parts", "EA", 38.40, 1, "Make"),
    "SP-1045": ("Shaft pin 16mm", "Machined parts", "EA", 2.15, 1, "Make"),
    "FL-6630": ("Flange 80mm SAE", "Machined parts", "EA", 64.75, 1, "Make"),
    "HV-3120": ("Seal kit 50mm rod", "Seals", "EA", 9.40, 1, "Buy"),
    "BF-M10x40": ("Hex bolt M10 x 40 8.8 zinc", "Fasteners", "EA", 0.14, 1, "Buy"),
    "HC-5530": ("Cylinder tube 80mm bore", "Cylinders", "EA", 118.00, 1, "Buy"),
    "PV-4417": ("Pump valve body 25mm", "Valves", "EA", 71.30, 1, "Buy"),
    "PV-4471": ("Pump valve body 32mm", "Valves", "EA", 78.90, 1, "Buy"),
    "GK-220": ("Gasket 63mm flange", "Seals", "EA", 0.85, 50, "Buy"),
    "P2-900": ("P2-900 gear pump, finished", "Finished pumps", "EA", 1140.00, 1, "Make"),
    "MB-610": ("Manifold block 4-station", "Manifolds", "EA", 57.25, 1, "Make"),
    "CV-3315": ("Check valve 20mm", "Valves", "EA", 24.60, 1, "Buy"),
    "HS-2208": ("Hose assembly 1/2in x 1.2m", "Hoses", "EA", 18.35, 1, "Buy"),
    "FL-7740": ("Flange 100mm SAE", "Machined parts", "EA", 88.2, 1, "Make"),
    "CV-2268": ("Check valve 12mm", "Valves", "EA", 15.7, 1, "Buy"),
    "MB-844": ("Manifold block 2-station", "Manifolds", "EA", 41.35, 1, "Make"),
    "HS-5512": ("Hose assembly 3/4in x 2m", "Hoses", "EA", 22.45, 1, "Buy"),
    "HB-3384": ("Bearing housing 80mm", "Machined parts", "EA", 44.1, 1, "Make"),
    "SP-2290": ("Shaft pin 25mm", "Machined parts", "EA", 3.05, 1, "Make"),
    "HV-4402": ("Seal kit 63mm shaft", "Seals", "EA", 12.8, 1, "Buy"),
    "CV-5120": ("Check valve 32mm", "Valves", "EA", 31.40, 1, "Buy"),
    "OR-3150": ("O-ring 50 x 3 NBR", "Seals", "EA", 0.124, 100, "Buy"),
    "HC-6610": ("Cylinder tube 100mm bore", "Cylinders", "EA", 142.50, 1, "Buy"),
    "HS-7710": ("Hose assembly 1in x 3m", "Hoses", "EA", 26.40, 1, "Buy"),
    "CV-1190": ("Check valve 10mm", "Valves", "EA", 19.80, 1, "Buy"),
    "HS-3307": ("Hose assembly 3/8in x 1m", "Hoses", "EA", 14.60, 1, "Buy"),
    "CV-6604": ("Check valve 16mm", "Valves", "EA", 21.30, 1, "Buy"),
    "FL-5518": ("Flange 63mm SAE", "Machined parts", "EA", 52.40, 1, "Make"),
    "HC-7720": ("Cylinder tube 125mm bore", "Cylinders", "EA", 168.00, 1, "Buy"),
    "MB-912": ("Manifold block 6-station", "Manifolds", "EA", 96.50, 1, "Make"),
    "FL-8830": ("Flange 125mm SAE", "Machined parts", "EA", 112.40, 1, "Make"),
    "PV-6650": ("Pump valve body 40mm", "Valves", "EA", 104.20, 1, "Buy"),
}
for c in PLANT:
    items.pop(c, None)
for c, (desc, cat, uom, cost, pack, make) in PLANT.items():
    add_item(c, desc, cat, uom, cost, pack, make)
# a few more finished pumps for realism
for c, desc, cost in [("P2-450", "P2-450 gear pump, finished", 860.00), ("P2-620", "P2-620 gear pump, finished", 975.00),
                      ("P2-1200", "P2-1200 gear pump, finished", 1385.00), ("P3-300", "P3-300 piston pump, finished", 2210.00)]:
    add_item(c, desc, "Finished pumps", "EA", cost, 1, "Make")

CODES = sorted(items)

# ---------------------------------------------------------------- bins
bins = {}   # loc -> dict(zone, type, item, cap)
def add_bin(loc, zone, typ, item, cap):
    assert loc not in bins, loc
    bins[loc] = dict(loc=loc, zone=zone, type=typ, item=item, cap=cap)

rack_locs = [f"R{r:02d}-{p:02d}" for r in range(1, 41) for p in range(1, 17)]
R.shuffle(rack_locs)
fixed_bins = {"HB-2210": "R03-07", "SP-1045": "R05-02", "FL-6630": "R11-09", "HV-3120": "R16-04",
              "BF-M10x40": "R02-14", "HC-5530": "R14-02", "PV-4417": "R07-11", "PV-4471": "R07-12",
              "GK-220": "R18-06", "MB-610": "R22-05",
              "HC-7720": "R31-02", "MB-912": "R31-05", "FL-8830": "R31-07", "PV-6650": "R31-09"}
BAY31 = {f"R31-{p:02d}" for p in range(1, 17)}
pool = [l for l in rack_locs if l not in fixed_bins.values() and l != "R14-03" and l not in BAY31]
for code in CODES:
    if items[code]["cat"] == "Finished pumps":
        loc = {"P2-450": "FG-01", "P2-620": "FG-02", "P2-900": "FG-03", "P2-1200": "FG-04", "P3-300": "FG-05"}[code]
        add_bin(loc, "Finished goods", "Floor lane", code, "6 pallets")
    else:
        loc = fixed_bins.get(code) or pool.pop()
        cap = "1 pallet" if items[code]["cat"] in ("Cylinders", "Machined parts", "Manifolds", "Valves") else "Shelf"
        add_bin(loc, "Racking", "Pallet" if cap == "1 pallet" else "Shelf", code, cap)
    items[code]["bin"] = loc
add_bin("R14-03", "Racking", "Pallet", "HC-5530", "1 pallet")
add_bin("FG-06", "Finished goods", "Floor lane", "Finished goods overflow", "6 pallets")      # overflow pallet position for HC-5530
for i in range(1, 7):
    add_bin(f"VMI-{i:02d}", "Line side", "VMI bin", "Kellan Fixings stock", "Supplier managed")
add_bin("DOCK-CAGE", "Goods in", "Quarantine cage", "Goods received after freeze", "Floor")

# ---------------------------------------------------------------- book stock + tags
book = {}
tagrecs = []   # dict(loc,item,lot,qty,remark,team_hint)
def lot_for(code, k):
    return f"L26-{R.randint(1000, 1799)}"
LOTS = set()
def newlot(code):
    while True:
        l = f"L26-{R.randint(1000, 1799)}"
        if l not in LOTS:
            LOTS.add(l); return l

PLANTED = set(PLANT) | {"P2-620", "P2-450", "P3-300", "P2-1200"}
for code in CODES:
    it = items[code]
    if code in PLANTED:
        continue
    fam = [f for f in FAMS if code.startswith(f[0])]
    qlo, qhi = fam[0][5] if fam else (8, 40)
    q = R.randint(qlo, qhi)
    if it["pack"] > 1:
        q = q // it["pack"] * it["pack"] + R.choice([0, 0, it["pack"] // 2])
    book[code] = q
    nt = R.choice([1, 1, 1, 2, 2, 3]) if q > 30 else 1
    parts = []
    rem = q
    for k in range(nt - 1):
        p = R.randint(1, max(1, rem // 2)); parts.append(p); rem -= p
    parts.append(rem)
    for k, p in enumerate(parts):
        loc = it["bin"] if k == 0 else None
        tagrecs.append(dict(loc=loc, item=code, lot=newlot(code), qty=p, remark=""))

# planted book quantities and their tags --------------------------------------
# Genuine losses (T8 values): book vs counted
book["HB-2210"] = 240; tagrecs += [dict(loc="R03-07", item="HB-2210", lot=newlot(0), qty=148, remark=""),
                                   dict(loc=None, item="HB-2210", lot=newlot(0), qty=80, remark="")]
book["SP-1045"] = 1850; tagrecs += [dict(loc="R05-02", item="SP-1045", lot=newlot(0), qty=1812, remark="")]
book["FL-6630"] = 96; tagrecs += [dict(loc="R11-09", item="FL-6630", lot=newlot(0), qty=94, remark="")]
# T1 dock receipt: book 520, own stock counted 515, plus 400 in the dock cage
HV_GRN_LOT = newlot(0)
book["HV-3120"] = 520; tagrecs += [dict(loc="R16-04", item="HV-3120", lot=newlot(0), qty=315, remark=""),
                                   dict(loc=None, item="HV-3120", lot=newlot(0), qty=200, remark=""),
                                   dict(loc="DOCK-CAGE", item="HV-3120", lot=HV_GRN_LOT, qty=400, remark="")]
# T2 VMI: own 4,120 counted vs book 4,200; 2,500 supplier-owned in VMI-02/VMI-03 counted too
book["BF-M10x40"] = 4200; tagrecs += [dict(loc="R02-14", item="BF-M10x40", lot="", qty=4120, remark=""),
                                      dict(loc="VMI-02", item="BF-M10x40", lot="", qty=1500, remark=""),
                                      dict(loc="VMI-03", item="BF-M10x40", lot="", qty=1000, remark="")]
# T3 duplicate tag: true 136 vs book 140; the R14-03 pallet (lot L26-1184, 36) is tagged twice
DUP_LOT = "L26-1184"; LOTS.add(DUP_LOT)
book["HC-5530"] = 140; tagrecs += [dict(loc="R14-02", item="HC-5530", lot=newlot(0), qty=100, remark=""),
                                   dict(loc="R14-03", item="HC-5530", lot=DUP_LOT, qty=36, remark="", dup="first")]
# T4 transposed: 60 of PV-4471 (lot 4471-B26-091) in R07-12 written as PV-4417
PV_LOT = "B26-0917"
book["PV-4417"] = 210; book["PV-4471"] = 75
tagrecs += [dict(loc="R07-11", item="PV-4417", lot=newlot(0), qty=160, remark=""),
            dict(loc=None, item="PV-4417", lot=newlot(0), qty=48, remark=""),
            dict(loc="R07-12", item="PV-4417", lot=PV_LOT, qty=60, remark="", transposed=True),
            dict(loc=None, item="PV-4471", lot=newlot(0), qty=14, remark="")]
# T8 extra genuine losses (valued at struck re-cost if missed)
book["CV-3315"] = 180; tagrecs += [dict(loc=None, item="CV-3315", lot=newlot(0), qty=176, remark="")]
book["HS-2208"] = 64; tagrecs += [dict(loc=None, item="HS-2208", lot=newlot(0), qty=61, remark="")]
# T10 backdated GRN: 120 CV-5120 arrived 1 Dec 08:05, GRN posted with posting date 30 Nov -> in book, not counted
CV_LOT = newlot(0)
book["CV-5120"] = 300; tagrecs += [dict(loc=None, item="CV-5120", lot=newlot(0), qty=178, remark="")]
book["FL-7740"] = 58; tagrecs += [dict(loc=None, item="FL-7740", lot=newlot(0), qty=57, remark="")]
book["CV-2268"] = 240; tagrecs += [dict(loc=None, item="CV-2268", lot=newlot(0), qty=234, remark="")]
book["MB-844"] = 75; tagrecs += [dict(loc=None, item="MB-844", lot=newlot(0), qty=73, remark="")]
book["HS-5512"] = 130; tagrecs += [dict(loc=None, item="HS-5512", lot=newlot(0), qty=125, remark="")]
# T11 kitted works order WO-26-0412 (12 x P2-1200): components at the line, not on stores tags, still in book until backflush
book["HB-3384"] = 150; tagrecs += [dict(loc=None, item="HB-3384", lot=newlot(0), qty=136, remark="")]
book["SP-2290"] = 900; tagrecs += [dict(loc=None, item="SP-2290", lot=newlot(0), qty=873, remark="")]
book["HV-4402"] = 410; tagrecs += [dict(loc=None, item="HV-4402", lot=newlot(0), qty=397, remark="")]
# T12 price unit: OR-3150 genuine loss of 450 EA; standard price 12.40 per 100
book["OR-3150"] = 9800; tagrecs += [dict(loc=None, item="OR-3150", lot="", qty=6150, remark=""),
                                    dict(loc=None, item="OR-3150", lot="", qty=3200, remark="")]
# T13 post-freeze scrap: 60 HC-6610 tagged at SCRAP_LOC; QA then scrapped 8 of them (posted 30 Nov 16:05) -> book 52 already net of them
book["HC-6610"] = 52; tagrecs += [dict(loc=None, item="HC-6610", lot=newlot(0), qty=60, remark="", scrapped=True)]
# T15 roll-up tags: one team also wrote a bay-total tag per item, keyed against an empty overflow bin at the end of the bay,
# equal to the sum of that item's position tags
ROLLUP_LOC = {"HC-7720": "R31-11", "MB-912": "R31-12", "FL-8830": "R31-13", "PV-6650": "R31-14"}
ROLLUP = {"HC-7720": (66, [("R31-02", 24), ("R31-03", 24), ("R31-04", 16)]),
          "MB-912": (29, [("R31-05", 18), ("R31-06", 10)]),
          "FL-8830": (34, [("R31-07", 20), ("R31-08", 14)]),
          "PV-6650": (45, [("R31-09", 30), ("R31-10", 12)])}
for _c, (_bk, _locs) in ROLLUP.items():
    book[_c] = _bk
    for _l, _q in _locs:
        tagrecs.append(dict(loc=_l, item=_c, lot=newlot(0), qty=_q, remark=""))
    tagrecs.append(dict(loc=ROLLUP_LOC[_c], item=_c, lot="", qty=sum(q for _, q in _locs), remark="", rollup=True))
for _l in ["R31-03", "R31-04", "R31-06", "R31-08", "R31-10", "R31-11", "R31-12", "R31-13", "R31-14"]:
    add_bin(_l, "Racking", "Overflow", "Overflow (any item)", "1 pallet")
# T5 UOM: GK-220 book 780 EA; 15 sealed boxes of 50 + 24 loose
book["GK-220"] = 780; tagrecs += [dict(loc="R18-06", item="GK-220", lot="", qty=15, remark="15 bx sealed", uom=True),
                                  dict(loc=None, item="GK-220", lot="", qty=24, remark="loose")]
# T6 in transit: book 88 includes 24 on trailer to Plant 1; counted 61; true on hand vs book-after-transfer 64 -> -3
book["P2-900"] = 88; tagrecs += [dict(loc="FG-03", item="P2-900", lot="", qty=40, remark=""),
                                 dict(loc=None, item="P2-900", lot="", qty=21, remark="")]
# T9 customer-owned: 2 Calvert Agri pumps in for repair (RMA-2611-04) counted as P2-620; own 29 vs book 30
book["P2-620"] = 30; tagrecs += [dict(loc="FG-02", item="P2-620", lot="", qty=29, remark=""),
                                 dict(loc=None, item="P2-620", lot="", qty=2, remark="", rma=True)]
# T7 recount: book 102; tag 120; recount sheet (picture) 108. The same sheet RC-07 also recounts HS-7710 and CV-1190
book["MB-610"] = 102; tagrecs += [dict(loc="R22-05", item="MB-610", lot=newlot(0), qty=120, remark="", recount=True)]
book["HS-7710"] = 80; tagrecs += [dict(loc=None, item="HS-7710", lot=newlot(0), qty=88, remark="", rc=78)]
book["CV-1190"] = 52; tagrecs += [dict(loc=None, item="CV-1190", lot=newlot(0), qty=45, remark="", rc=50)]
book["HS-3307"] = 120; tagrecs += [dict(loc=None, item="HS-3307", lot=newlot(0), qty=132, remark="", rc=118)]
book["CV-6604"] = 64; tagrecs += [dict(loc=None, item="CV-6604", lot=newlot(0), qty=58, remark="", rc=63)]
book["FL-5518"] = 40; tagrecs += [dict(loc=None, item="FL-5518", lot=newlot(0), qty=46, remark="", rc=39)]
book["P2-1200"] = 14; tagrecs += [dict(loc="FG-04", item="P2-1200", lot="", qty=14, remark=""),
                                  dict(loc=None, item="P2-1200", lot="", qty=1, remark="", rma3=True)]
# T9b: a P3-300 on the same Calvert returns note; own 9 vs book 9
book["P3-300"] = 9; tagrecs += [dict(loc="FG-05", item="P3-300", lot="", qty=9, remark=""),
                                dict(loc=None, item="P3-300", lot="", qty=1, remark="", rma2=True)]
# T14 premature transfer: TO for 18 P2-450 posted dated 30 Nov, but the pumps were still in lane FG-01 at the count and left 1 Dec 06:50
book["P2-450"] = 24; tagrecs += [dict(loc="FG-01", item="P2-450", lot="", qty=29, remark=""),
                                 dict(loc="FG-06", item="P2-450", lot="", qty=12, remark="")]

# overflow locations for second/third tags
for t in tagrecs:
    if t["loc"] is None:
        t["loc"] = pool.pop()
        add_bin(t["loc"], "Racking", "Overflow", "Overflow (any item)", "1 pallet")

# ---------------------------------------------------------------- tag numbering by team
TEAMS = 13; FIRST = 2001; PER = 50
def zone_key(t):
    l = t["loc"]
    return (0 if l.startswith("R") else 1 if l.startswith("FG") else 2 if l.startswith("VMI") else 3, l)
ordered = sorted(tagrecs, key=zone_key)
dup_rec = [t for t in ordered if t.get("dup") == "first"][0]
# fill teams: each team uses 40-48 of its 50 tags, rest void/unused
tags = []
idx = 0
team_counts = []
names = ["A. Okafor", "J. Pratt", "S. Malik", "D. Rees", "K. Lowe", "M. Ainsworth", "P. Nowak", "R. Chandler",
         "T. Haigh", "L. Barker", "C. Doyle", "N. Patel", "E. Whitfield", "G. Hollis", "B. Szabo", "F. Kerr",
         "H. Mensah", "I. Dunn", "O. Varga", "W. Clegg", "Y. Iqbal", "Z. Booth", "V. Ruiz", "U. Ashby", "Q. Lamb", "X. Tait"]
remaining = list(ordered)
n_total = len(remaining)
per_team = [n_total // TEAMS + (1 if i < n_total % TEAMS else 0) for i in range(TEAMS)]
team_of = {}
voids = []
for tm in range(TEAMS):
    start = FIRST + tm * PER
    k = per_team[tm]
    chunk = remaining[:k]; remaining = remaining[k:]
    no = start
    counter, checker = names[2 * tm], names[2 * tm + 1]
    for j, t in enumerate(chunk):
        if j in (7, 23) and tm in (2, 5, 9):          # spoiled tags, voided
            voids.append(dict(tag=no, team=tm + 1, reason="Spoiled - written in error"))
            no += 1
        t2 = dict(t); t2.update(tag=no, team=tm + 1, counter=counter, checker=checker)
        tags.append(t2); no += 1
    team_counts.append((tm + 1, start, start + PER - 1, counter, checker, no - start))
# duplicate: the next team also tagged the R14-03 pallet, as its last tag
dup_first = [t for t in tags if t.get("dup") == "first"][0]
tm = dup_first["team"]  # the other team is the next one
other = tm + 1
used = [t["tag"] for t in tags if t["team"] == other] + [v["tag"] for v in voids if v["team"] == other]
dup_no = max(used) + 1
tags.append(dict(loc="R14-03", item="HC-5530", lot=DUP_LOT, qty=36, remark="", tag=dup_no, team=other,
                 counter=names[2 * (other - 1)], checker=names[2 * (other - 1) + 1], dup="second"))
team_counts = [(a, b, c, d, e, (f + 1 if a == other else f)) for a, b, c, d, e, f in team_counts]
tags.sort(key=lambda t: t["tag"])
assert len({t["tag"] for t in tags}) == len(tags)
assert not ({t["tag"] for t in tags} & {v["tag"] for v in voids})

def tag_of(pred):
    r = [t for t in tags if pred(t)]
    assert len(r) == 1, r
    return r[0]
TAG_DUP1 = dup_first["tag"]; TAG_DUP2 = dup_no
TAG_PV = tag_of(lambda t: t.get("transposed"))["tag"]
TAG_GK = tag_of(lambda t: t.get("uom"))["tag"]
TAG_MB = tag_of(lambda t: t.get("recount"))["tag"]
TAG_DOCK = tag_of(lambda t: t["loc"] == "DOCK-CAGE")["tag"]
TAG_VMI = [t["tag"] for t in tags if t["loc"].startswith("VMI")]
TAG_RMA = tag_of(lambda t: t.get("rma"))["tag"]
TAG_RMA2 = tag_of(lambda t: t.get("rma2"))["tag"]
TAG_RMA3 = tag_of(lambda t: t.get("rma3"))["tag"]
TAG_SCR = tag_of(lambda t: t.get("scrapped"))["tag"]

# ---------------------------------------------------------------- recount register (RC-07 only in the picture)
other_tags = [t for t in tags if t["item"] not in PLANTED and t["qty"] >= 10]
R.shuffle(other_tags)
recounts = []
rc_samples = sorted(other_tags[:8], key=lambda t: t["tag"])
for i, t in enumerate(rc_samples[:6]):
    recounts.append(dict(rc=f"RC-{i+1:02d}", tag=t["tag"], item=t["item"], loc=t["loc"], qty=t["qty"], recount=t["qty"]))
RC07 = dict(rc="RC-07", tag=TAG_MB, item="MB-610", loc="R22-05", qty=120, recount=108)
RC07_ROWS = [dict(tag=TAG_MB, item="MB-610", loc="R22-05", qty=120, recount=108)] + \
            [dict(tag=t["tag"], item=t["item"], loc=t["loc"], qty=t["qty"], recount=t["rc"]) for t in tags if t.get("rc")]
RC07_ROWS.sort(key=lambda x: x["tag"])
for i, t in enumerate(rc_samples[6:8]):
    recounts.append(dict(rc=f"RC-{i+8:02d}", tag=t["tag"], item=t["item"], loc=t["loc"], qty=t["qty"], recount=t["qty"]))

# ---------------------------------------------------------------- standard costs (struck withdrawn rows for T8)
# struck rows: most are a withdrawn Q4 re-cost (01-Oct-26); FY27 holds the FY27 cost roll effective 01-Dec-26 (after the count)
FY27 = []
STRUCK = {"PV-4417": 74.90, "HS-7710": 28.10, "CV-1190": 21.20, "HS-3307": 15.60, "CV-5120": 33.60, "PV-4471": 80.90, "P2-620": 1020.00, "P2-900": 1195.00, "SP-2290": 3.30, "P2-450": 905.00, "HV-3120": 9.95, "HC-5530": 124.60, "HB-3384": 47.30, "HB-2210": 41.20, "SP-1045": 2.35, "FL-6630": 69.80, "CV-3315": 26.90, "HS-2208": 19.95, "FL-7740": 94.1, "CV-2268": 16.9, "MB-844": 44.8, "HS-5512": 23.95}

# ---------------------------------------------------------------- logs
SUPPLIERS = ["Kellan Fixings", "Arden Seals", "Mercia Castings", "Hollin Valves", "Tamar Tube", "Brierley Hose",
             "Castleford Bearings", "Penistone Gaskets"]
buy_codes = [c for c in CODES if items[c]["make"] == "Buy"]
dock, grns = [], []
grn_no = 11790
po_no = 4500318
def addreceipt(day, tm, code, qty, lot, supplier, post_day, post_tm, bay):
    global grn_no, po_no
    grn_no += R.randint(1, 3); po_no += R.randint(3, 40)
    g = f"GR-26-{grn_no}"; p = f"PO{po_no}"
    dock.append(dict(day=day, tm=tm, po=p, supplier=supplier, item=code, qty=qty, bay=bay, grn=g))
    grns.append(dict(grn=g, po=p, item=code, qty=qty, lot=lot, day=post_day, tm=post_tm, user=R.choice(["GIN-JH", "GIN-SM", "GIN-RT"])))
    return g
receipts_plan = []
for day in [COUNT_DAY - dt.timedelta(days=d) for d in range(9, -3, -1)]:
    if day.weekday() >= 5:
        continue
    n = R.randint(5, 9)
    times = sorted(f"{R.randint(7, 15):02d}:{R.randint(0, 59):02d}" for _ in range(n))
    for tm in times:
        if day == COUNT_DAY and tm >= FREEZE:
            continue
        receipts_plan.append((day, tm))
# earlier lots that the tags reference (HC-5530 dup lot, PV-4471 lot) appear as October receipts
grns_old = []
for code, qty, lot, day in [("HC-5530", 36, DUP_LOT, D(2026, 10, 14)), ("PV-4471", 60, PV_LOT, D(2026, 10, 21)),
                            ("PV-4417", 160, None, D(2026, 10, 6)), ("HC-5530", 100, None, D(2026, 9, 29))]:
    grn_no += 1; po_no += 7
    lot = lot or [t for t in tags if t["item"] == code and t["qty"] == qty][0]["lot"]
    grns_old.append(dict(grn=f"GR-26-{grn_no}", po=f"PO{po_no}", item=code, qty=qty, lot=lot, day=day,
                         tm=f"{R.randint(8, 15):02d}:{R.randint(0, 59):02d}", user="GIN-SM"))
grn_no += 40; po_no += 300
for day, tm in receipts_plan:
    code = R.choice(buy_codes)
    while code in PLANTED:
        code = R.choice(buy_codes)
    q = max(1, int(book[code] * R.uniform(0.1, 0.5)))
    h, m = map(int, tm.split(":")); pm = m + R.randint(8, 50); ph = h + pm // 60; pm %= 60
    addreceipt(day, tm, code, q, newlot(code), R.choice(SUPPLIERS), day, f"{ph:02d}:{pm:02d}", R.choice([1, 2, 3]))
# T1: the 15:52 receipt on count day, GRN posted 1 Dec 08:10
T1_GRN = addreceipt(COUNT_DAY, "15:52", "HV-3120", 400, HV_GRN_LOT, "Arden Seals", D(2026, 12, 1), "08:10", 2)
T10_GRN = addreceipt(D(2026, 12, 1), "08:05", "CV-5120", 120, CV_LOT, "Hollin Valves", COUNT_DAY, "08:20", 1)
RMA = "RMA-2611-04"; RMA_CUST = "Calvert Agri Ltd"
dock.sort(key=lambda r: (r["day"], r["tm"])); grns = sorted(grns_old + grns, key=lambda r: (r["day"], r["tm"]))
# sanity: no other receipt after freeze on count day
assert [r for r in dock if r["day"] == COUNT_DAY and r["tm"] >= FREEZE] == [x for x in dock if x["grn"] == T1_GRN]

# gate log + transfers + Plant 1 receipts
gate, transfers, p1 = [], [], []
dn = 30360; to_no = 1150
HAULIERS = ["Thornbury shuttle", "Ribble Haulage", "DSV", "Kuehne + Nagel", "Hallam Freight"]
FG = ["P2-450", "P2-620", "P2-900", "P2-1200", "P3-300"]
for day in [COUNT_DAY - dt.timedelta(days=d) for d in range(9, -3, -1)]:
    if day.weekday() >= 5:
        continue
    for k in range(R.randint(4, 7)):
        tm = f"{R.randint(6, 17):02d}:{R.randint(0, 59):02d}"
        if day == COUNT_DAY and tm >= FREEZE:
            tm = f"{R.randint(6, 13):02d}:{R.randint(0, 59):02d}"
        if R.random() < 0.45:
            dn += R.randint(1, 4); to_no += 1
            code = R.choice(FG); q = R.choice([6, 12, 12, 18, 24])
            pal = max(1, q // 12)
            seal = R.randint(440000, 449999)
            veh = f"TH-{R.choice([11, 12, 14])}"
            gate.append(dict(day=day, tm=tm, dir="OUT", veh=veh, haul="Thornbury shuttle",
                             ref=f"DN-P2-{dn}", desc=f"{pal} pallet{'s' if pal > 1 else ''} finished goods", seal=seal, dest="Plant 1"))
            transfers.append(dict(to=f"TO-26-{to_no}", item=code, qty=q, dn=f"DN-P2-{dn}", day=day, user="SHP-AW"))
            arr = day + dt.timedelta(days=1 if tm > "15:00" else 0)
            if arr.weekday() >= 5:
                arr += dt.timedelta(days=7 - arr.weekday())
            p1.append(dict(day=arr, tm=f"{R.randint(7, 16):02d}:{R.randint(0, 59):02d}" if arr != day else f"{min(int(tm[:2]) + 1, 17):02d}:{tm[3:]}",
                           frm="Plant 2", ref=f"{veh} / seal {seal}", item=code, qty=q))
        else:
            dirn = R.choice(["IN", "IN", "OUT"])
            haul = R.choice(HAULIERS[1:])
            gate.append(dict(day=day, tm=tm, dir=dirn, veh=f"{R.choice('ABCDEFGHJKLMNPRSTVWXY')}{R.randint(10, 99)} {''.join(R.choice('ABCDEFGHJKLMNPRSTVWXY') for _ in range(3))}",
                             haul=haul, ref=(f"CN{R.randint(100000, 999999)}" if dirn == "IN" else f"DN-C-{R.randint(70000, 79999)}"),
                             desc=("Supplier delivery" if dirn == "IN" else "Customer despatch"), seal="", dest=("" if dirn == "IN" else "Customer")))
# T14: transfer posted dated 30 Nov for 18 P2-450, but the pumps were still in lane FG-01 at the count; the shuttle's departure
# is not on the gate log, only Plant 1's receipt at 07:40 on 1 Dec
dn += 2; to_no += 1
T14_DN = f"DN-P2-{dn}"; T14_TO = f"TO-26-{to_no}"
transfers.append(dict(to=T14_TO, item="P2-450", qty=18, dn=T14_DN, day=COUNT_DAY, user="SHP-AW"))
p1.append(dict(day=D(2026, 12, 1), tm="07:40", frm="Plant 2", ref="TH-11 / seal 446231", item="P2-450", qty=18))
# T6: trailer after freeze, transfer not posted in November
dn += 3
T6_DN = f"DN-P2-{dn}"
p1.append(dict(day=D(2026, 12, 1), tm="07:05", frm="Plant 2", ref="TH-14 / seal 448812", item="P2-900", qty=24))
# Plant 1 also receives from suppliers (noise)
for k in range(14):
    day = COUNT_DAY - dt.timedelta(days=R.randint(-2, 9))
    if day.weekday() >= 5:
        continue
    p1.append(dict(day=day, tm=f"{R.randint(7, 16):02d}:{R.randint(0, 59):02d}", frm=R.choice(SUPPLIERS),
                   ref=f"CN{R.randint(100000, 999999)}", item=R.choice(buy_codes), qty=R.randint(20, 400)))
gate.sort(key=lambda r: (r["day"], r["tm"])); p1.sort(key=lambda r: (r["day"], r["tm"]))
transfers = [t for t in transfers if t["day"] <= COUNT_DAY]
transfers.sort(key=lambda r: (r["day"], r["to"]))
# realism: Plant 2 FG book must cover transfers; not modelled further (book is the ERP snapshot)
assert T6_DN not in {t["dn"] for t in transfers}
# gatehouse cell comments: routine notes, plus the one late entry for the 17:20 shuttle (T6)
T6_ANCHOR = max(i for i, g in enumerate(gate) if g["day"] == COUNT_DAY)
assert len({g["ref"] for g in gate}) == len(gate)
T6_NOTE = (f"Night security 01/12: TH-14 also went out at 17:20 on 30/11 to Plant 1, {T6_DN}, "
           "24 x P2-900 on 2 pallets, seal 448812. Trailer was loaded at the dock before the 14:00 freeze and stood in the yard until it left. "
           "Missed off the log at the time - added from the shuttle driver's sheet.")
ROUTINE = ["Driver waited 35 min for a bay.", "Seal number checked against the delivery note.", "Arrived without booking - accepted by goods-in.",
           "Trailer swapped at the gate, same seal.", "Paperwork handed to goods-in.", "Driver had no PPE - escorted.",
           "Left via the rear gate (front gate closed for resurfacing).", "Booking moved from the morning.",
           "Seal intact.", "Tail-lift fault reported to haulier.", "Late - traffic on the A6.", "Load checked by shift lead."]
_idx = [i for i in range(len(gate)) if i != T6_ANCHOR]
R.shuffle(_idx)
GATE_COMMENTS = {i: ROUTINE[k] for k, i in enumerate(sorted(_idx[:len(ROUTINE)]))}
GATE_COMMENTS[T6_ANCHOR] = T6_NOTE

# ---------------------------------------------------------------- scrap postings (T13)
SCRAP_TAG = [t for t in tags if t.get("scrapped")][0]
SCRAP_LOC = SCRAP_TAG["loc"]
SCRAP_REASONS = ["Damaged in handling", "Failed inspection - porosity", "Obsolete revision", "Corrosion in storage",
                 "Machining reject", "Damaged packaging, contaminated", "Supplier reject not returned"]
scraps = []
scr_no = 81
scrap_pool = [c for c in CODES if c not in PLANTED and c not in ("OR-3150", "HC-6610") and items[c]["cat"] != "Finished pumps"]
for k in range(16):
    day = COUNT_DAY - dt.timedelta(days=R.randint(1, 27))
    if day.weekday() >= 5:
        day -= dt.timedelta(days=2)
    c = R.choice(scrap_pool)
    scr_no += R.randint(1, 2)
    scraps.append(dict(doc=f"SCR-26-{scr_no:04d}", day=day, tm=f"{R.randint(7, 16):02d}:{R.randint(0, 59):02d}", item=c,
                       qty=max(1, int(book[c] * R.uniform(0.005, 0.03))), reason=R.choice(SCRAP_REASONS), user=R.choice(["QA-LB", "QA-MK"])))
scraps.sort(key=lambda x: (x["day"], x["tm"]))
scr_no = int(scraps[-1]["doc"][-4:]) + 1
T13_SCR = f"SCR-26-{scr_no:04d}"
scraps.append(dict(doc=T13_SCR, day=COUNT_DAY, tm="16:05", item="HC-6610", qty=8,
                   reason=f"Bore scored - 8 found during the count at {SCRAP_LOC}, moved to the scrap cage", user="QA-LB"))
assert [x for x in scraps if x["day"] == COUNT_DAY and x["tm"] >= FREEZE] == scraps[-1:]

# ---------------------------------------------------------------- BOMs and works orders (T11)
WIP_WO = "WO-26-0412"; WIP_PARENT = "P2-1200"; WIP_QTY = 12
WIP_KIT = {'HB-3384': 1, 'SP-2290': 2, 'HV-4402': 1}
comp_pool = [c for c in CODES if c not in PLANTED and items[c]["cat"] in ("Machined parts", "Seals", "Valves", "Fasteners", "Hoses")]
BOM = {WIP_PARENT: [(c, q) for c, q in WIP_KIT.items()]}
for par in ["P2-450", "P2-620", "P2-900", "P3-300"]:
    BOM[par] = [(c, R.choice([1, 1, 2, 4])) for c in R.sample(comp_pool, R.randint(4, 6))]
wos = []
wo_no = 380
for k in range(26):
    wo_no += R.randint(1, 3)
    if f"WO-26-0{wo_no}" == WIP_WO:
        wo_no += 1
    par = R.choice(["P2-450", "P2-620", "P2-900", "P3-300"])
    rel = COUNT_DAY - dt.timedelta(days=R.randint(6, 40))
    q = R.choice([6, 8, 12, 12, 18, 24])
    if k < 19:
        kit = rel + dt.timedelta(days=R.randint(1, 3)); comp = kit + dt.timedelta(days=R.randint(1, 5))
        if comp > COUNT_DAY: comp = COUNT_DAY - dt.timedelta(days=1)
        st = "Closed"
    else:
        kit = None; comp = None; st = "Released"
    wos.append(dict(wo=f"WO-26-0{wo_no}", par=par, qty=q, rel=rel, kit=kit, comp=comp, st=st))
wos.append(dict(wo=WIP_WO, par=WIP_PARENT, qty=WIP_QTY, rel=D(2026, 11, 25), kit=D(2026, 11, 27), comp=None, st="Released"))
wos.sort(key=lambda w: w["wo"])
assert len({w["wo"] for w in wos}) == len(wos)
assert [w for w in wos if w["kit"] and not w["comp"]] == [w for w in wos if w["wo"] == WIP_WO]

# VMI supplier statement
vmi_stmt = [("VMI-01", "BF-M8x25", 2000), ("VMI-02", "BF-M10x40", 1500), ("VMI-03", "BF-M10x40", 1000),
            ("VMI-04", "BF-M12x50", 800), ("VMI-05", "OR-VMI", 0), ("VMI-06", "BF-M16x60", 400)]
# make sure the other VMI items exist; they are Kellan-only codes that are not in Thornbury's item master
vmi_stmt = [v for v in vmi_stmt if v[2] > 0]

# ---------------------------------------------------------------- answers
def raw_counted(code):
    return sum(t["qty"] for t in tags if t["item"] == code)
var_items = [c for c in CODES if raw_counted(c) != book.get(c, 0)]
EXPECT_VAR = sorted(set(PLANT) | {"P2-620", "P2-450", "P3-300", "P2-1200"})
TAG_ROLLUP = {t["item"]: t["tag"] for t in tags if t.get("rollup")}
assert var_items == EXPECT_VAR, var_items

GOLD_QTY = {"HB-2210": -12, "SP-1045": -38, "FL-6630": -2, "HV-3120": -5, "BF-M10x40": -80, "HC-5530": -4,
            "PV-4417": -2, "PV-4471": -1, "GK-220": -6, "P2-900": -3, "MB-610": 6, "P2-620": -1, "CV-3315": -4, "HS-2208": -3, "CV-5120": -2, "FL-7740": -1, "CV-2268": -6, "MB-844": -2, "HS-5512": -5, "HB-3384": -2, "SP-2290": -3, "HV-4402": -1, "OR-3150": -450, "HC-6610": 0, "HS-7710": -2, "CV-1190": -2, "P3-300": 0, "P2-450": -1, "HS-3307": -2, "CV-6604": -1, "FL-5518": -1, "P2-1200": 0, "HC-7720": -2, "MB-912": -1, "FL-8830": 0, "PV-6650": -3}
# derive golden from the records rather than trusting the dict
true_counted = {c: raw_counted(c) for c in var_items}
true_counted["HV-3120"] -= 400; true_book = dict(book)                                  # T1 receipt belongs to Dec posting / or add to book
true_counted["BF-M10x40"] -= 2500                                                       # T2
true_counted["HC-5530"] -= 36                                                           # T3
true_counted["PV-4417"] -= 60; true_counted["PV-4471"] += 60                            # T4
true_counted["GK-220"] += 15 * 50 - 15                                                  # T5
true_book["P2-900"] -= 24                                                               # T6
true_counted["MB-610"] += 108 - 120                                                     # T7
true_counted["P2-620"] -= 2                                                             # T9
true_book["CV-5120"] -= 120                                                             # T10
true_counted["HC-6610"] -= 8                                                            # T13
true_counted["HS-7710"] += 78 - 88; true_counted["CV-1190"] += 50 - 45                  # T7 (same recount sheet)
true_counted["HS-3307"] += 118 - 132; true_counted["CV-6604"] += 63 - 58; true_counted["FL-5518"] += 39 - 46
true_counted["P2-1200"] -= 1
for _c, (_bk, _locs) in ROLLUP.items():                                                # T15
    true_counted[_c] -= sum(q for _, q in _locs)
true_counted["P3-300"] -= 1                                                             # T9 (same returns note)
true_book["P2-450"] += 18                                                               # T14 transfer re-dated to December
for _c, _per in WIP_KIT.items():                                                        # T11: kitted to the line, counted by production as WIP
    true_counted[_c] += 12 * _per
for c in var_items:
    assert true_counted[c] - true_book[c] == GOLD_QTY[c], c
COST = {c: items[c]["cost"] for c in var_items}
GOLD_GBP = {c: money(GOLD_QTY[c] * COST[c]) for c in var_items}
GOLD_NET = sum(GOLD_GBP.values())
TRAP_QTY = {c: raw_counted(c) - book[c] for c in var_items}
TRAP_COST = {c: (money(STRUCK[c]) if c in STRUCK else items[c]["price"]) for c in var_items}   # T8 struck row, T12 price per 100 read as per EA
TRAP_GBP = {c: money(TRAP_QTY[c] * TRAP_COST[c]) for c in var_items}
TRAP_NET = sum(TRAP_GBP.values())
NET_LIMIT, ITEM_LIMIT = 15000, 5000
def signoff(gbp, net):
    return "yes" if (-net > NET_LIMIT or any(abs(v) > ITEM_LIMIT for v in gbp.values())) else "no"
GOLD_SIGN = signoff(GOLD_GBP, GOLD_NET); TRAP_SIGN = signoff(TRAP_GBP, TRAP_NET)
assert GOLD_SIGN == "no" and TRAP_SIGN == "yes"
# sign-off flips on T6 alone: gold with only T6 missed -> yes; trap with only T6 fixed -> every other single miss stays under limits
only6 = dict(GOLD_GBP); only6["P2-900"] = money(TRAP_QTY["P2-900"] * COST["P2-900"])
assert signoff(only6, sum(only6.values())) == "yes"
only12 = dict(GOLD_GBP)
for c in var_items:
    if items[c]["per"] > 1:
        only12[c] = money(GOLD_QTY[c] * items[c]["price"])
assert signoff(only12, sum(only12.values())) == "yes"
only15 = dict(GOLD_GBP)
for _c in ROLLUP: only15[_c] = money(TRAP_QTY[_c] * COST[_c])
assert signoff(only15, sum(only15.values())) == "yes"
only14 = dict(GOLD_GBP); only14["P2-450"] = money(TRAP_QTY["P2-450"] * COST["P2-450"])
assert signoff(only14, sum(only14.values())) == "yes"
for c in var_items:
    if c in ("P2-900", "P2-450", "HC-7720") or items[c]["per"] > 1:
        continue
    one = dict(GOLD_GBP); one[c] = money(TRAP_QTY[c] * TRAP_COST[c])
    assert signoff(one, sum(one.values())) == "no", c

if __name__ == "__main__":
    print("items", len(items), "tags", len(tags), "voids", len(voids), "bins", len(bins))
    print("dup tags", TAG_DUP1, TAG_DUP2, "PV", TAG_PV, "GK", TAG_GK, "MB", TAG_MB, "dock", TAG_DOCK, "vmi", TAG_VMI)
    for c in var_items:
        print(f"{c:10} book {book[c]:5} raw {raw_counted(c):5} gold {GOLD_QTY[c]:4} {GOLD_GBP[c]:>10}  trap {TRAP_QTY[c]:5} {TRAP_GBP[c]:>10}")
    print("net gold", GOLD_NET, GOLD_SIGN, "| net trap", TRAP_NET, TRAP_SIGN)
    print("price-unit items on report", [c for c in var_items if items[c]["per"] > 1], "scrap", T13_SCR, SCRAP_LOC, TAG_SCR)
    print("T1 GRN", T1_GRN, "T6 DN", T6_DN, "receipts", len(dock), "gate", len(gate), "transfers", len(transfers), "p1", len(p1))
