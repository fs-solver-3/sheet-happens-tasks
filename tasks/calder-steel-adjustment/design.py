"""Calder Stamping Co. - Q3 2026 steel price adjustment claim to Norvane Seating (Lansing).
Single source of truth: all workbook data, the golden answer and the naive (trap-test) answer.

Contract (NSS-SA-2024-07, Schedule 7 steel economics):
  7.1 base index $842.xx/st (Q4 2025 average HRC Midwest)
  7.2 adj per piece = (quarter index - base) / 2000 x blank weight (lb), rounded to $0.0001
  7.3 quarter index = average of the weekly assessments for weeks ending in the PRIOR quarter (Q3 shipments -> Q2 average)
  7.4 [WHOLE ROW STRUCK - deleted by Amendment 2] cap: adjustment limited to +/-6% of piece price per quarter
  7.5 applies to pieces shipped (ASN ship date) in the quarter to ship-to 4410 Lansing and invoiced, net of pieces
      returned under RMA against shipments of the same quarter
  7.6 where the publisher corrects an assessment, the corrected value is used
"""
import random, datetime as dt, math
from collections import OrderedDict
from decimal import Decimal, ROUND_HALF_UP

def hu(x, n=2):
    """Round half-up like Excel, on the exact decimal value (floats go through repr)."""
    d = x if isinstance(x, Decimal) else Decimal(repr(x)) if isinstance(x, float) else Decimal(x)
    return float(d.quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))
def amt(q, a):
    return hu(Decimal(q) * Decimal(repr(a)), 2)

R = random.Random(7104)
D = lambda y, m, d: dt.date(y, m, d)

# ---------------- index: weekly HRC Midwest assessments ($/short ton), week ending Friday ----------------
def fridays(a, b):
    d = a
    while d.weekday() != 4: d += dt.timedelta(days=1)
    while d <= b:
        yield d; d += dt.timedelta(days=7)

# smooth path: Jan-25 ~760, Q4-25 ~842, Q1-26 ~950, Q2-26 ~1035, Q3-26 ~985, Q4-26 ~930
anchors = [(D(2025, 1, 3), 758), (D(2025, 6, 27), 795), (D(2025, 9, 26), 812), (D(2025, 12, 26), 868),
           (D(2026, 3, 27), 991), (D(2026, 5, 15), 1052), (D(2026, 6, 26), 1018), (D(2026, 9, 25), 962), (D(2026, 11, 27), 931)]
def path(d):
    for (a, va), (b, vb) in zip(anchors, anchors[1:]):
        if a <= d <= b:
            t = (d - a).days / (b - a).days
            return va + (vb - va) * t
    return anchors[-1][1]
INDEX = []   # dict(week, value, published)
for f in fridays(D(2025, 1, 1), D(2026, 11, 27)):
    v = round(path(f) + R.uniform(-9, 9))
    INDEX.append(dict(week=f, value=v, published=v))
# T2: two May weeks published too high; corrected only in the publisher's notice (a picture on the Index tab)
CORR = {D(2026, 5, 15): 54, D(2026, 5, 22): 54}
for r in INDEX:
    if r["week"] in CORR:
        r["published"] = r["value"] + CORR[r["week"]]
IDX = {r["week"]: r for r in INDEX}

def q_avg(y, q, corrected=True):
    m0 = 3 * (q - 1) + 1
    a = D(y, m0, 1); b = (D(y, m0 + 3, 1) if m0 + 3 <= 12 else D(y + 1, 1, 1)) - dt.timedelta(days=1)
    vals = [(r["value"] if corrected else r["published"]) for r in INDEX if a <= r["week"] <= b]
    return sum(vals) / len(vals), len(vals)

# T13: the feed is dated by WEEK COMMENCING (Monday = Friday week-ending - 4 days). Clause 7.3 averages the weeks ENDING
#   in the quarter, so filtering the feed's own dates picks the wrong 13 weeks at each quarter boundary.
COMMENCE = lambda fri: fri - dt.timedelta(days=4)
def q_avg_c(y, q, corrected=True):
    m0 = 3 * (q - 1) + 1
    a = D(y, m0, 1); b = (D(y, m0 + 3, 1) if m0 + 3 <= 12 else D(y + 1, 1, 1)) - dt.timedelta(days=1)
    vals = [(r["value"] if corrected else r["published"]) for r in INDEX if a <= COMMENCE(r["week"]) <= b]
    return sum(vals) / len(vals), len(vals)

BASE = round(q_avg(2025, 4)[0], 2)          # 7.1 states this figure
# v23: second index. Parts marked CRC in Appendix B use the MetalsWire CRC Midwest MONTHLY average (no week question,
#   no correction). Clause 7.3: quarter index = average of the three monthly figures for the prior quarter.
_RC = random.Random(2323)
CRC = OrderedDict()
_m = D(2025, 1, 1)
while _m <= D(2026, 11, 1):
    CRC[_m] = round(path(_m + dt.timedelta(days=14)) + 198 + _RC.uniform(-7, 7) - (0.18 * max(0, (_m - D(2025, 10, 1)).days) / 30.4) * 6)
    _m = D(_m.year + (_m.month == 12), _m.month % 12 + 1, 1)
def crc_q(y, q):
    v = [CRC[D(y, 3 * (q - 1) + k, 1)] for k in (1, 2, 3)]
    return sum(v) / 3
CRC_BASE = round(crc_q(2025, 4), 2)
CRC_Q1, CRC_Q2 = crc_q(2026, 1), crc_q(2026, 2)
Q2_AVG, Q2_N = q_avg(2026, 2, True)
Q2_PUB, _ = q_avg(2026, 2, False)
Q1_AVG, _ = q_avg(2026, 1, True)
Q2_COMM, _ = q_avg_c(2026, 2, True)      # T13 miss (picture caught)
Q2_COMM_PUB, _ = q_avg_c(2026, 2, False) # T13 + T2 miss
Q1_FILED, _ = q_avg_c(2026, 1, False)    # what the Q2 claim tab pulls from the Index block
CAP = 0.06

# ---------------- parts (Appendix B: Norvane Lansing) ----------------
# cust part, calder part, desc, piece price, blank lb, net lb, status
PARTS = [
    ("NS-44120", "C-71402", "Seat track bracket LH", 7.42, 6.85, 4.91, "Active"),
    ("NS-44121", "C-71403", "Seat track bracket RH", 7.42, 6.85, 4.91, "Active"),
    ("NS-45310", "C-71520", "Recliner mounting plate", 8.45, 5.12, 3.64, "Active"),
    ("NS-46602", "C-71688", "Cross-member reinforcement", 18.40, 11.40, 8.37, "Active"),
    ("NS-47015", "C-71745", "Riser front, e-coated", 5.85, 3.47, 2.65, "Active"),
    ("NS-48230", "C-71890", "Height adjuster sector, fine-blanked", 3.40, 2.36, 1.71, "Active"),
    ("NS-43007", "C-70955", "Seat pan support (EOP Mar-26)", 6.10, 5.40, 3.92, "End of production"),
    ("NS-49110", "C-71960", "Lumbar bracket (launch Nov-26)", 3.95, 2.88, 2.10, "PPAP approved"),
    ("NS-44990", "C-71399", "Seat track bracket LH - service", 9.80, 6.85, 4.91, "Service"),
]
SHIPPING = [p[0] for p in PARTS[:6]]
P = {p[0]: dict(cust=p[0], calder=p[1], desc=p[2], price=p[3], blank=p[4], net=p[5], status=p[6]) for p in PARTS}
IDX_OF = {"NS-44120": "HRC", "NS-44121": "HRC", "NS-46602": "HRC", "NS-45310": "CRC", "NS-47015": "CRC", "NS-48230": "CRC",
          "NS-43007": "HRC", "NS-49110": "CRC", "NS-44990": "HRC"}
for _k, _v in IDX_OF.items(): P[_k]["idx"] = _v
# T11: Appendix B carries the blank and net weights of two parts in KG (metric drawings), shown only by the number format;
#   the column header says lb and the Part master tab has the lb figures. Converting back gives the same 4-dp rates.
LB_PER_KG = 2.20462262
KG_PARTS = ()   # v14: kg trap removed, all weights in lb
for _cp in SHIPPING:
    _k = _cp in KG_PARTS
    P[_cp]["ap_blank"] = round(P[_cp]["blank"] / LB_PER_KG, 4) if _k else P[_cp]["blank"]
    P[_cp]["ap_net"] = round(P[_cp]["net"] / LB_PER_KG, 4) if _k else P[_cp]["net"]
for _p in PARTS[6:]:
    P[_p[0]]["ap_blank"] = P[_p[0]]["blank"]; P[_p[0]]["ap_net"] = P[_p[0]]["net"]

def adj(part, avg, cap=False, as_listed=False, crc=None):
    """avg = the HRC quarter index used; CRC parts use crc (default: the Q2 2026 CRC average) against the CRC base."""
    p = P[part]
    rise = ((CRC_Q2 if crc is None else crc) - CRC_BASE) if p["idx"] == "CRC" else (avg - BASE)
    raw = rise / 2000.0 * (p["ap_blank"] if as_listed else p["blank"])
    if cap:
        lim = CAP * p["price"]
        raw = max(-lim, min(lim, raw))
    return round(raw + 1e-12, 4)

# ---------------- customers / ship-tos ----------------
CUSTS = [("NVS-LAN", "Norvane Seating Systems - Lansing", "4410", "NSS-SA-2024-07"),
         ("NVS-HMO", "Norvane Seating Systems - Hermosillo", "4470", "NSS-MX-2025-02"),
         ("BRK-TRY", "Brookline Interiors - Troy", "2210", "BI-2023-11"),
         ("HLD-FLT", "Holden Axle & Frame - Flint", "3105", "HAF-2024-03"),
         ("TMR-DEC", "Tamarack Mobility - Decatur", "5520", "TM-2025-09")]
OTHER_PARTS = {"BRK-TRY": [("BI-2210-%03d" % i, "C-6%04d" % (2100 + i * 7)) for i in range(1, 9)],
               "HLD-FLT": [("HA-71%03d" % (i * 3), "C-5%04d" % (3300 + i * 11)) for i in range(1, 11)],
               "TMR-DEC": [("TMB-%04d" % (400 + i * 13), "C-8%04d" % (1500 + i * 5)) for i in range(1, 7)]}

# ---------------- shipments (ASN log) Apr-Nov 2026 ----------------
SHIP = []   # dict(asn, date, cust, shipto, cpart, calder, qty, inv, invdate, price, nc)
weekly_rate = {"NS-44120": 2400, "NS-44121": 2400, "NS-45310": 3100, "NS-46602": 1250, "NS-47015": 4200, "NS-48230": 1650}
def workdays(a, b):
    d = a
    while d <= b:
        if d.weekday() < 5: yield d
        d += dt.timedelta(days=1)
for d in workdays(D(2026, 4, 1), D(2026, 11, 20)):
    for cp in SHIPPING:
        if d.weekday() in ((1, 3) if cp in ("NS-46602", "NS-48230") else (0, 2, 4)):
            n = 2 if cp in ("NS-46602", "NS-48230") else 3
            q = int(round(weekly_rate[cp] / n * R.uniform(0.85, 1.15) / 50) * 50)
            SHIP.append(dict(date=d, cust="NVS-LAN", shipto="4410", cpart=cp, calder=P[cp]["calder"], qty=q))
    # Hermosillo takes the two seat-track brackets and the riser (T5: separate contract, no steel clause)
    if d.weekday() == 2:
        for cp in ("NS-44120", "NS-44121", "NS-47015"):
            SHIP.append(dict(date=d, cust="NVS-HMO", shipto="4470", cpart=cp, calder=P[cp]["calder"], qty=int(round(R.uniform(600, 1100) / 50) * 50)))
    for c, plist in OTHER_PARTS.items():
        for cp, cal in plist:
            if R.random() < 0.18:
                SHIP.append(dict(date=d, cust=c, shipto=[x for x in CUSTS if x[0] == c][0][2], cpart=cp, calder=cal, qty=int(round(R.uniform(300, 4000) / 50) * 50)))
# T6: no-charge PPAP / sample shipments (invoiced at zero) in Q3
SAMPLES = [dict(date=D(2026, 7, 21), cust="NVS-LAN", shipto="4410", cpart="NS-46602", calder="C-71688", qty=300, nc=True),
           dict(date=D(2026, 9, 9), cust="NVS-LAN", shipto="4410", cpart="NS-47015", calder="C-71745", qty=500, nc=True),
           dict(date=D(2026, 8, 12), cust="NVS-LAN", shipto="4410", cpart="NS-44120", calder="C-71402", qty=400, nc=True, extra=True),
           dict(date=D(2026, 9, 2), cust="NVS-LAN", shipto="4410", cpart="NS-44121", calder="C-71403", qty=250, nc=True, extra=True)]
SHIP += SAMPLES
# T3: cutoff - shipped 30-Jun invoiced 01-Jul (Q2), shipped 30-Sep invoiced 02-Oct (Q3)
CUT_IN = dict(date=D(2026, 9, 30), cust="NVS-LAN", shipto="4410", cpart="NS-45310", calder="C-71520", qty=1050, invdate=D(2026, 10, 2))
CUT_OUT = dict(date=D(2026, 6, 30), cust="NVS-LAN", shipto="4410", cpart="NS-44120", calder="C-71402", qty=600, invdate=D(2026, 7, 1))
SHIP += [CUT_IN, CUT_OUT]

# T7/T8 (silent): one Lansing shipment of each uncapped part keyed with the customer part number's digits transposed;
#   the Calder part number and unit price on the line are the real part's
def _miskey(cp, wrong, a, b):
    c = [s for s in SHIP if s["cust"] == "NVS-LAN" and s["cpart"] == cp and a <= s["date"] <= b and not s.get("nc")]
    x = max(c, key=lambda s: s["qty"]); x["cpart_keyed"] = wrong; return x
MK1 = _miskey("NS-47015", "NS-47051", D(2026, 8, 17), D(2026, 8, 28))
MK2 = _miskey("NS-48230", "NS-48320", D(2026, 7, 20), D(2026, 7, 31))
# T10: two ASNs that Norvane's EDI rejected were cancelled and re-sent the next working day as new ASNs. The ERP export
#   still carries the cancelled lines (same part, qty and invoice number as the re-sent ASN); only a cell note on the
#   cancelled ASN says nothing shipped on it.
VOIDS = []
def _void(cp, a, b):
    c = [s for s in SHIP if s["cust"] == "NVS-LAN" and s["cpart"] == cp and a <= s["date"] <= b and not s.get("nc") and "cpart_keyed" not in s]
    x = c[len(c) // 2]; d = x["date"] - dt.timedelta(days=1)
    while d.weekday() >= 5: d -= dt.timedelta(days=1)
    v = dict(date=d, cust="NVS-LAN", shipto="4410", cpart=cp, calder=x["calder"], qty=x["qty"], nc=False, extra=True, void=True, reissue=x)
    VOIDS.append(v); return v
_void("NS-44121", D(2026, 8, 3), D(2026, 8, 14))
_void("NS-48230", D(2026, 9, 14), D(2026, 9, 25))
SHIP += VOIDS
SHIP.sort(key=lambda s: (s["date"], s["cust"], s["cpart"]))
inv = 260410
for i, s in enumerate(SHIP):
    s["asn"] = f"ASN-{58200 + i}"
    if s.get("void"): continue          # invoice fields copied from the re-sent ASN below
    if s.get("extra"): s.setdefault("invdate", s["date"])   # v4 samples: no RNG draw, so the rest of the data is unchanged
    else: s.setdefault("invdate", s["date"] + dt.timedelta(days=R.choice([0, 0, 1, 1, 2])))
    if s["invdate"].weekday() >= 5: s["invdate"] += dt.timedelta(days=7 - s["invdate"].weekday())
    if s["invdate"].month != s["date"].month and s is not CUT_IN and s is not CUT_OUT:
        s["invdate"] = s["date"]
    s["inv"] = f"INV-{inv}"; inv += 1
    s.setdefault("nc", False)
    if s["cust"].startswith("NVS"):
        s["price"] = 0.0 if s["nc"] else P[s["cpart"]]["price"]
    else:
        s["price"] = round(R.uniform(2.5, 14.0), 2)
for v in VOIDS:
    x = v["reissue"]; v.update(inv=x["inv"], invdate=x["invdate"], price=x["price"])

# N3 (v12): ship date keyed day/month swapped on two Lansing lines; ASN number, invoice number and invoice date fix the real date
DK1, DK2 = [x for x in SHIP if x["asn"] == "ASN-58791"][0], [x for x in SHIP if x["asn"] == "ASN-59300"][0]
for x in (DK1, DK2):
    x["date_keyed"] = D(2026, x["date"].day, x["date"].month); assert x["cust"] == "NVS-LAN"
shown = lambda s: s.get("date_keyed", s["date"])
# ERP export on the Shipments tab covers ship dates from 1 Jun 2026 (keeps the workbook description under the kit size limit)
SHIP_X = sorted([s for s in SHIP if s["date"] >= D(2026, 6, 1)], key=lambda s: (shown(s), s["asn"]))
# N1 (v12): two ASNs appear as one total line AND as their lot lines (same ASN + invoice), among ordinary multi-lot ASNs.
#   Norvane's remittances pay each invoice once, for the lots only.
REPOST = {"ASN-59006": (350, 500), "ASN-59147": (400, 550)}
_R2 = random.Random(1212)
_plain = [s for s in SHIP_X if not s["nc"] and not s.get("void") and "cpart_keyed" not in s and "date_keyed" not in s and s["qty"] >= 600 and s["asn"] not in REPOST and s not in (CUT_IN, CUT_OUT) and s not in [v["reissue"] for v in VOIDS]]
_lan = [s for s in _plain if s["cust"] == "NVS-LAN"]; _oth = [s for s in _plain if s["cust"] != "NVS-LAN"]
MULTI = {s["asn"]: s for s in _R2.sample(_lan, 26) + _R2.sample(_oth, 26)}
# N5 (v15): three Lansing shipments keyed to the Hermosillo plant. Unit price is the Lansing (Appendix B) price and Norvane's
#   remittance shows plant 4410 paid the invoice; Hermosillo lines carry Hermosillo's own prices and never appear there.
_c47 = [s for s in SHIP_X if s["cust"] == "NVS-LAN" and s["cpart"] == "NS-47015" and D(2026, 8, 3) <= s["date"] <= D(2026, 9, 16) and s["qty"] <= 1300
        and not s["nc"] and "cpart_keyed" not in s and s["asn"] not in MULTI and s["asn"] not in {"ASN-58791"}]
N5 = [s for s in SHIP_X if s["asn"] in ("ASN-59045", "ASN-59126")] + [_c47[-1]]
assert len(N5) == 3
for s in N5:
    assert s["cust"] == "NVS-LAN" and s["asn"] not in MULTI and s["asn"] not in REPOST
    s["cust_keyed"], s["shipto_keyed"] = "NVS-HMO", "4470"
# N7 (v20): two Lansing lines have day and month swapped on BOTH the ship date and the invoice date, so the two agree. ASN and
#   invoice numbers sit in the true day's run and Norvane's payment date (net 45) fits only the true invoice date.
N7 = [s for s in SHIP_X if s["asn"] in ("ASN-59133", "ASN-59306")]
assert len(N7) == 2
for s in N7:
    assert s["asn"] not in MULTI and s not in N5 and "cpart_keyed" not in s
    s["invdate"] = s["date"]; s["date_keyed"] = s["inv_keyed"] = D(2026, s["date"].day, s["date"].month)
shown_inv = lambda s: s.get("inv_keyed", s["invdate"])
SHIP_X.sort(key=lambda s: (shown(s), s["asn"]))
HMO_PRICE = {"NS-44120": 7.18, "NS-44121": 7.18, "NS-47015": 5.02}
for s in SHIP:
    if s["cust"] == "NVS-HMO": s["price"] = HMO_PRICE[s["cpart"]]
SHIP_ROWS = []
_lots = _R2.sample(range(40000, 89999), 4000)
for s in SHIP_X:
    _l = {}
    lot = lambda n: _l.setdefault(n, f"L{_lots.pop()}")   # random heat/lot numbers, no date in them
    if s["asn"] in REPOST:
        assert sum(REPOST[s["asn"]]) == s["qty"]
        SHIP_ROWS.append((s, s["qty"], lot(1))); SHIP_ROWS += [(s, q, lot(i)) for i, q in enumerate(REPOST[s["asn"]], 1)]
    elif s["asn"] in MULTI:
        a = int(round(s["qty"] * _R2.uniform(.3, .7) / 50) * 50); SHIP_ROWS += [(s, a, lot(1)), (s, s["qty"] - a, lot(2))]
    else:
        SHIP_ROWS.append((s, s["qty"], lot(1)))
REMIT = OrderedDict()
for s in SHIP_X:
    if s["cust"] == "NVS-LAN" and not s["nc"] and not s.get("void"):
        e = REMIT.setdefault(s["inv"], [s["invdate"] + dt.timedelta(days=45), 0.0]); e[1] = hu(e[1] + s["qty"] * s["price"])
def _run(d):
    while d.weekday() != 3: d += dt.timedelta(days=1)
    return d
REMIT_ROWS = sorted((_run(d), i, a) for i, (d, a) in REMIT.items() if _run(d) <= D(2026, 11, 27))

# ---------------- returns (RMA) ----------------
def find_asn(cpart, a, b, cust="NVS-LAN"):
    c = [s for s in SHIP if s["cpart"] == cpart and s["cust"] == cust and a <= s["date"] <= b and not s["nc"] and not s.get("void")]
    return c[len(c) // 2]
RMAS = []   # N5 lines have no return against them (asserted below)
# T4: returns in Q3 against Q3 shipments (net out) and one in Q3 against a June shipment (belongs to Q2 - not netted)
r1 = find_asn("NS-45310", D(2026, 8, 3), D(2026, 8, 14)); RMAS.append(dict(date=D(2026, 8, 27), cust="NVS-LAN", cpart="NS-45310", qty=450, asn=r1["asn"], reason="Burr on mounting hole - 100% sort, rejects returned", q3=True))
r2 = find_asn("NS-46602", D(2026, 9, 1), D(2026, 9, 11)); RMAS.append(dict(date=D(2026, 9, 24), cust="NVS-LAN", cpart="NS-46602", qty=200, asn=r2["asn"], reason="Weld nut missing", q3=True))
r3 = find_asn("NS-44121", D(2026, 6, 8), D(2026, 6, 19)); RMAS.append(dict(date=D(2026, 7, 9), cust="NVS-LAN", cpart="NS-44121", qty=600, asn=r3["asn"], reason="Flange angle out of tolerance", q3=False))
# routine returns from other customers and other quarters
for _ in range(14):
    c = R.choice(["BRK-TRY", "HLD-FLT", "TMR-DEC"]); cp = R.choice(OTHER_PARTS[c])[0]
    cand = [s for s in SHIP if s["cpart"] == cp]
    if not cand: continue
    s = R.choice(cand)
    RMAS.append(dict(date=min(s["date"] + dt.timedelta(days=R.randint(8, 30)), D(2026, 11, 25)), cust=c, cpart=cp, qty=int(round(s["qty"] * R.uniform(0.05, 0.3) / 10) * 10), asn=s["asn"],
                     reason=R.choice(["Dimensional - customer reject", "Paint/e-coat defect", "Wrong label", "Damaged in transit", "Mixed parts in container"]), q3=None))
s = find_asn("NS-47015", D(2026, 10, 5), D(2026, 10, 16)); RMAS.append(dict(date=D(2026, 10, 29), cust="NVS-LAN", cpart="NS-47015", qty=300, asn=s["asn"], reason="Rust - storage", q3=False))
# T9: two Lansing returns against Q3 shipments, received in November with the credit memo not yet raised.
#   The Returns tab is saved filtered to Status = "Credited", so these rows are hidden in the sheet view.
p1 = find_asn("NS-44120", D(2026, 9, 14), D(2026, 9, 25)); RMAS.append(dict(date=D(2026, 11, 10), cust="NVS-LAN", cpart="NS-44120", qty=400, asn=p1["asn"], reason="Weld spatter on mounting face - lot returned", q3=True, pending=True))
p2 = find_asn("NS-45310", D(2026, 8, 24), D(2026, 9, 4)); RMAS.append(dict(date=D(2026, 11, 17), cust="NVS-LAN", cpart="NS-45310", qty=250, asn=p2["asn"], reason="Pierced hole missing - customer sort", q3=True, pending=True))
p3 = find_asn("NS-44121", D(2026, 7, 13), D(2026, 7, 24)); RMAS.append(dict(date=D(2026, 11, 12), cust="NVS-LAN", cpart="NS-44121", qty=300, asn=p3["asn"], reason="Flange cracked at bend - customer sort", q3=True, pending=True))
p4 = find_asn("NS-46602", D(2026, 8, 10), D(2026, 8, 21)); RMAS.append(dict(date=D(2026, 11, 19), cust="NVS-LAN", cpart="NS-46602", qty=150, asn=p4["asn"], reason="Weld nut torque failure", q3=True, pending=True))
PENDING = [r for r in RMAS if r.get("pending")]
RMAS.sort(key=lambda r: r["date"])
assert not {r["asn"] for r in RMAS} & {s["asn"] for s in N5 + N7}
cmn = 7720
for i, r in enumerate(RMAS):
    r["no"] = f"RMA-{3310 + i}"
    if r.get("pending") or (r["cust"] != "NVS-LAN" and r["date"] >= D(2026, 11, 5)):
        r["status"] = "Received - credit pending"; r["cm"] = None
    else:
        r["status"] = "Credited"; r["cm"] = f"CM-{cmn}"; cmn += 1

# ---------------- golden ----------------
Q3a, Q3b = D(2026, 7, 1), D(2026, 9, 30)
def pieces(cpart, golden=True):
    if golden:
        sh = sum(s["qty"] for s in SHIP if s["cust"] == "NVS-LAN" and s["cpart"] == cpart and Q3a <= s["date"] <= Q3b and not s["nc"] and not s.get("void"))
        q3asn = {s["asn"] for s in SHIP if Q3a <= s["date"] <= Q3b}
        ret = sum(r["qty"] for r in RMAS if r["cust"] == "NVS-LAN" and r["cpart"] == cpart and r["asn"] in q3asn)
        return sh - ret
    # naive: Norvane (any plant), by invoice date, incl. samples, net of every Q3-dated RMA
    sh = sum(q for s, q, _ in SHIP_ROWS if s["cust"].startswith("NVS") and s.get("cpart_keyed", s["cpart"]) == cpart and Q3a <= shown(s) <= Q3b and shown_inv(s) <= Q3b)
    ret = sum(r["qty"] for r in RMAS if r["cust"].startswith("NVS") and r["cpart"] == cpart and Q3a <= r["date"] <= Q3b)
    return sh - ret

golden = OrderedDict(); naive = OrderedDict()
for cp in SHIPPING:
    a = adj(cp, Q2_AVG, cap=False); q = pieces(cp, True)
    golden[cp] = dict(pieces=q, adj=a, amount=amt(q, a), raw=a, capped=adj(cp, Q2_AVG, cap=True))
    a2 = adj(cp, Q2_COMM_PUB, cap=True, as_listed=True); q2 = pieces(cp, False)
    naive[cp] = dict(pieces=q2, adj=a2, amount=amt(q2, a2))
G_TOTAL = hu(sum(Decimal(repr(g["amount"])) for g in golden.values()))
N_TOTAL = hu(sum(Decimal(repr(g["amount"])) for g in naive.values()))

# interim memo already billed for July shipments (on the published, uncorrected index; no cap) - a fixed figure
JULY = {cp: sum(s["qty"] for s in SHIP if s["cust"] == "NVS-LAN" and s["cpart"] == cp and s["date"].month == 7 and not s["nc"] and not s.get("void")) for cp in SHIPPING}
INTERIM = hu(sum(Decimal(JULY[cp]) * Decimal(repr(adj(cp, Q2_PUB))) for cp in SHIPPING))
G_BAL = hu(Decimal(repr(G_TOTAL)) - Decimal(repr(INTERIM)))
N_BAL = hu(Decimal(repr(N_TOTAL)) - Decimal(repr(INTERIM)))

# prior-quarter claim (Q2 shipments on the Q1 average, cap applied as the contract then stood)
Q2a, Q2b = D(2026, 4, 1), D(2026, 6, 30)
PRIOR = OrderedDict()
for cp in SHIPPING:
    q = sum(s["qty"] for s in SHIP if s["cust"] == "NVS-LAN" and s["cpart"] == cp and Q2a <= s["date"] <= Q2b and not s["nc"] and not s.get("void"))
    raw = round(((CRC_Q1 - CRC_BASE) if P[cp]["idx"] == "CRC" else (Q1_FILED - BASE)) / 2000 * P[cp]["ap_blank"], 4); lim = round(CAP * P[cp]["price"], 4)
    PRIOR[cp] = dict(pieces=q, raw=raw, cap=lim, applied=min(raw, lim), amount=amt(q, min(raw, lim)))

if __name__ == "__main__":
    print("index rows", len(INDEX), "ship lines", len(SHIP), "rmas", len(RMAS))
    print("BASE", BASE, "Q1", round(Q1_AVG, 2), "Q2 corr", round(Q2_AVG, 4), "Q2 pub", round(Q2_PUB, 4), "n", Q2_N)
    print(f"{'part':9} {'pcs':>7} {'adj':>8} {'amount':>11} {'cap?':>8} | {'n pcs':>7} {'n adj':>8} {'n amt':>11}")
    for cp in SHIPPING:
        g = golden[cp]; n = naive[cp]
        print(f"{cp:9} {g['pieces']:7} {g['adj']:8.4f} {g['amount']:11.2f} {g['capped']:8.4f} | {n['pieces']:7} {n['adj']:8.4f} {n['amount']:11.2f}")
    print("TOTAL", G_TOTAL, "INTERIM", INTERIM, "BAL", G_BAL, "| naive", N_TOTAL, N_BAL)
    print("CRC base", CRC_BASE, "Q1", round(CRC_Q1, 4), "Q2", round(CRC_Q2, 4), {f"{k:%b%y}": v for k, v in CRC.items()})
    print("prior", {k: (v['raw'], v['cap'], v['applied']) for k, v in PRIOR.items()})
