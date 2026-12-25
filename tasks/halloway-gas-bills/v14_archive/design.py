"""Halloway Foods - Corrin Gas Supply November 2026 invoice check.
Single source of truth: every site, read, CV and price, plus the golden answer, Corrin's (trap) figures
and the per-trap alternative answers. emit_xlsx.py and gen_parts.py import this file."""
import random, datetime as dt
from decimal import Decimal, ROUND_HALF_UP

D = dt.date
IMP = Decimal("2.83")          # m3 per hundred cubic feet (Gas (Calculation of Thermal Energy) Regs 1996 reg 2(2))
CF = Decimal("1.02264")        # temperature and pressure conversion factor, AQ <= 732,000 kWh, no converter
P_FROM, P_TO = D(2026, 11, 1), D(2026, 11, 30)
DAYS = 30
OPEN_DATE, CLOSE_DATE = D(2026, 10, 31), D(2026, 11, 30)

def q2(x): return Decimal(x).quantize(Decimal("0.01"), ROUND_HALF_UP)
def q0(x): return Decimal(x).quantize(Decimal("1"), ROUND_HALF_UP)

# ------------------------------------------------------------------ daily CVs (MJ/m3), gas days 1 Sep - 30 Nov 2026
LDZS = ["NW", "WN", "WS", "WM", "NO"]
BASE = {"NW": 39.46, "WN": 38.97, "WS": 39.21, "WM": 39.58, "NO": 39.35}
CV_DAYS = [D(2026, 9, 1) + dt.timedelta(days=i) for i in range(91)]
_r = random.Random(4410)
CV = {z: {} for z in LDZS}
for z in LDZS:
    for d in CV_DAYS:
        CV[z][d] = round(BASE[z] + _r.uniform(-0.22, 0.22), 2)

def cv_avg(z, a, b):
    vals = [Decimal(str(CV[z][d])) for d in CV_DAYS if a <= d <= b]
    return q2(sum(vals) / len(vals))

# ------------------------------------------------------------------ sites on the Corrin contract
# rate p/kWh, standing p/day
SITES = [
    dict(code="HF01", name="Ashby Road Bakery", town="Warrington", mprn="2149836507", ldz="NW", serial="E6S07714932", model="U6 diaphragm",
         dials=5, imp="I", corr="", aq=318400, rate=Decimal("5.412"), sc=Decimal("185.00"), open=16412, close=17318),
    dict(code="HF02", name="Kirkby Distribution Office", town="Kirkby", mprn="2150447819", ldz="NW", serial="G4A11820645", model="G4 diaphragm",
         dials=4, imp="M", corr="", aq=104900, rate=Decimal("6.105"), sc=Decimal("96.50"), open=9612, close=388, var_rate=Decimal("6.540")),
    dict(code="HF03", name="Mersey Way Kitchen", town="Liverpool", mprn="2148920336", ldz="NW", serial="G16M3307118", model="U16 diaphragm",
         dials=5, imp="M", corr="", aq=341700, rate=Decimal("5.388"), sc=Decimal("185.00"), open=47905, close=50410, est_open=48620, var_rate=Decimal("5.795")),
    dict(code="HF04", name="Halton Plant", town="Runcorn", mprn="2152603918", ldz="NW", serial="RM100-0457712", model="G100 rotary",
         dials=7, imp="M", corr="VC-31-88402", aq=14862000, rate=Decimal("4.276"), sc=Decimal("1450.00"), open=1284350, close=1402180),
    dict(code="HF05", name="Speke Store", town="Liverpool", mprn="2149018822", ldz="NW", serial="G10K2209931", model="U16 diaphragm",
         dials=5, imp="M", corr="", aq=236500, rate=Decimal("5.640"), sc=Decimal("142.00"), open=23104, close=1262,
         removal=23560, new_serial="G16N6604217", install=4, exch=D(2026, 11, 12)),
    dict(code="HF06", name="Wrexham Depot", town="Wrexham", mprn="2160785541", ldz="WN", serial="G16L4419026", model="U16 diaphragm",
         dials=5, imp="M", corr="", aq=242100, rate=Decimal("5.702"), sc=Decimal("142.00"), open=4522, close=4705, mult=10,   # index reads in tens (fixed zero drum), stored raw, shown with the zero by number format
         sub=dict(serial="G6M7712408", open=7804, close=7926), aq_shown=24210),   # v14: industry AQ built on the raw reads again (rule now stated in clause 3.4; v13 T11 5/6 caught)   # v10: true AQ back (v9 raw-read AQ took T11 to 6/6 missed)   # v9: sub below the raw main reading; industry AQ built on the raw reads   # Halloway's private canteen sub-meter, downstream of the main meter
    dict(code="HF07", name="Bootle Store", town="Bootle", mprn="2147661290", ldz="NW", serial="G10J8815403", model="U16 diaphragm",
         dials=5, imp="M", corr="", aq=207800, rate=Decimal("5.640"), sc=Decimal("142.00"), open=38840, close=40395, var_rate=Decimal("6.015")),
    dict(code="HF08", name="St Helens Kitchen", town="St Helens", mprn="2151370964", ldz="NW", serial="G16P2780513", model="U16 diaphragm",
         dials=5, imp="M", corr="", aq=188600, rate=Decimal("5.575"), sc=Decimal("142.00"), open=30210, close=31884,
         cos=D(2026, 11, 9), cos_read=30578),
]
COS_SHOWN = D(2026, 9, 11)     # HF08 supply start as keyed in the meter point extract (day and month swapped); real 09/11/2026
BY = {s["code"]: s for s in SITES}

# Corrin's own billing choices for November (the errors)
CORRIN = {
    "HF01": dict(open=16412, otype="A", close=17318, ctype="A", imp=False, cf=True, ldz="NW"),          # imperial read as m3
    "HF02": dict(open=9612, otype="A", close=498, ctype="E", imp=False, cf=True, ldz="NW", est=True),  # rejected actual 0388, estimate 0498
    "HF03": dict(open=48620, otype="E", close=50410, ctype="A", imp=False, cf=True, ldz="NW"),      # opened at the old estimate
    "HF04": dict(open=1284350, otype="A", close=1402180, ctype="A", imp=False, cf=True, ldz="NW"),  # CF on corrected volume
    "HF05": dict(open=23104, otype="A", close=24250, ctype="E", imp=False, cf=True, ldz="NW"),      # exchange keyed 11/12: old meter to an estimate
    "HF06": dict(open=4522, otype="A", close=4705, ctype="A", imp=False, cf=True, ldz="NW"),      # NW CV for a WN site
    "HF07": dict(open=38840, otype="A", close=40395, ctype="A", imp=False, cf=True, ldz="NW"),
    "HF08": dict(open=30210, otype="A", close=31884, ctype="A", imp=False, cf=True, ldz="NW"),            # billed from 1 Nov; supply began 9 Nov
}
# T7: a rate variation for HF02, HF03 and HF07 from 1 Nov was withdrawn (struck through in the site schedule); Corrin bills it anyway
TRAPS_OF = {"HF01": {"T1", "T10"}, "HF02": {"T2", "T7"}, "HF03": {"T3", "T7", "T10"}, "HF04": {"T4", "T10"}, "HF05": {"T5"}, "HF06": {"T6", "T9", "T11"}, "HF07": {"T7"}, "HF08": {"T8"}}
ALL = {"T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11"}
# T10: clause 3.6's sentence adding 18.00p/day to the standing charge of sites with AQ above 300,000 kWh from 1 Nov is struck through (withdrawn)
SC_UPLIFT, SC_UPLIFT_AQ = Decimal("18.00"), 300000
EXCH_SHOWN = D(2026, 12, 11)    # HF05 exchange date as keyed (day and month swapped); real date 12/11

def units(s, caught):
    """metered units for November under the set of traps caught."""
    c = s["code"]
    if c == "HF02":
        return (10 ** s["dials"] - s["open"] + s["close"]) if "T2" in caught else (CORRIN[c]["close"] + 10 ** 4 - s["open"])
    if c == "HF03":
        return s["close"] - (s["open"] if "T3" in caught else s["est_open"])
    if c == "HF08":
        return s["close"] - (s["cos_read"] if "T8" in caught else s["open"])
    if c == "HF06":
        return (s["close"] - s["open"]) * (s["mult"] if "T11" in caught else 1)
    if c == "HF05":
        return ((s["removal"] - s["open"]) + (s["close"] - s["install"])) if "T5" in caught else (CORRIN[c]["close"] - s["open"])
    return s["close"] - s["open"]

def bill(s, caught):
    c = s["code"]
    u = Decimal(units(s, caught))
    vol = u * IMP if (s["imp"] == "I" and "T1" in caught) else u
    use_cf = not (s["corr"] and "T4" in caught)
    conv = vol * CF if use_cf else vol
    ldz = s["ldz"] if "T6" in caught else CORRIN[c]["ldz"]
    start = s["cos"] if (c == "HF08" and "T8" in caught) else P_FROM
    days = (P_TO - start).days + 1
    cv = cv_avg(ldz, start, P_TO)
    kwh = q0(conv * cv / Decimal("3.6"))
    rate = s["var_rate"] if ("var_rate" in s and "T7" not in caught) else s["rate"]
    energy = q2(kwh * rate / 100)
    if c == "HF06" and "T9" not in caught:     # Corrin bills the private sub-meter as a second meter line
        su = Decimal(s["sub"]["close"] - s["sub"]["open"])
        k2 = q0(su * CF * cv / Decimal("3.6")); e2 = q2(k2 * rate / 100)
        u, vol, kwh, energy = u + su, vol + su, kwh + k2, energy + e2
    sc = s["sc"] + (SC_UPLIFT if (s["aq"] > SC_UPLIFT_AQ and "T10" not in caught) else 0)
    stand = q2(days * sc / 100)
    return dict(units=int(u), vol=vol, cf=CF if use_cf else None, cv=cv, kwh=int(kwh), rate=rate, days=days, start=start, energy=energy, stand=stand, total=energy + stand,
                exact=kwh * rate / 100)

def compute(caught):
    out = {s["code"]: bill(s, caught) for s in SITES}
    out["TOTAL"] = sum(out[s["code"]]["total"] for s in SITES)
    corrin = None if caught == set() else compute(set())
    out["OVER"] = sum(max(Decimal(0), (corrin or out)[s["code"]]["total"] - out[s["code"]]["total"]) for s in SITES)
    return out

GOLD = compute(ALL)
TRAP = compute(set())

# guards: no half pennies; every trap moves its own site's kWh and charge; the trap answer equals Corrin's invoice
for k, v in GOLD.items():
    if k in ("TOTAL", "OVER"): continue
    for cs in (ALL, set()):
        e = compute(cs)[k]["exact"] * 100
        assert (e - e.to_integral_value(rounding="ROUND_FLOOR")) != Decimal("0.5"), ("half penny", k)
for s in SITES:
    for t in ALL:
        alt = compute(ALL - {t})[s["code"]]
        if t in TRAPS_OF[s["code"]]:
            assert alt["total"] != GOLD[s["code"]]["total"], (s["code"], t)
            if t not in ("T7", "T10"): assert alt["kwh"] != GOLD[s["code"]]["kwh"], (s["code"], t)
        else:
            assert alt == GOLD[s["code"]], (s["code"], t)

if __name__ == "__main__":
    for s in SITES:
        g, t = GOLD[s["code"]], TRAP[s["code"]]
        print(s["code"], "gold", g["units"], float(g["vol"]), g["cv"], g["kwh"], g["total"], "| corrin", t["units"], t["cv"], t["kwh"], t["total"])
    print("TOTAL gold", GOLD["TOTAL"], "corrin", TRAP["TOTAL"])
    for z in LDZS: print(z, cv_avg(z, P_FROM, P_TO), cv_avg(z, D(2026, 10, 1), D(2026, 10, 31)))

# ------------------------------------------------------------------ history: month-end reads, 31 Dec 2025 - 31 Oct 2026
MONTH_ENDS = [D(2025, 12, 31)] + [(D(2026, m + 1, 1) - dt.timedelta(days=1)) for m in range(1, 11)] + [D(2026, 10, 31)]
MONTH_ENDS = sorted(set(MONTH_ENDS))           # 31 Dec 2025, 31 Jan ... 31 Oct 2026 (11 dates)
W = [0.135, 0.12, 0.105, 0.08, 0.055, 0.04, 0.035, 0.037, 0.05, 0.075]   # Jan..Oct share of a year
_h = random.Random(9031)

def kwh_per_unit(s):
    f = 39.4 / 3.6
    if s["corr"]: return f
    return f * 1.02264 * (2.83 if s["imp"] == "I" else 1) * s.get("mult", 1)

HIST = {}       # code -> list of (date, read) month-end actual reads, oldest first; last is 31 Oct actual
for s in SITES:
    annual = s["aq"] / kwh_per_unit(s)
    use = [int(round(annual * w * _h.uniform(0.93, 1.07))) for w in W]
    reads = [s["open"]]
    for u in reversed(use): reads.insert(0, reads[0] - u)
    if s["code"] == "HF02":   # 4-dial meter: no earlier rollover in the year
        assert reads[0] > 0
    assert min(reads) > 0, s["code"]
    HIST[s["code"]] = list(zip(MONTH_ENDS, reads))

# monthly average CVs Jan-Aug (history only); Sep and Oct come from the daily table
MCV = {z: {m: round(BASE[z] + _h.uniform(-0.12, 0.12), 2) for m in range(1, 9)} for z in LDZS}
for z in LDZS:
    MCV[z][9] = float(cv_avg(z, D(2026, 9, 1), D(2026, 9, 30))); MCV[z][10] = float(cv_avg(z, D(2026, 10, 1), D(2026, 10, 31)))

PENNANT_RATE = {"HF01": ("5.910", "172.00"), "HF02": ("6.480", "92.00"), "HF03": ("5.870", "172.00"), "HF04": ("4.655", "1390.00"),
                "HF05": ("6.050", "131.00"), "HF06": ("6.120", "131.00"), "HF07": ("6.050", "131.00"), "HF08": ("5.980", "131.00")}
HF03_OCT_EST = 48620

def hist_invoices():
    """Invoice history Jan-Oct 2026. Pennant (Jan-Sep) bills correctly; Corrin's October bill repeats Corrin's errors."""
    rows = []
    for s in SITES:
        c = s["code"]; h = HIST[c]
        for i in range(1, len(h)):
            a, b = h[i - 1], h[i]; m = b[0].month
            corrin = m == 10 and c != "HF08"
            o_read, c_read, ctype = a[1], b[1], "A"
            if corrin and c == "HF03": c_read, ctype = HF03_OCT_EST, "E"
            u = Decimal(c_read - o_read) * (1 if corrin else s.get("mult", 1))
            imp = (s["imp"] == "I") and not corrin
            vol = u * IMP if imp else u
            cf = None if (s["corr"] and not corrin) else CF
            ldz = "NW" if corrin else s["ldz"]
            cv = Decimal(str(MCV[ldz][m]))
            conv = vol * cf if cf else vol
            kwh = q0(conv * cv / Decimal("3.6"))
            if corrin: rate, sc = s["rate"], s["sc"]
            else: rate, sc = Decimal(PENNANT_RATE[c][0]), Decimal(PENNANT_RATE[c][1])
            days = (b[0] - a[0]).days
            net = q2(kwh * rate / 100) + q2(days * sc / 100)
            rows.append(dict(supplier="Corrin Gas Supply" if corrin else "Pennant Energy", site=c, mprn=s["mprn"], pfrom=a[0] + dt.timedelta(days=1),
                             pto=b[0], oread=o_read, otype="A", cread=c_read, ctype=ctype,
                             # v8: Pennant's units and volume columns show the raw index difference for the x10 meter; only its kWh carries the x10
                             units=c_read - o_read if s.get("mult") else int(u), vol=Decimal(c_read - o_read) if s.get("mult") else vol,
                             cf=cf, cv=cv, kwh=int(kwh), net=net,
                             serial=s["serial"]))
        if c == "HF08":   # Pennant's final bill, 1-8 November, to the change-of-supplier read
            a = h[-1]; u = Decimal(s["cos_read"] - a[1]); cv = cv_avg("NW", D(2026, 11, 1), D(2026, 11, 8))
            kwh = q0(u * CF * cv / Decimal("3.6")); rate, sc = Decimal(PENNANT_RATE[c][0]), Decimal(PENNANT_RATE[c][1])
            rows.append(dict(supplier="Pennant Energy", site=c, mprn=s["mprn"], pfrom=D(2026, 11, 1), pto=D(2026, 11, 8), oread=a[1], otype="A",
                             cread=s["cos_read"], ctype="A", units=int(u), vol=u, cf=CF, cv=cv, kwh=int(kwh),
                             net=q2(kwh * rate / 100) + q2(8 * sc / 100), serial=s["serial"]))
    return rows
