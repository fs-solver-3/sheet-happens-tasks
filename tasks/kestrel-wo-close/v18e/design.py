"""Kestrel Fenestration Inc. — October 2026 works-order cost close (Manufacturing).

Single source of truth: generates every workbook record AND computes the golden + the naive (draft) answer.

The ask: actual material cost per good frame for the 8 works orders closed in October 2026, vs standard.
Actual cost of an order = issued material (lot-traced) at the lot's invoiced USD cost, plus material burden,
plus outside finishing (powder coat) charged to the order.  Divide by frames booked into finished goods.

SIX traps (each hits a different set of orders):
 T1 EUR-by-format   3 Rheintal Profiltechnik lots priced in EUR; the euro shows ONLY in the cell number
                    format, deep in a ~640-row GRN log.  Convert at the FX tab rate for the receipt month.
 T2 Surcharge image Ohio Valley Extrusions' scanned letter (an uncaptioned picture on the Supplier master
                    tab): 8% surcharge on all extruded-profile shipments DESPATCHED on/after 15 Sep 2026,
                    incl. orders placed earlier.  GRN carries the PO price.  Two near-miss lots despatched
                    12/13 Sep (received 16 Sep) are NOT surcharged.
 T3 Yield rule      cost per GOOD frame = total / frames booked into FG (FG receipts), not order qty.
                    Nothing names yield/scrap; the draft divides by order qty.
 T4 Withdrawn burden 'Profile - imported' 6.5% row has Valid to 31-Aug-2026; method note: where no class
                    rate applies, base burden 3.0%.  Draft VLOOKUP still reads 6.5%.
 T5 Transposed WO   120 m of profile (OVE lot, surcharged) issued 08-Oct to WO-26471, an order released
                    20-Oct; WO-26417's pick list holds the same lot/qty as 'Open - short'.  Belongs to 26417.
 T6 Re-posted total Buckeye Powder Coat invoice BPC-24117 itemised to WO-26423 and WO-26436, AND re-posted
                    as one total line on WO-26423.  Remittance shows one payment of the total.
"""
import random, math, datetime as dt
from collections import defaultdict, OrderedDict

R = random.Random(26417)
D = lambda m, d: dt.date(2026, m, d)

SURCHARGE = 0.08
SURCH_FROM = D(9, 15)
FX = OrderedDict([("2026-07", 1.1655), ("2026-08", 1.1690), ("2026-09", 1.1745), ("2026-10", 1.1612)])  # USD per EUR
BASE_BURDEN = 0.030
BURDEN = [  # class, rate, valid_from, valid_to
    ("Profile - domestic", 0.040, D(1, 1), None),
    ("Profile - imported", 0.065, D(1, 1), None),
    ("Thermal break & seals", 0.025, D(1, 1), None),
    ("Hardware", 0.050, D(1, 1), None),
]

# T17: the controller's revision of the domestic profile burden lives ONLY in a cell comment on 'Burden rates'!B5;
#   the table cell (and the Issues tab VLOOKUP) still shows 4.0%.
BURDEN_REV = ("Profile - domestic", 0.046, D(9, 1))
def burden_rate(cls, on, rev=True):
    if rev and cls == BURDEN_REV[0] and on >= BURDEN_REV[2]:
        return BURDEN_REV[1]
    for c, r, f, t in BURDEN:
        if c == cls and f <= on and (t is None or on <= t):
            return r
    return BASE_BURDEN

def draft_burden(cls):          # the draft's VLOOKUP ignores the validity dates
    for c, r, f, t in BURDEN:
        if c == cls: return r
    return BASE_BURDEN

# ---------------- suppliers & items ----------------
SUP = OrderedDict([
    ("OVE", dict(name="Ohio Valley Extrusions LLC", city="Zanesville, OH", country="USA", terms="Net 45", transit=(2, 4), lead=(18, 34))),
    ("LSA", dict(name="Lakeshore Aluminum Co.", city="Sandusky, OH", country="USA", terms="Net 30", transit=(1, 3), lead=(12, 25))),
    ("PDN", dict(name="Perfiles del Norte S.A. de C.V.", city="Monterrey, NL", country="Mexico", terms="Net 60", transit=(6, 9), lead=(30, 45))),
    ("RPT", dict(name="Rheintal Profiltechnik GmbH", city="Lahr", country="Germany", terms="Net 60", transit=(21, 26), lead=(45, 60))),
    ("PTC", dict(name="Polytherm Components Inc.", city="Erie, PA", country="USA", terms="Net 30", transit=(2, 4), lead=(10, 20))),
    ("MSG", dict(name="Midwest Seal & Gasket", city="Fort Wayne, IN", country="USA", terms="Net 30", transit=(1, 3), lead=(7, 15))),
    ("TCF", dict(name="Tri-County Fastener Supply", city="Dayton, OH", country="USA", terms="Net 30", transit=(1, 2), lead=(3, 10))),
    ("GPS", dict(name="Great Plains Packaging", city="Columbus, OH", country="USA", terms="Net 30", transit=(1, 3), lead=(5, 12))),
    ("MRO", dict(name="Miami Valley Industrial Supply", city="Dayton, OH", country="USA", terms="Net 30", transit=(1, 2), lead=(2, 8))),
])
SUP_CLASS = {"OVE": "Profile - domestic", "LSA": "Profile - domestic", "PDN": "Profile - imported",
             "RPT": "Profile - imported", "PTC": "Thermal break & seals", "MSG": "Thermal break & seals",
             "TCF": "Hardware", "GPS": "Packaging & consumables", "MRO": "Packaging & consumables"}

ITEMS = OrderedDict([
    ("P-3010", dict(desc="Frame outer profile 6063-T5, 6.5 m bar", uom="m", bar=6.5)),
    ("P-3020", dict(desc="Sash profile 6063-T5, 6.5 m bar", uom="m", bar=6.5)),
    ("P-3040", dict(desc="Mullion / interlock profile 6063-T5, 6.5 m bar", uom="m", bar=6.5)),
    ("P-3060", dict(desc="Glazing adaptor profile 6063-T5, 6.5 m bar", uom="m", bar=6.5)),
    ("TB-24", dict(desc="Polyamide thermal break strip 24 mm", uom="m", bar=None)),
    ("GB-12", dict(desc="Glazing bead PVC 12 mm", uom="m", bar=None)),
    ("GK-08", dict(desc="EPDM wedge gasket 8 mm", uom="m", bar=None)),
    ("FS-410", dict(desc="Corner cleat, die-cast", uom="ea", bar=None)),
    ("FS-220", dict(desc="Screw ST4.2x19 A2", uom="ea", bar=None)),
])
MISC = [("PK-100", "Frame carton 1200x900", "ea", "GPS", 1.84), ("PK-140", "Edge protector 50 mm", "ea", "GPS", 0.21),
        ("LB-01", "Thermal label roll 100x150", "roll", "GPS", 14.60), ("SB-450", "Saw blade 450 mm TCT", "ea", "MRO", 186.00),
        ("CL-20", "Cutting fluid 20 L", "pail", "MRO", 92.50), ("ST-12", "PET strapping 12 mm coil", "coil", "MRO", 41.80),
        ("GL-08", "Nitrile gloves box", "box", "MRO", 9.75)]
# base PO prices (USD unless RPT = EUR)
PRICE = {
    ("OVE", "P-3010"): 6.85, ("OVE", "P-3020"): 7.40, ("OVE", "P-3040"): 8.10, ("OVE", "P-3060"): 5.20,
    ("LSA", "P-3010"): 6.98, ("LSA", "P-3020"): 7.52, ("LSA", "P-3040"): 8.26, ("LSA", "P-3060"): 5.31,
    ("PDN", "P-3010"): 6.55, ("PDN", "P-3020"): 7.08, ("PDN", "P-3040"): 7.79, ("PDN", "P-3060"): 4.96,
    ("RPT", "P-3010"): 6.92, ("RPT", "P-3020"): 7.36, ("RPT", "P-3060"): 5.27,
    ("PTC", "TB-24"): 1.12, ("PTC", "GB-12"): 0.86, ("MSG", "GK-08"): 0.42,
    ("TCF", "FS-410"): 0.38, ("TCF", "FS-220"): 0.035,
}
# profile is bought and invoiced by weight: price per kg; kg per metre from the profile weight table
WEIGHT = {"P-3010": 1.412, "P-3020": 0.912, "P-3040": 1.538, "P-3060": 0.744}
LB_FT = 1.48816                       # 1 lb/ft = 1.48816 kg/m
WEIGHT_TABLE = dict(WEIGHT); WEIGHT_TABLE["P-3020"] = round(WEIGHT["P-3020"] / LB_FT, 3)   # entered in lb/ft, unlabelled
NONPROFILE_SUP = {"TB-24": "PTC", "GB-12": "PTC", "GK-08": "MSG", "FS-410": "TCF", "FS-220": "TCF"}

PRODUCTS = OrderedDict([
    ("KF-300", dict(desc="Casement 900x1200, thermally broken", std=129.60,
                    bom={"P-3010": 4.4, "P-3020": 4.1, "P-3060": 3.9, "TB-24": 16.8, "GB-12": 3.9, "GK-08": 8.2, "FS-410": 8, "FS-220": 32})),
    ("KF-450", dict(desc="Awning 1200x600, thermally broken", std=113.20,
                    bom={"P-3010": 3.8, "P-3020": 3.5, "P-3060": 3.3, "TB-24": 14.6, "GB-12": 3.3, "GK-08": 7.0, "FS-410": 8, "FS-220": 28})),
    ("KF-600", dict(desc="Slider 1800x1200, thermally broken", std=203.90,
                    bom={"P-3010": 6.4, "P-3020": 6.2, "P-3040": 1.3, "P-3060": 5.6, "TB-24": 27.0, "GB-12": 5.6, "GK-08": 12.4, "FS-410": 12, "FS-220": 48})),
    ("KF-720", dict(desc="Fixed light 1500x1500, thermally broken", std=112.40,
                    bom={"P-3010": 6.2, "P-3060": 5.9, "TB-24": 12.4, "GB-12": 5.9, "GK-08": 6.4, "FS-410": 4, "FS-220": 16})),
])

# ---------------- works orders ----------------
# (wo, product, order_qty, released, completed/closed or None, status, good, profile plan)
# profile plan: list of supplier codes in preference order for profile items; special forced lots handled below
CLOSED = ["WO-26402", "WO-26408", "WO-26411", "WO-26417", "WO-26423", "WO-26429", "WO-26436", "WO-26444"]
WOS = []
def wo(n, prod, qty, rel, close, status, good, plan):
    WOS.append(dict(wo=n, prod=prod, qty=qty, rel=rel, close=close, status=status, good=good, plan=plan))

# September-closed and earlier (decoys, out of scope)
wo("WO-26381", "KF-300", 220, D(8, 17), D(9, 4), "Closed", 211, ["OVE", "LSA"])
wo("WO-26385", "KF-450", 260, D(8, 20), D(9, 9), "Closed", 251, ["OVE"])
wo("WO-26388", "KF-720", 140, D(8, 24), D(9, 11), "Closed", 136, ["LSA", "OVE"])
wo("WO-26391", "KF-600", 120, D(8, 27), D(9, 18), "Closed", 113, ["OVE", "PDN"])
wo("WO-26394", "KF-300", 300, D(9, 1), D(9, 22), "Closed", 287, ["OVE"])
wo("WO-26397", "KF-450", 180, D(9, 3), D(9, 25), "Closed", 174, ["PDN", "OVE"])
wo("WO-26399", "KF-720", 160, D(9, 8), D(9, 29), "Closed", 153, ["OVE", "LSA"])
# October-closed (in scope)
wo("WO-26402", "KF-300", 240, D(9, 14), D(10, 6), "Closed", 231, ["NEARMISS", "LSA"])
wo("WO-26408", "KF-450", 320, D(9, 21), D(10, 9), "Closed", 305, ["OVE"])
wo("WO-26411", "KF-600", 150, D(9, 28), D(10, 20), "Closed", 141, ["OVE"])
wo("WO-26417", "KF-300", 280, D(9, 30), D(10, 16), "Closed", 268, ["OVE"])
wo("WO-26423", "KF-720", 180, D(10, 1), D(10, 21), "Closed", 173, ["PDN", "OVE"])
wo("WO-26429", "KF-600", 160, D(10, 7), D(10, 28), "Closed", 152, ["OVE"])
wo("WO-26436", "KF-450", 300, D(10, 9), D(10, 29), "Closed", 288, ["OVE", "PDN"])
wo("WO-26444", "KF-720", 200, D(10, 12), D(10, 30), "Closed", 189, ["LSA"])
# completed on the floor but not closed / still running / released (decoys)
wo("WO-26405", "KF-720", 120, D(9, 18), None, "In progress", None, ["OVE"])
wo("WO-26414", "KF-450", 260, D(9, 29), None, "Completed - not closed", None, ["OVE", "LSA"])
wo("WO-26420", "KF-600", 90, D(10, 2), None, "In progress", None, ["PDN", "OVE"])
wo("WO-26426", "KF-300", 200, D(10, 5), None, "In progress", None, ["OVE"])
wo("WO-26432", "KF-720", 150, D(10, 8), None, "In progress", None, ["LSA", "OVE"])
wo("WO-26439", "KF-300", 260, D(10, 13), None, "In progress", None, ["OVE"])
wo("WO-26441", "KF-600", 110, D(10, 14), None, "In progress", None, ["OVE", "PDN"])
wo("WO-26447", "KF-450", 240, D(10, 15), None, "In progress", None, ["OVE"])
wo("WO-26450", "KF-720", 130, D(10, 16), None, "In progress", None, ["PDN", "LSA"])
wo("WO-26453", "KF-300", 220, D(10, 19), None, "In progress", None, ["OVE", "LSA"])
wo("WO-26456", "KF-600", 100, D(10, 19), None, "In progress", None, ["OVE"])
wo("WO-26459", "KF-450", 280, D(10, 20), None, "In progress", None, ["LSA", "OVE"])
wo("WO-26462", "KF-720", 170, D(10, 21), None, "In progress", None, ["OVE"])
wo("WO-26465", "KF-300", 240, D(10, 22), None, "In progress", None, ["OVE", "PDN"])
wo("WO-26468", "KF-600", 120, D(10, 22), None, "Released", None, ["OVE"])
wo("WO-26471", "KF-450", 260, D(10, 5), None, "Released", None, ["OVE"])
wo("WO-26474", "KF-720", 150, D(10, 26), None, "Released", None, ["LSA"])
wo("WO-26477", "KF-300", 200, D(10, 27), None, "Released", None, ["OVE"])
wo("WO-26480", "KF-450", 220, D(10, 28), None, "Released", None, ["OVE", "PDN"])
WO = {w["wo"]: w for w in WOS}

# ---------------- lots (GRN) ----------------
LOTS = []   # dict(sup,item,qty,price,recv,desp,podate,forced,bal,id)
def new_lot(sup, item, qty, recv, desp=None, podate=None, price=None, forced=None):
    s = SUP[sup]
    if desp is None: desp = recv - dt.timedelta(days=R.randint(*s["transit"]))
    if podate is None: podate = desp - dt.timedelta(days=R.randint(*s["lead"]))
    if price is None:
        price = PRICE[(sup, item)]
        if item in WEIGHT: price = round(price / WEIGHT[item], 2)   # $/kg (EUR/kg for RPT)
    L = dict(sup=sup, item=item, qty=qty, price=price, recv=recv, desp=desp, podate=podate, forced=forced, bal=qty)
    LOTS.append(L); return L

def bars(q, bar):
    return round(math.ceil(q / bar) * bar, 1) if bar else q

# ---- the planted lots ----
NM1 = new_lot("OVE", "P-3010", 1300.0, D(9, 16), desp=D(9, 12), podate=D(8, 19), forced="NEARMISS")
NM2 = new_lot("OVE", "P-3020", 1196.0, D(9, 16), desp=D(9, 13), podate=D(8, 19), forced="NEARMISS")
NM3 = new_lot("OVE", "P-3060", 1105.0, D(9, 16), desp=D(9, 13), podate=D(8, 19), forced="NEARMISS")
EU1 = new_lot("RPT", "P-3010", 1040.0, D(9, 24), desp=D(8, 31), podate=D(7, 14), forced="EUR")
EU2 = new_lot("RPT", "P-3020", 2015.0, D(10, 6), desp=D(9, 11), podate=D(7, 28), forced="EUR")
EU3 = new_lot("RPT", "P-3060", 1001.0, D(10, 13), desp=D(9, 18), podate=D(8, 4), forced="EUR")
TX = new_lot("OVE", "P-3010", 1404.0, D(10, 2), desp=D(9, 29), podate=D(8, 27), forced="TX")   # 26417's lot

# ---------------- issues ----------------
ISSUES = []   # dict(date, wo, item, lot, qty)
def take(lot, wo_id, date, q):
    q = round(q, 1)
    lot["bal"] = round(lot["bal"] - q, 1)
    assert lot["bal"] >= -0.01, (lot, q)
    ISSUES.append(dict(date=date, wo=wo_id, item=lot["item"], lot=lot, qty=q))

def alloc(wo_id, item, q, date, sups, forced=None):
    """issue q of item from FIFO lots of the given suppliers received before date; create lots as needed."""
    rem = round(q, 1)
    pool = [L for L in LOTS if L["item"] == item and L["recv"] < date and L["bal"] > 0.05 and
            ((forced and L["forced"] == forced) or (not forced and L["forced"] is None and L["sup"] in sups))]
    pool.sort(key=lambda L: L["recv"])
    for L in pool:
        if rem <= 0.05: break
        t = min(rem, L["bal"]); take(L, wo_id, date, t); rem = round(rem - t, 1)
    if rem > 0.05:
        assert not forced, (wo_id, item, forced, rem)
        sup = sups[0]
        bar = ITEMS[item]["bar"]
        if bar: lq = bars(max(rem * R.uniform(1.6, 3.2), 650), bar)
        elif item in ("FS-410",): lq = int(math.ceil(rem * R.uniform(1.5, 3) / 500) * 500)
        elif item in ("FS-220",): lq = int(math.ceil(rem * R.uniform(1.5, 3) / 2000) * 2000)
        else: lq = round(math.ceil(rem * R.uniform(1.5, 3) / 50) * 50, 1)
        recv = date - dt.timedelta(days=R.randint(2, 8))
        L = new_lot(sup, item, float(lq) if bar or item not in ("FS-410", "FS-220") else lq, recv)
        take(L, wo_id, date, rem)

def wo_days(w):
    end = w["close"] - dt.timedelta(days=4) if w["close"] else min(w["rel"] + dt.timedelta(days=18), D(10, 30))
    start = w["rel"] + dt.timedelta(days=1)
    if end <= start: end = start + dt.timedelta(days=2)
    return start, end

def rand_day(a, b):
    return a + dt.timedelta(days=R.randint(0, (b - a).days))

for w in sorted(WOS, key=lambda w: w["rel"]):
    p = PRODUCTS[w["prod"]]
    a, b = wo_days(w)
    frac = 1.0
    if w["status"] == "Released": frac = R.uniform(0.25, 0.45)
    elif w["status"] == "In progress": frac = R.uniform(0.6, 0.9)
    for item, per in p["bom"].items():
        allow = 1.0 + (R.uniform(0.015, 0.03) if ITEMS[item]["uom"] == "m" else R.uniform(0.0, 0.01))
        need = w["qty"] * per * allow * frac
        if ITEMS[item]["uom"] == "ea": need = math.ceil(need)
        nlines = R.choice([1, 2, 2, 3, 3, 4]) if need > 200 else 1
        parts = [need / nlines] * nlines
        days = sorted(rand_day(a, b) for _ in range(nlines))
        for part, day in zip(parts, days):
            q = round(part, 1) if ITEMS[item]["uom"] == "m" else int(math.ceil(part))
            if item.startswith("P-"):
                plan = w["plan"]
                if plan[0] == "NEARMISS":
                    lot = {"P-3010": NM1, "P-3020": NM2, "P-3060": NM3}[item]
                    if day <= lot["recv"]: day = lot["recv"] + dt.timedelta(days=1)
                    take(lot, w["wo"], day, q); continue
                if w["wo"] == "WO-26411" and item in ("P-3010", "P-3020"):
                    lot = EU1 if item == "P-3010" else EU2
                    if day <= lot["recv"]: day = lot["recv"] + dt.timedelta(days=R.randint(1, 3))
                    take(lot, w["wo"], day, q); continue
                if w["wo"] == "WO-26429" and item in ("P-3020", "P-3060"):
                    lot = EU2 if item == "P-3020" else EU3
                    if day <= lot["recv"]: day = lot["recv"] + dt.timedelta(days=R.randint(1, 3))
                    take(lot, w["wo"], day, q); continue
                if w["wo"] == "WO-26417" and item == "P-3010":
                    if day <= TX["recv"]: day = TX["recv"] + dt.timedelta(days=R.randint(1, 4))
                    take(TX, w["wo"], day, q); continue
                sups = plan[:]
                if len(plan) > 1 and R.random() < 0.5: sups = [plan[1], plan[0]]
                if item == "P-3040" and "RPT" in sups: sups = [s for s in sups if s != "RPT"]
                alloc(w["wo"], item, q, day, sups)
            else:
                alloc(w["wo"], item, q, day, [NONPROFILE_SUP[item]])

# --- T5: the transposed issue: 120 m from TX booked to WO-26471 on 08-Oct (WO-26471 released 05-Oct) ---
TX_QTY = 120.0
# carved out of WO-26417's own requirement (so WO-26417's usage per frame is normal only once the issue is moved back)
_own = [x for x in ISSUES if x["lot"] is TX and x["wo"] == "WO-26417"][-1]
_own["qty"] = round(_own["qty"] - TX_QTY, 1); TX["bal"] = round(TX["bal"] + TX_QTY, 1)
take(TX, "WO-26471", D(10, 8), TX_QTY)
TX_ISSUE = ISSUES[-1]

# ---------------- extra GRN volume: stock lots not yet issued + consumables ----------------
d = D(8, 3)
while d <= D(10, 30):
    if d.weekday() < 5:
        for _ in range(R.choice([3, 3, 4, 4, 5])):
            code, desc, uom, sup, pr = R.choice(MISC)
            q = {"ea": R.choice([200, 400, 500, 800, 1000]), "roll": R.choice([12, 24]), "pail": R.choice([2, 4]),
                 "coil": R.choice([4, 6, 8]), "box": R.choice([10, 20])}[uom]
            if code == "SB-450": q = R.choice([2, 3, 4])
            if code == "PK-140": q = R.choice([1000, 2000])
            L = new_lot(sup, code, q, d, price=pr); L["misc"] = (desc, uom)
        if R.random() < 0.6:   # profile / seals stock receipts that sit in stores
            sup = R.choice(["OVE", "OVE", "LSA", "PDN", "PTC", "MSG", "TCF"])
            items = [i for (s, i) in PRICE if s == sup]
            it = R.choice(items)
            bar = ITEMS[it]["bar"]
            q = bars(R.uniform(650, 1800), bar) if bar else (R.choice([1000, 2000, 3000]) if ITEMS[it]["uom"] == "m" else R.choice([2000, 5000, 10000]))
            new_lot(sup, it, float(q) if ITEMS[it]["uom"] == "m" else q, d)
    d += dt.timedelta(days=1)

# --- T10: one-off extrusion die charge received as a GRN line and issued to the first KF-600 order ---
DIE = new_lot("OVE", "TL-4490", 1, D(10, 1), desp=D(9, 29), podate=D(8, 20), price=2400.00, forced="DIE")
DIE["misc"] = ("Extrusion die OV-4490 (P-3040 mullion), new die - one-off charge", "ea")
take(DIE, "WO-26411", D(10, 2), 1)
DIE_ISSUE = ISSUES[-1]

# --- T12 (silent): one WO-26444 profile issue posted with tens/units transposed; pick list keeps the true qty,
#     and the lot is fully consumed, so the posted qty overdraws it ---
def _lot_total(L): return round(sum(x.get("true_qty", x["qty"]) for x in ISSUES if x["lot"] is L and not x.get("dup")), 1)
T12_ISSUE = None
for x in sorted([x for x in ISSUES if x["wo"] == "WO-26444" and x["item"] in ("P-3010", "P-3060")], key=lambda x: -x["qty"]):
    s_ = str(int(x["qty"]))
    if len(s_) < 2 or not s_[-2] < s_[-1] or int(s_[-1]) - int(s_[-2]) < 2: continue
    posted = round(int(s_[:-2] + s_[-1] + s_[-2]) + (x["qty"] - int(x["qty"])), 1)
    L = x["lot"]
    if L["forced"] or L["sup"] != "LSA": continue
    tot = _lot_total(L); newq = bars(tot, ITEMS[x["item"]]["bar"])
    if posted - x["qty"] <= newq - tot + 0.05: continue
    L["qty"] = newq; x["true_qty"] = x["qty"]; x["qty"] = posted; T12_ISSUE = x; break
assert T12_ISSUE, "no T12 candidate"
# --- T13 (silent): one WO-26402 thermal-break/seal issue keyed twice (re-keyed next day); one pick line only,
#     lot fully consumed so the second posting overdraws it ---
T13_ISSUE = None
for x in sorted([x for x in ISSUES if x["wo"] == "WO-26402" and x["item"] in ("TB-24", "GK-08", "GB-12")], key=lambda x: x["qty"]):
    L = x["lot"]
    if L["forced"] or x["qty"] * L["price"] < 90: continue
    tot = _lot_total(L); newq = float(math.ceil(tot / 50) * 50)
    if x["qty"] <= newq - tot + 0.05: continue
    L["qty"] = newq
    T13_ISSUE = dict(x, date=x["date"] + dt.timedelta(days=1), dup=True); ISSUES.append(T13_ISSUE); break
assert T13_ISSUE, "no T13 candidate"

# --- T14 (silent): a WO-26423 seal/bead issue keyed to WO-26432 (digits transposed, both KF-720 orders); pick line keeps WO-26423 ---
T14_ISSUE = min((x for x in ISSUES if x["wo"] == "WO-26423" and x["item"] in ("GK-08", "GB-12", "TB-24") and x["date"] > WO["WO-26432"]["rel"]
                  and not x["lot"]["forced"] and x["qty"] * x["lot"]["price"] >= 150), key=lambda x: x["qty"] * x["lot"]["price"])
T14_ISSUE["owner"] = "WO-26423"; T14_ISSUE["wo"] = "WO-26432"; T14_ISSUE["otrap"] = "T14"
# --- T15 (silent): a WO-26408 profile issue posted against another lot of the same item sitting in stores at a different
#     price; the pick line shows the lot actually picked. Neither lot is overdrawn. ---
T15_ISSUE = None
for x in sorted([x for x in ISSUES if x["wo"] == "WO-26408" and x["item"] in ("P-3010", "P-3060") and not x["lot"]["forced"]], key=lambda x: -x["qty"]):
    A = x["lot"]
    _u = lambda L: L["price"] * WEIGHT[x["item"]] * (1 + SURCHARGE if (L["sup"] == "OVE" and L["desp"] >= SURCH_FROM) else 1)
    cands = [L for L in LOTS if L is not A and L["item"] == x["item"] and not L["forced"] and L["recv"] < x["date"] and L["sup"] != "RPT"
             and L["qty"] - sum(y["qty"] for y in ISSUES if y["lot"] is L) >= x["qty"] + 50 and abs(_u(L) - _u(A)) * x["qty"] >= 150]
    if cands:
        B = max(cands, key=lambda L: L["recv"]); x["true_lot"] = A; x["lot"] = B; T15_ISSUE = x; break
assert T15_ISSUE, "no T15 candidate"

# --- T16 (silent): 60 m split off a WO-26411 P-3010 issue and keyed to WO-26441 (1 mis-keyed as 4; both KF-600 orders);
#     carved from WO-26411's own requirement, pick line keeps WO-26411 ---
T16_QTY = 60.0
_src = next(x for x in ISSUES if x["wo"] == "WO-26411" and x["item"] == "P-3010" and x["date"] > WO["WO-26441"]["rel"] and x["qty"] > 150)
_src["qty"] = round(_src["qty"] - T16_QTY, 1)
T16_ISSUE = dict(_src, qty=T16_QTY, wo="WO-26441", owner="WO-26411", otrap="T16")
ISSUES.append(T16_ISSUE)

# T20: two Ohio Valley lots despatched 09-Oct-26; their despatch dates came in day-first from the supplier's shipping
#   notices and were read month-first, so the GRN log shows 10-Sep-26 (before the surcharge date). PO dates after the
#   shown despatch and ~30 day transits (OVE ships in 2-4 days) prove it. The two lots feed five closed orders.
#   (item, original recv) -> (new recv, true despatch, PO date or None to keep)
SWAP_PLAN = {("P-3010", D(10, 7)):  (D(10, 11), D(10, 9), None),
             ("P-3060", D(10, 10)): (D(10, 10), D(10, 9), None)}
SWAP = []
for key, (rc, dp, po) in SWAP_PLAN.items():
    hit = [L for L in LOTS if L["sup"] == "OVE" and not L["forced"] and (L["item"], L["recv"]) == key]
    assert len(hit) == 1, (key, hit)
    L_ = hit[0]
    assert all(x["date"] > rc for x in ISSUES if x["lot"] is L_ or x.get("true_lot") is L_), key
    L_["recv"] = rc; L_["desp"] = dp; L_["swap"] = True
    if po: L_["podate"] = po
    SWAP.append(L_)
_s60 = next(L for L in SWAP if L["item"] == "P-3060")
_x36 = [x for x in ISSUES if x["wo"] == "WO-26436" and x["item"] == "P-3060" and x["lot"]["sup"] == "OVE" and x["lot"] is not _s60
        and x["lot"]["recv"] > _s60["recv"] and not x.get("true_lot") and x["date"] > _s60["recv"]]
_x36 = min(_x36, key=lambda x: x["qty"]); _other = _x36["lot"]
_x14 = next(x for x in ISSUES if x["wo"] == "WO-26414" and x["lot"] is _s60 and x["qty"] > _x36["qty"] and x["date"] > _other["recv"])
_x14["qty"] = round(_x14["qty"] - _x36["qty"], 1)
ISSUES.append(dict(_x14, qty=_x36["qty"], lot=_other))
_x36["lot"] = _s60
# T20 hardening (v18e): some deliveries go to the Miamisburg overflow warehouse and are booked into the GRN log only when
#   called off to the plant, 2-5 weeks after despatch. That makes a ~30 day despatch-to-receipt gap normal, so the two
#   swapped lots (also overflow) no longer stand out by transit; the PO dates and the ASN order still prove the swap.
#   Despatch dates of real overflow lots move earlier but never across the 15-Sep surcharge date (golden unchanged).
import random as _random
_OR = _random.Random(5150)
for L_ in LOTS: L_["shipto"] = "plant"
for L_ in SWAP: L_["shipto"] = "overflow"
_ocand = [L_ for L_ in LOTS if not L_["forced"] and not L_.get("swap") and L_["sup"] in ("OVE", "LSA", "PTC", "MSG", "GPS")
          and L_["item"] != "TL-4490" and (L_["recv"] >= D(10, 19) if L_["sup"] == "OVE" else L_["recv"] >= D(9, 22))]
_ocand.sort(key=lambda L_: (L_["recv"], L_["sup"], L_["item"], L_["qty"]))
_pick = [L_ for L_ in _ocand if L_["sup"] == "OVE"]
_pick = _OR.sample(_pick, min(7, len(_pick))) + _OR.sample([L_ for L_ in _ocand if L_["sup"] != "OVE"], 12)
for L_ in _pick:
    _before = L_["desp"] >= SURCH_FROM
    _new = L_["recv"] - dt.timedelta(days=_OR.randint(17, 34))
    if L_["sup"] == "OVE": _new = max(_new, SURCH_FROM) if _before else _new
    assert (_new >= SURCH_FROM) == _before or L_["sup"] != "OVE", L_
    L_["desp"] = _new; L_["shipto"] = "overflow"
    if L_["podate"] > _new - dt.timedelta(days=3): L_["podate"] = _new - dt.timedelta(days=_OR.randint(*SUP[L_["sup"]]["lead"]))
OVERFLOW = _pick
for L_ in LOTS:
    L_["desp_log"] = dt.date(2026, L_["desp"].day, L_["desp"].month) if L_.get("swap") else L_["desp"]
    if L_.get("swap"): assert L_["podate"] > L_["desp_log"], L_
PICK_CUT = D(10, 22)   # pick lists come from the warehouse system as at 22-Oct-26

# ---------------- number lots / GRNs in receipt order ----------------
LOTS.sort(key=lambda L: (L["recv"], L["sup"], L["item"]))
for i, L in enumerate(LOTS):
    L["id"] = f"L-{5100 + i}"
    L["grn"] = f"GRN-{40210 + i}"
POS = {}
pn = 71800
for L in sorted(LOTS, key=lambda L: L["podate"]):
    key = (L["sup"], L["podate"])
    if key not in POS: POS[key] = f"PO-{pn}"; pn += 1
    L["po"] = POS[key]
for L in LOTS:
    L["eur"] = L["sup"] == "RPT"
    L["surch"] = L["sup"] == "OVE" and L["desp"] >= SURCH_FROM and L["item"] in WEIGHT
    L["cls"] = SUP_CLASS[L["sup"]]
    L["fx"] = FX[L["recv"].strftime("%Y-%m")] if L["eur"] else 1.0
    L["w"] = WEIGHT.get(L["item"], 1.0)             # true kg per issued metre (1 for non-profile)
    L["w_tab"] = WEIGHT_TABLE.get(L["item"], 1.0)   # what the workbook's lookup returns
    L["kg"] = round(L["qty"] * L["w"] * R.uniform(0.987, 1.013), 1) if L["item"] in WEIGHT else None
    if L is T12_ISSUE["lot"]: L["kg"] = round(L["qty"] * L["w"] * 0.999, 1)   # weighed close to nominal
    L["usd_unit"] = L["price"] * L["w"] * L["fx"] * (1 + SURCHARGE if L["surch"] else 1.0)   # per issued unit

# T21: Polytherm invoiced three TB-24 receipts at its contract price ($1.04/m); the POs (and so the GRN log) carry the
#   $1.12 list price. Only the AP remittance line for that invoice says so. One lot each feeds WO-26402, WO-26408, WO-26444.
IPV_PRICE = 1.04
_tgt = {"WO-26402", "WO-26408", "WO-26444"}
IPV = []
for L in LOTS:
    if L["sup"] != "PTC" or L["item"] != "TB-24" or L["forced"]: continue
    own = {x.get("owner", x["wo"]) for x in ISSUES if x.get("true_lot", x["lot"]) is L}
    if own & set(CLOSED) and (own & set(CLOSED)) <= _tgt: IPV.append(L)
assert sorted(w for L in IPV for w in {x.get("owner", x["wo"]) for x in ISSUES if x["lot"] is L} if w in CLOSED) == sorted(_tgt), IPV
for L in IPV:
    L["ipv"] = IPV_PRICE; L["usd_unit"] = L["usd_unit"] * IPV_PRICE / L["price"]
IPV_INV = "POL-61207"
IPV_AMT = round(sum(L["qty"] * IPV_PRICE for L in IPV), 2)

ISSUES.sort(key=lambda x: (x["date"], x["wo"], x["item"]))
for i, x in enumerate(ISSUES):
    x["no"] = f"MI-{88100 + i}"

# ---------------- FG receipts ----------------
FG = []
for w in WOS:
    a, b = wo_days(w)
    if w["status"] == "Closed": total = w["good"]
    elif w["status"] == "Completed - not closed": total = w["qty"] - R.randint(6, 14)
    elif w["status"] == "In progress": total = int(w["qty"] * R.uniform(0.2, 0.6))
    else: total = 0
    if total <= 0: continue
    n = R.choice([3, 4, 4, 5, 6])
    cuts = sorted(R.sample(range(1, total), n - 1))
    parts = [y - x for x, y in zip([0] + cuts, cuts + [total])]
    fa = a + dt.timedelta(days=3)
    fb = (w["close"] - dt.timedelta(days=1)) if w["close"] else D(10, 30)
    if fb < fa: fb = fa
    days = sorted(rand_day(fa, fb) for _ in parts)
    for q, dd in zip(parts, days):
        FG.append(dict(date=dd, wo=w["wo"], prod=w["prod"], qty=q))
# T9: a KF-300 receipt (belongs to WO-26426) keyed under WO-26408 (KF-450)
FG.append(dict(date=D(10, 5), wo="WO-26408", prod="KF-300", qty=24, misfiled=True))
# T11: 6 WO-26429 frames pulled back from FG for rework, then re-booked with no reversal
FG.append(dict(date=D(10, 23), wo="WO-26429", prod="KF-600", qty=6, rerec=True))
FG.sort(key=lambda f: (f["date"], f["wo"]))
for i, f in enumerate(FG):
    f["no"] = f"FGR-{31400 + i}"
    f["loc"] = R.choice(["FG-A1", "FG-A2", "FG-B1", "FG-B3", "FG-C2"])

# ---------------- outside finishing (Buckeye Powder Coat) ----------------
FIN = []   # dict(inv, date, wo, desc, amount, total_line)
inv_no = 24106
active = [w for w in WOS if w["status"] != "Released" or w["wo"] in ("WO-26468",)]
pending = sorted(active, key=lambda w: w["rel"])
coat_rate = {"KF-300": 5.40, "KF-450": 4.85, "KF-600": 7.90, "KF-720": 6.10}
ral = ["RAL 9016 white", "RAL 7016 anthracite", "RAL 9005 black", "RAL 9006 silver"]
DUP_INV = "BPC-24117"
def add_invoice(inv, group, dup=False):
    idate = max(g["rel"] for g in group) + dt.timedelta(days=R.randint(6, 12))
    if idate > D(10, 30): idate = D(10, 30)
    colour = R.choice(ral)
    for g in group:
        frames = g["qty"] if g["status"] != "In progress" else int(g["qty"] * R.uniform(0.5, 0.8))
        amt = round(frames * coat_rate[g["prod"]], 2)
        FIN.append(dict(inv=inv, date=idate, wo=g["wo"], desc=f"Powder coat {colour} - {g['prod']} x {frames} frames", amount=amt, total_line=False))
    if not dup and R.random() < 0.3:
        FIN.append(dict(inv=inv, date=idate, wo=group[0]["wo"], desc="Delivery / collection", amount=85.00, total_line=False))
    if dup:
        tot = round(sum(f["amount"] for f in FIN if f["inv"] == inv), 2)
        nfr = sum(g["qty"] for g in group)
        FIN.append(dict(inv=inv, date=idate + dt.timedelta(days=2), wo="WO-26423", desc=f"Powder coat {colour} - KF-720 x {nfr} frames", amount=tot, total_line=True))
rest = [w for w in pending if w["wo"] not in ("WO-26423", "WO-26436")]
i = 0
while i < len(rest):
    inv = f"BPC-{inv_no}"; inv_no += 1
    if inv == DUP_INV:
        add_invoice(inv, [WO["WO-26423"], WO["WO-26436"]], dup=True); continue
    group = rest[i:i + R.choice([1, 2, 2, 3])]; i += len(group)
    add_invoice(inv, group)
assert any(f["inv"] == DUP_INV for f in FIN), "dup invoice not generated"
FIN.sort(key=lambda f: (f["date"], f["inv"]))
# T8: AP coded WO-26432's coating line (KF-720) to WO-26411 (KF-600)
_mis = [f for f in FIN if f["wo"] == "WO-26432" and not f["total_line"] and f["desc"].startswith("Powder")]
assert len(_mis) == 1, _mis
_mis[0]["wo"] = "WO-26411"; _mis[0]["misposted"] = True
INV_TOTAL = OrderedDict()
for f in FIN:
    if not f["total_line"]:
        INV_TOTAL[f["inv"]] = round(INV_TOTAL.get(f["inv"], 0) + f["amount"], 2)
DUP_TOTAL = INV_TOTAL[DUP_INV]
FIN.sort(key=lambda f: (f["date"], f["inv"]))

# ---------------- pick lists (one line per issue + the open short line for WO-26417) ----------------
PICKS = []
for x in ISSUES:
    if x is TX_ISSUE or x.get("dup") or x["date"] > PICK_CUT: continue   # 26471 never had this lot on its pick list; the re-keyed issue was never picked
    q = x.get("true_qty", x["qty"])
    PICKS.append(dict(wo=x.get("owner", x["wo"]), item=x["item"], lot=x.get("true_lot", x["lot"])["id"], req=q, iss=q, ref=x["no"], status="Complete"))
PICKS.append(dict(wo="WO-26417", item="P-3010", lot=TX["id"], req=TX_QTY, iss=TX_QTY, ref=TX_ISSUE["no"], status="Complete"))
PICKS.sort(key=lambda p: (p["wo"], p["item"], p["lot"]))

# ---------------- quality log (shop-floor sheet kept by QA, not in the ERP) ----------------
QA = []
QA_SCRAP = {"WO-26436": 12}
checks = [("Corner joint check", "Pass", None, "Crimp depth in tolerance"), ("Coating thickness", "Pass", None, "62-78 micron"),
          ("Final audit", "Pass", None, "Sample of 8 frames"), ("Thermal break shear test", "Pass", None, "Batch sample"),
          ("Corner joint check", "Rework", 2, "Re-crimped on line, passed re-check"), ("Glazing bead fit", "Rework", 3, "Beads re-cut, passed"),
          ("Final audit", "Pass", None, "Labels and cartons checked"), ("Gasket insertion", "Pass", None, "")]
inspectors = ["R. Patel", "D. Moore", "S. Kim"]
for w in WOS:
    if w["status"] == "Released": continue
    a, b = wo_days(w)
    for _ in range(R.randint(2, 4)):
        c = R.choice(checks)
        QA.append(dict(date=rand_day(a, b), wo=w["wo"], check=c[0], result=c[1], qty=c[2], by=R.choice(inspectors), note=c[3]))
QA.append(dict(date=D(10, 22), wo="WO-26429", check="Final audit", result="Rework", qty=6, by="D. Moore",
               note="6 frames pulled back from FG store - bead gap on sash. Re-beaded and re-booked, passed."))
QA.append(dict(date=D(10, 27), wo="WO-26436", check="Final audit", result="Reject", qty=12, by="S. Kim",
               note="Sash face scratched in packing, not repairable - scrapped. FG reversal to be raised in ERP."))
QA.sort(key=lambda q: (q["date"], q["wo"]))

# ======================= GOLDEN =======================
def wo_cost(wo_id, golden=True):
    mat = 0.0; burden = 0.0; surch = 0.0
    for x in ISSUES:
        owner = x["wo"]
        if golden and x is TX_ISSUE: owner = "WO-26417"
        if golden and x.get("owner"): owner = x["owner"]
        if golden and x is DIE_ISSUE: continue          # tooling, not material
        if golden and x.get("dup"): continue             # T13 re-keyed duplicate
        if owner != wo_id: continue
        L = x.get("true_lot", x["lot"]) if golden else x["lot"]
        if golden:
            base = x.get("true_qty", x["qty"]) * L["usd_unit"]
            r = burden_rate(L["cls"], x["date"])
            surch += x["qty"] * L["price"] * L["w"] * L["fx"] * SURCHARGE if L["surch"] else 0
        else:
            base = x["qty"] * L["price"] * L["w_tab"]   # naive: workbook lookup weight, PO price as dollars, no surcharge
            r = draft_burden(L["cls"])
        mat += base; burden += base * r
    fin = sum(f["amount"] for f in FIN if f["wo"] == wo_id and (not golden or not (f["total_line"] or f.get("misposted"))))
    return mat, burden, fin, surch

golden = OrderedDict(); naive = OrderedDict()
for w in CLOSED:
    m, b, f, s = wo_cost(w, True)
    good = sum(r["qty"] for r in FG if r["wo"] == w and not r.get("misfiled") and not r.get("rerec"))
    assert good == WO[w]["good"]
    good -= QA_SCRAP.get(w, 0)
    total = m + b + f
    std = PRODUCTS[WO[w]["prod"]]["std"]
    golden[w] = dict(material=round(m + b, 2), mat_base=round(m, 2), burden=round(b, 2), finishing=round(f, 2), surcharge=round(s, 2),
                     total=round(total, 2), good=good, cpu=round(total / good, 2), std=std, variance=round(total - std * good, 2))
    m2, b2, f2, _ = wo_cost(w, False)
    t2 = m2 + b2 + f2; q = WO[w]["qty"]
    naive[w] = dict(material=round(m2 + b2, 2), finishing=round(f2, 2), total=round(t2, 2), good=q, cpu=round(t2 / q, 2), std=std,
                    variance=round(t2 - std * q, 2))
G_TOTAL = round(sum(g["total"] for g in golden.values()), 2)
G_VAR = round(sum(g["variance"] for g in golden.values()), 2)
G_SURCH = round(sum(g["surcharge"] for g in golden.values()), 2)
G_BURDEN = round(sum(g["burden"] for g in golden.values()), 2)
N_TOTAL = round(sum(g["total"] for g in naive.values()), 2)
N_VAR = round(sum(g["variance"] for g in naive.values()), 2)

if __name__ == "__main__":
    print(len(LOTS), "GRN lines;", len(ISSUES), "issues;", len(FG), "FG receipts;", len(FIN), "finishing lines;", len(PICKS), "pick lines")
    for i, L in enumerate(LOTS):
        if L["forced"] in ("EUR",): print("EUR lot", L["id"], "GRN row", i + 2)
    print("TX lot", TX["id"], "dup inv total", DUP_TOTAL)
    print(f"{'WO':9} {'mat':>10} {'fin':>9} {'total':>10} {'good':>5} {'cpu':>8} {'std':>7} {'var':>10} | naive cpu   naive var")
    for w in CLOSED:
        g = golden[w]; n = naive[w]
        print(f"{w:9} {g['material']:10.2f} {g['finishing']:9.2f} {g['total']:10.2f} {g['good']:5} {g['cpu']:8.2f} {g['std']:7.2f} {g['variance']:10.2f} | {n['cpu']:8.2f} {n['variance']:10.2f}")
    print("TOTAL", G_TOTAL, "VAR", G_VAR, "SURCH", G_SURCH, "BURDEN", G_BURDEN, "| naive", N_TOTAL, N_VAR)
    # per-trap sensitivity on cpu
    for x in ISSUES:
        if x["qty"] < 0: print("neg issue", x)
