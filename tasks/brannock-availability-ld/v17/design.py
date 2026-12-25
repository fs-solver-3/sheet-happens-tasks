"""Brannock Rigg Wind Farm - 2026 availability LD check. Data + golden + trap answer from ONE event set.

Traps (see traps.csv for the prose):
  T1  Annex A row C601 (SCADA comms loss = Excused) is struck through (deleted by Variation No. 2). Unlisted codes
      are Contractor (cl. 4.2). Hits WTG02, WTG08.
  T2  Grid codes are Excused only where the Grid Operator Event Log records a disturbance at the POC overlapping
      the stop (cl. 4.4). Two grid-coded stops have no event. Hits WTG03, WTG09.
  T3  WTG07 gearbox stop starts 18 Dec 2025 (2025 archive log only) and runs to 6 Jan 2026. Hits WTG07.
  T4  WTG05 converter fault overlaps the site-wide loss of mains of 14 Mar; overlap counts once, as Excused (4.5).
  T5  Scheduled service (M401) is Excused only up to 40 h per WTG per year (4.3(b)). Hits WTG04, WTG06.
"""
import datetime as dt, random, json, os, math
from decimal import Decimal, ROUND_HALF_UP

D = dt.datetime
Y0, Y1 = D(2026, 1, 1), D(2027, 1, 1)
CAL_H = 8760
WTGS = ["WTG%02d" % i for i in range(1, 13)]
GUAR = Decimal("0.97")
LD_RATE = Decimal("55.00")
ALLOW_M401 = 35.0       # clause 4.3(b) as varied by Variation No. 4 (T12)
ALLOW_M401_OLD = 40.0   # the transcribed, pre-variation wording
rng = random.Random(20261206)

# ----------------------------------------------------------------- Annex A allocation table
# (code, description, allocation, struck)
CODES = [
    ("E201", "High wind speed stop (10-min mean above cut-out)", "Excused", False),
    ("E202", "Ice detected on rotor", "Excused", False),
    ("E203", "Ambient temperature below operating limit", "Excused", False),
    ("E204", "Lightning strike shutdown", "Excused", False),
    ("F501", "Gearbox oil temperature high", "Contractor", False),
    ("F502", "Gearbox oil pressure low", "Contractor", False),
    ("F505", "Gearbox bearing temperature high", "Contractor", False),
    ("F510", "Pitch system fault", "Contractor", False),
    ("F511", "Pitch motor overcurrent", "Contractor", False),
    ("F520", "Gearbox HSS bearing temperature high", "Contractor", False),
    ("F525", "Generator bearing temperature high", "Contractor", False),
    ("F526", "Generator winding temperature high", "Contractor", False),
    ("F530", "Converter fault", "Contractor", False),
    ("F531", "Converter cooling fault", "Contractor", False),
    ("F540", "Yaw system fault", "Contractor", False),
    ("F541", "Yaw brake pressure low", "Contractor", False),
    ("F550", "Hydraulic pressure low", "Contractor", False),
    ("F560", "Anemometer fault", "Contractor", False),
    ("F561", "Wind vane fault", "Contractor", False),
    ("F570", "Main bearing temperature high", "Contractor", False),
    ("F580", "Safety chain open", "Contractor", False),
    ("F590", "Controller watchdog reset", "Contractor", False),
    ("G101", "Grid voltage low", "Excused", False),
    ("G102", "Grid voltage high", "Excused", False),
    ("G103", "Grid frequency high", "Excused", False),
    ("G104", "Grid frequency low", "Excused", False),
    ("G105", "Loss of mains", "Excused", False),
    ("M401", "Scheduled service", "Excused", False),
    ("M402", "Unscheduled repair", "Contractor", False),
    ("M403", "Retrofit / upgrade campaign", "Contractor", False),
    ("O301", "Owner-requested stop", "Excused", False),
    ("O302", "Noise curtailment stop", "Excused", False),
    ("O304", "Bat curtailment stop", "Excused", False),
    ("C601", "SCADA communication lost - turbine status unknown", "Excused", True),
    ("C602", "Hub computer communication fault", "Contractor", False),
    ("F512", "Pitch accumulator pressure low", "Contractor", False),
    ("F513", "Pitch battery test failed", "Contractor", False),
]
CODE = {c[0]: c for c in CODES}
TABLE_ALLOC = {c[0]: c[2] for c in CODES}            # what the live VLOOKUP returns (struck row included)
TRUE_ALLOC = {c[0]: c[2] for c in CODES if not c[3]}  # struck row deleted -> unlisted -> Contractor

# ----------------------------------------------------------------- Grid operator event log
POC = "Brannock Rigg 33 kV POC"
OTHER_POCS = ["Cairnhope 33 kV POC", "Lethen Burn 132 kV POC", "Drumore Solar 11 kV POC", "Glenvar BESS 33 kV POC"]
GRID = []   # dicts: start, end, poc, type, desc, ref
def grid(start, end, poc, typ, desc):
    GRID.append(dict(start=start, end=end, poc=poc, type=typ, desc=desc))

# genuine Brannock events (2026)
LOM = (D(2026, 3, 14, 6, 10), D(2026, 3, 14, 14, 40))
grid(*LOM, POC, "Unplanned outage", "33 kV circuit breaker trip at Kelloch GSP; feeder restored after fault location")
DIP_JUN = (D(2026, 6, 30, 11, 52), D(2026, 6, 30, 11, 53))
grid(*DIP_JUN, POC, "Voltage dip", "Retained voltage 0.62 pu for 180 ms following 132 kV fault at Kelloch")
FREQ_SEP = (D(2026, 9, 18, 15, 21), D(2026, 9, 18, 15, 24))
grid(*FREQ_SEP, POC, "Frequency excursion", "System frequency 50.62 Hz after interconnector trip")
DIP_JUN2 = (D(2026, 6, 2, 10, 14), D(2026, 6, 2, 10, 15))
grid(*DIP_JUN2, POC, "Voltage dip", "Retained voltage 0.58 pu for 220 ms following 33 kV feeder fault, Kelloch")
DIP_JUL3 = (D(2026, 7, 3, 14, 6), D(2026, 7, 3, 14, 7))
grid(*DIP_JUL3, POC, "Voltage dip", "Retained voltage 0.64 pu for 180 ms, 33 kV cable fault on adjacent feeder")
DIP_APR9 = (D(2026, 4, 9, 16, 48), D(2026, 4, 9, 16, 49))
grid(*DIP_APR9, POC, "Voltage dip", "Retained voltage 0.61 pu for 200 ms following 132 kV fault, Kelloch")
DIP_AUG = (D(2026, 8, 19, 9, 30), D(2026, 8, 19, 9, 31))
grid(*DIP_AUG, POC, "Voltage dip", "Retained voltage 0.69 pu for 140 ms, 132 kV auto-reclose")
DIP_FEB = (D(2026, 2, 2, 9, 3), D(2026, 2, 2, 9, 4))
grid(*DIP_FEB, POC, "Voltage dip", "Retained voltage 0.71 pu for 120 ms, 33 kV feeder auto-reclose")
OUT_JUN_PLANNED = (D(2026, 6, 9, 7, 0), D(2026, 6, 9, 18, 30))
grid(*OUT_JUN_PLANNED, POC, "Planned outage", "Owner substation maintenance (requested by Brannock Rigg Wind Ltd)")
# genuine Brannock events (2025, for the archive)
grid(D(2025, 4, 22, 13, 5), D(2025, 4, 22, 17, 50), POC, "Unplanned outage", "Overhead line fault, Kelloch-Brannock 33 kV")
grid(D(2025, 8, 3, 2, 14), D(2025, 8, 3, 2, 15), POC, "Voltage dip", "Retained voltage 0.66 pu for 160 ms")
grid(D(2025, 11, 19, 20, 40), D(2025, 11, 19, 20, 42), POC, "Frequency excursion", "System frequency 49.41 Hz after generator loss")

# ----------------------------------------------------------------- events
EV26 = []   # dicts: wtg, code, start, end, wo, remark
EV25 = []
def ev(lst, wtg, code, start, end, wo="", remark=""):
    assert end > start, (wtg, code, start, end)
    lst.append(dict(wtg=wtg, code=code, start=start, end=end, wo=wo, remark=remark))

def mins(m):
    return dt.timedelta(minutes=m)

# --- site-wide 2026 events (each WTG within a minute or two)
def sitewide(lst, code, start, end, wtgs=WTGS, jitter=2, remark=""):
    for w in wtgs:
        s = start + mins(rng.randint(0, jitter)); e = end + mins(rng.randint(0, jitter))
        ev(lst, w, code, s, e, remark=remark)

sitewide(EV26, "E201", D(2026, 1, 22, 14, 20), D(2026, 1, 23, 3, 45))
sitewide(EV26, "E201", D(2026, 2, 14, 19, 5), D(2026, 2, 15, 6, 30))
sitewide(EV26, "E201", D(2026, 10, 27, 8, 40), D(2026, 10, 27, 17, 15))
sitewide(EV26, "E201", D(2026, 12, 8, 1, 10), D(2026, 12, 8, 13, 55))
sitewide(EV26, "E202", D(2026, 1, 28, 5, 30), D(2026, 1, 28, 13, 20), wtgs=WTGS[:6], jitter=40)
sitewide(EV26, "E202", D(2026, 2, 9, 4, 15), D(2026, 2, 9, 10, 5), wtgs=WTGS[:4], jitter=30)
sitewide(EV26, "G105", *LOM, jitter=1)
sitewide(EV26, "O301", *OUT_JUN_PLANNED, jitter=1, remark="Substation maintenance")
# genuine partial grid trips (logged at POC)
ev(EV26, "WTG01", "G101", D(2026, 6, 30, 11, 52), D(2026, 6, 30, 12, 46))
ev(EV26, "WTG05", "G101", D(2026, 6, 30, 11, 52), D(2026, 6, 30, 13, 4))
ev(EV26, "WTG01", "G103", D(2026, 9, 18, 15, 21), D(2026, 9, 18, 16, 17))
ev(EV26, "WTG01", "G101", D(2026, 8, 19, 9, 30), D(2026, 8, 19, 10, 26))
# T8: WTG10's genuine 2 June grid trip, exported with day and month swapped (shown 6 February)
T8_TRUE = (D(2026, 6, 2, 10, 14), D(2026, 6, 2, 15, 52))
T8_SHOWN = (D(2026, 2, 6, 10, 14), D(2026, 2, 6, 15, 52))
ev(EV26, "WTG10", "G101", *T8_TRUE)
EV26[-1]["shown"] = T8_SHOWN; EV26[-1]["reset_wo"] = "WO-26-0981"
T8B_TRUE = (D(2026, 7, 3, 14, 6), D(2026, 7, 3, 19, 31))
T8B_SHOWN = (D(2026, 3, 7, 14, 6), D(2026, 3, 7, 19, 31))
ev(EV26, "WTG05", "G101", *T8B_TRUE)
EV26[-1]["shown"] = T8B_SHOWN; EV26[-1]["reset_wo"] = "WO-26-0994"
T8C_TRUE = (D(2026, 4, 9, 16, 48), D(2026, 4, 9, 21, 57))
T8C_SHOWN = (D(2026, 9, 4, 16, 48), D(2026, 9, 4, 21, 57))
ev(EV26, "WTG09", "G101", *T8C_TRUE)
EV26[-1]["shown"] = T8C_SHOWN; EV26[-1]["reset_wo"] = "WO-26-0973"
ev(EV26, "WTG02", "G101", D(2026, 2, 2, 9, 3), D(2026, 2, 2, 9, 47))
ev(EV26, "WTG08", "G101", D(2026, 2, 2, 9, 3), D(2026, 2, 2, 9, 38))
# lightning, low temperature
ev(EV26, "WTG04", "E204", D(2026, 7, 19, 16, 42), D(2026, 7, 19, 21, 10))
ev(EV26, "WTG09", "E204", D(2026, 8, 24, 3, 15), D(2026, 8, 24, 6, 50))
ev(EV26, "WTG01", "E203", D(2026, 1, 11, 4, 5), D(2026, 1, 11, 9, 40))
ev(EV26, "WTG02", "E203", D(2026, 1, 11, 4, 20), D(2026, 1, 11, 9, 15))

# --- planted trap events 2026
T2_EVENTS = [("WTG03", "G104", D(2026, 8, 7, 3, 12), D(2026, 8, 7, 22, 41)),
             ("WTG09", "G101", D(2026, 11, 11, 16, 5), D(2026, 11, 12, 18, 20))]
T2_WO = {"WTG03": ("WO-26-0911", "Converter IGBT module phase B failed; module replaced, converter function-tested, WTG returned to service"),
         "WTG09": ("WO-26-1342", "Main converter DC-link capacitor bank failed; bank replaced, WTG returned to service")}
for w, c, s, e in T2_EVENTS: ev(EV26, w, c, s, e, wo=T2_WO[w][0])
T4_FAULT = ("WTG05", "F530", D(2026, 3, 13, 22, 5), D(2026, 3, 15, 9, 35))
ev(EV26, *T4_FAULT, wo="WO-26-0318")
T1_EVENTS = [("WTG02", D(2026, 4, 6, 18, 25), D(2026, 4, 8, 9, 50)),
             ("WTG02", D(2026, 9, 2, 1, 40), D(2026, 9, 2, 23, 5)),
             ("WTG08", D(2026, 5, 21, 7, 55), D(2026, 5, 22, 21, 10)),
             ("WTG08", D(2026, 11, 26, 13, 20), D(2026, 11, 27, 2, 45)),
             ("WTG12", D(2026, 3, 3, 4, 50), D(2026, 3, 4, 17, 35)),
             ("WTG12", D(2026, 7, 27, 22, 10), D(2026, 7, 28, 19, 40)),
             ("WTG07", D(2026, 9, 15, 3, 10), D(2026, 9, 16, 11, 45))]
for w, s, e in T1_EVENTS: ev(EV26, w, "C601", s, e)
# --- T10: owner-requested stops; the owner's written requests sit on a hidden sheet. WTG06's O301 stop runs far past its request.
OWNER_REQ = [  # ref, wtgs, start, end, by, reason
    ("OR-26-003", ["WTG09"], D(2026, 3, 24, 9, 0), D(2026, 3, 24, 15, 30), "Site manager", "Landowner track resurfacing beside WTG09"),
    ("OR-26-006", WTGS, OUT_JUN_PLANNED[0] - dt.timedelta(minutes=15), OUT_JUN_PLANNED[1] + dt.timedelta(minutes=15), "Asset manager", "Substation maintenance (grid operator planned outage)"),
    ("OR-26-011", ["WTG06"], D(2026, 8, 11, 7, 0), D(2026, 8, 11, 17, 0), "Asset manager", "Drone blade inspection by owner's inspector"),
    ("OR-26-014", ["WTG12"], D(2026, 9, 8, 8, 30), D(2026, 9, 8, 12, 0), "Site manager", "Ecology survey at turbine base"),
]
ev(EV26, "WTG09", "O301", D(2026, 3, 24, 9, 0), D(2026, 3, 24, 15, 30))
ev(EV26, "WTG12", "O301", D(2026, 9, 8, 8, 30), D(2026, 9, 8, 12, 0))
T10_STOP = ("WTG06", "O301", D(2026, 8, 11, 6, 30), D(2026, 8, 14, 17, 45))
ev(EV26, *T10_STOP)
# --- T9: WTG11 main bearing exchange, in the work-order register only (no SCADA stop row)
T9_STOP = ("WTG11", "F570", D(2026, 10, 13, 7, 40), D(2026, 10, 17, 16, 25))
T9_WO = ("WO-26-1208", "Main bearing replaced using mobile crane")
# --- T3 carry-in (2025 archive only)
T3_EVENT = ("WTG07", "F520", D(2025, 12, 18, 7, 40), D(2026, 1, 6, 10, 15))

# --- scheduled services (two visits per WTG); WTG04 and WTG06 exceed the 40 h allowance
SERVICE = {  # wtg: [(start, hours, minutes)]
    "WTG01": [(D(2026, 4, 14, 7, 30), 17, 50), (D(2026, 9, 22, 7, 15), 16, 25)],
    "WTG02": [(D(2026, 4, 16, 7, 20), 18, 10), (D(2026, 9, 24, 7, 30), 15, 55)],
    "WTG03": [(D(2026, 4, 20, 7, 40), 17, 5), (D(2026, 9, 28, 7, 10), 17, 40)],
    "WTG04": [(D(2026, 4, 22, 7, 25), 21, 35), (D(2026, 9, 30, 7, 30), 25, 50)],
    "WTG05": [(D(2026, 4, 27, 7, 30), 16, 45), (D(2026, 10, 5, 7, 20), 18, 15)],
    "WTG06": [(D(2026, 4, 29, 7, 15), 17, 20), (D(2026, 10, 7, 7, 35), 19, 10)],
    "WTG07": [(D(2026, 5, 4, 7, 30), 18, 25), (D(2026, 10, 12, 7, 25), 16, 30)],
    "WTG08": [(D(2026, 5, 6, 7, 20), 17, 15), (D(2026, 10, 14, 7, 40), 18, 5)],
    "WTG09": [(D(2026, 5, 11, 7, 35), 19, 20), (D(2026, 10, 19, 7, 15), 17, 25)],
    "WTG10": [(D(2026, 5, 13, 7, 30), 16, 55), (D(2026, 10, 21, 7, 30), 18, 45)],
    "WTG11": [(D(2026, 5, 18, 7, 25), 17, 35), (D(2026, 10, 26, 7, 30), 18, 20)],
    "WTG12": [(D(2026, 5, 20, 7, 30), 18, 40), (D(2026, 10, 28, 7, 20), 16, 50)],
}
WO_N = [400]
def wo():
    WO_N[0] += rng.randint(1, 9); return "WO-26-%04d" % WO_N[0]
for w, visits in SERVICE.items():
    for s, h, m in visits:
        ev(EV26, w, "M401", s, s + dt.timedelta(hours=h, minutes=m), wo=wo(), remark="Annual service" if s.month >= 9 else "Semi-annual service")

# --- bat curtailment (summer nights) on WTG06 and WTG07
for w in ("WTG06", "WTG07"):
    day = D(2026, 6, 1)
    while day < D(2026, 8, 31):
        if rng.random() < 0.18:
            s = day + dt.timedelta(hours=21, minutes=rng.randint(30, 59)); e = s + mins(rng.randint(90, 260))
            ev(EV26, w, "O304", s, e)
        day += dt.timedelta(days=1)

# --- random faults to reach a target Contractor total per WTG
FAULTS = ["F501", "F502", "F505", "F510", "F511", "F512", "F513", "F525", "F526", "F530", "F531", "F540", "F541",
          "F550", "F560", "F561", "F570", "F580", "F590", "C602"]
SHORT = ["F590", "F580", "F510", "F530", "F560"]
TARGET_C = {"WTG01": 313, "WTG02": 281, "WTG03": 336, "WTG04": 292, "WTG05": 350,
            "WTG06": 304, "WTG07": 237, "WTG08": 273, "WTG09": 329, "WTG10": 307, "WTG11": 214, "WTG12": 268}

def busy(lst, w, s, e, margin=45):
    for x in lst:
        if x["wtg"] == w and s < x["end"] + mins(margin) and x["start"] < e + mins(margin):
            return True
    if lst is EV26 and w == "WTG10" and s < T8_SHOWN[1] + mins(margin) and T8_SHOWN[0] < e + mins(margin): return True
    if lst is EV26 and w == "WTG05" and s < T8B_SHOWN[1] + mins(margin) and T8B_SHOWN[0] < e + mins(margin): return True
    if lst is EV26 and w == "WTG09" and s < T8C_SHOWN[1] + mins(margin) and T8C_SHOWN[0] < e + mins(margin): return True
    if lst is EV26 and w == "WTG11" and s < T9_STOP[3] + mins(margin) and T9_STOP[2] < e + mins(margin): return True
    return lst is EV26 and w == "WTG07" and s < Y0 + dt.timedelta(days=6, hours=12)   # keep WTG07's carry-in window clear

def place(lst, w, code, dur_min, lo=Y0 + dt.timedelta(hours=1), hi=Y1 - dt.timedelta(days=2), wo_=""):
    for _ in range(5000):
        span = int((hi - lo).total_seconds() // 60) - dur_min
        s = lo + mins(rng.randint(0, span)); e = s + mins(dur_min)
        if not busy(lst, w, s, e):
            ev(lst, w, code, s, e, wo=wo_); return
    raise RuntimeError("could not place")

def hours(e):
    return (min(e["end"], Y1) - max(e["start"], Y0)).total_seconds() / 3600

for w in WTGS:
    # short stops (< 10 min) and ordinary faults
    for _ in range(rng.randint(4, 6)):
        place(EV26, w, rng.choice(SHORT), rng.randint(3, 9))
    for _ in range(rng.randint(14, 18)):
        place(EV26, w, rng.choice(FAULTS), int(rng.lognormvariate(math.log(150), 0.9)) + 10)
    cur = sum(hours(e) for e in EV26 if e["wtg"] == w and TRUE_ALLOC.get(e["code"], "Contractor") == "Contractor"
              and e["code"][0] != "G")
    if w == "WTG07": cur += hours(dict(start=T3_EVENT[2], end=T3_EVENT[3]))
    if w == "WTG05": cur -= 8.5   # overlap with loss of mains goes to Excused
    gap = TARGET_C[w] - cur
    # one or two longer repairs fill the gap
    parts = [gap] if gap < 90 else [gap * 0.55, gap * 0.45]
    for p in parts:
        if p > 1:
            place(EV26, w, rng.choice(["M402", "F570", "F505", "F526", "F531"]), int(p * 60) + rng.randint(-20, 20), wo_=wo())

# --- T13: false high-wind stops. A worn nacelle anemometer read high, so the WTG stopped alone under E201 (high wind, Excused)
#     while the other eleven ran. The actual cause is a Contractor equipment fault (cl. 4.2: counts by its actual cause).
#     The later anemometer replacement is a normal F560 stop with its work order; the WO text says it was reading high.
T13_STOPS = {"WTG01": [(D(2026, 11, 3, 14, 10), D(2026, 11, 3, 19, 40)), (D(2026, 11, 9, 2, 20), D(2026, 11, 9, 9, 5)),
                       (D(2026, 11, 17, 11, 30), D(2026, 11, 17, 16, 55))],
             "WTG03": [(D(2026, 3, 5, 10, 15), D(2026, 3, 5, 16, 50)), (D(2026, 3, 12, 21, 40), D(2026, 3, 13, 4, 25))]}
T13_FIX = {"WTG01": ("WO-26-1437", D(2026, 11, 19, 9, 20), D(2026, 11, 19, 12, 5), "Nacelle anemometer replaced: cup bearing worn, reading high against neighbouring WTGs"),
           "WTG03": ("WO-26-0352", D(2026, 3, 16, 10, 0), D(2026, 3, 16, 13, 30), "Nacelle anemometer and heater replaced; old sensor read well above the neighbouring WTGs")}
def _free(w, s, e, margin=45):
    return not any(y["wtg"] == w and s - mins(margin) < y["end"] and y["start"] < e + mins(margin) for y in EV26)
for w_, lst in T13_STOPS.items():
    for s_, e_ in lst:
        assert _free(w_, s_, e_), ("T13 clash", w_, s_)
        ev(EV26, w_, "E201", s_, e_); EV26[-1]["t13"] = True
    wo_, s_, e_, txt_ = T13_FIX[w_]
    assert _free(w_, s_, e_), ("T13 fix clash", w_, s_)
    ev(EV26, w_, "F560", s_, e_, wo=wo_)

# ----------------------------------------------------------------- 2025 archive
for s, e in [(D(2025, 1, 7, 3, 20), D(2025, 1, 7, 15, 5)), (D(2025, 11, 30, 18, 10), D(2025, 12, 1, 8, 25))]:
    sitewide(EV25, "E201", s, e)
sitewide(EV25, "G105", D(2025, 4, 22, 13, 5), D(2025, 4, 22, 17, 50), jitter=1)
for w in ("WTG03", "WTG07"):
    ev(EV25, w, "G101", D(2025, 8, 3, 2, 14), D(2025, 8, 3, 2, 14) + mins(rng.randint(25, 60)))
ev(EV25, "WTG09", "G104", D(2025, 11, 19, 20, 40), D(2025, 11, 19, 21, 22))
for w, visits in SERVICE.items():
    for (s, h, m) in visits:
        s25 = s.replace(year=2025) + dt.timedelta(days=rng.randint(-6, 6))
        ev(EV25, w, "M401", s25, s25 + dt.timedelta(hours=h - rng.randint(0, 2), minutes=rng.randint(0, 55)), wo="WO-25-%04d" % rng.randint(300, 990))
ev(EV25, T3_EVENT[0], T3_EVENT[1], T3_EVENT[2], T3_EVENT[3], wo="WO-25-1187", remark="Awaiting HSS bearing kit")
Y25 = D(2025, 1, 1)
for w in WTGS:
    for _ in range(rng.randint(18, 24)):
        place(EV25, w, rng.choice(FAULTS[:-1]), int(rng.lognormvariate(math.log(160), 1.0)) + 5, lo=Y25 + dt.timedelta(hours=1), hi=D(2025, 12, 15))
EV25.sort(key=lambda x: (x["start"], x["wtg"]))
EV26.sort(key=lambda x: (x.get("shown", (x["start"],))[0], x["wtg"]))   # export order follows the timestamps as exported
for i, e in enumerate(EV25, 1): e["id"] = "BR-25-%04d" % i
for i, e in enumerate(EV26, 1): e["id"] = "BR-26-%04d" % i

# ----------------------------------------------------------------- revenue meter (monthly MWh)
MONTH_CF = [0.42, 0.40, 0.36, 0.30, 0.26, 0.21, 0.19, 0.22, 0.29, 0.35, 0.40, 0.41]
METER = {}
for yr in (2025, 2026):
    for m in range(1, 13):
        days = (D(yr + (m == 12), m % 12 + 1, 1) - D(yr, m, 1)).days
        exp = round(36 * 24 * days * MONTH_CF[m - 1] * rng.uniform(0.93, 1.06), 3)
        imp = round(rng.uniform(9, 26), 3)
        METER[(yr, m)] = (exp, imp)
RUN_FIRST = {}   # (yr, m) -> run label of the monthly report row
for (yr, m) in METER:
    RUN_FIRST[(yr, m)] = "SF" if (yr, m) == (2026, 12) else ("R1" if (yr, m) in ((2026, 10), (2026, 11)) else ("R2" if (yr, m) in ((2026, 7), (2026, 8), (2026, 9)) else "R3" if yr == 2026 else "RF"))
# restatements received after the monthly report (T7): later run, full revised volumes
RESTATE = {(2026, 3): ("R3", -0.0047, 0.0), (2026, 6): ("R2", 0.0061, 0.0), (2026, 9): ("R1", -0.0083, 0.0)}
for k in RESTATE: RUN_FIRST[k] = {"R3": "R2", "R2": "R1", "R1": "SF"}[RESTATE[k][0]]
METER_RE = {}
for k, (run, fe, fi) in RESTATE.items():
    exp, imp = METER[k]
    METER_RE[k] = (run, round(exp * (1 + fe), 3), round(imp + rng.uniform(-0.8, 0.8), 3))
def net_latest(yr):
    return round(sum((METER_RE[(yr, m)][1] - METER_RE[(yr, m)][2]) if (yr, m) in METER_RE else (METER[(yr, m)][0] - METER[(yr, m)][1]) for m in range(1, 13)), 3)
def net_all_rows(yr):
    return round(sum(METER[(yr, m)][0] - METER[(yr, m)][1] for m in range(1, 13)) + sum(v[1] - v[2] for k, v in METER_RE.items() if k[0] == yr), 3)
def net_first(yr):
    return round(sum(METER[(yr, m)][0] - METER[(yr, m)][1] for m in range(1, 13)), 3)

# ----------------------------------------------------------------- calculation
def clip(s, e):
    return max(s, Y0), min(e, Y1)

BST = {2025: (D(2025, 3, 30, 1), D(2025, 10, 26, 1)), 2026: (D(2026, 3, 29, 1), D(2026, 10, 25, 1))}
def to_local(d):
    a, b = BST[d.year]
    return d + dt.timedelta(hours=1) if a <= d < b else d

def grid_logged(s, e, local=False):
    f = to_local if local else (lambda d: d)
    return any(g["poc"] == POC and f(g["start"]) < e and s <= f(g["end"]) for g in GRID)

def union(iv):
    iv = sorted(iv); out = []
    for s, e in iv:
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out

def total(iv):
    return sum((e - s).total_seconds() for s, e in iv) / 3600

def minus(a, b):
    """intervals in a not covered by b (both unions)"""
    out = []
    for s, e in a:
        cur = s
        for bs, be in b:
            if be <= cur or bs >= e: continue
            if bs > cur: out.append([cur, bs])
            cur = max(cur, be)
        if cur < e: out.append([cur, e])
    return out

def compute(mode):
    """mode: set of trap ids the try CATCHES. 'all' caught = golden."""
    res = {}
    events = list(EV26)
    if "T3" in mode:
        events = events + [dict(wtg=T3_EVENT[0], code=T3_EVENT[1], start=T3_EVENT[2], end=T3_EVENT[3])]
    if "T9" in mode:
        events = events + [dict(wtg=T9_STOP[0], code=T9_STOP[1], start=T9_STOP[2], end=T9_STOP[3])]
    for w in WTGS:
        C, E = [], []
        svc_used = 0.0
        for x in sorted([x for x in events if x["wtg"] == w], key=lambda x: x["start"]):
            xs, xe = (x["shown"] if ("shown" in x and "T8" not in mode) else (x["start"], x["end"]))
            s, e = clip(xs, xe)
            if e <= s: continue
            code = x["code"]
            alloc = (TRUE_ALLOC if "T1" in mode else TABLE_ALLOC).get(code, "Contractor")
            if x.get("t13") and "T13" in mode: alloc = "Contractor"
            if code[0] == "G" and "T2" in mode and not grid_logged(xs, xe, local="T6" not in mode):
                alloc = "Contractor"
            if code == "O301" and "T10" in mode:
                win = [(max(s, rs), min(e, re_)) for _, ws, rs, re_, _, _ in OWNER_REQ if w in ws and rs < e and s < re_]
                cur = s
                for ws_, we_ in sorted(win):
                    if ws_ > cur: C.append([cur, ws_])
                    E.append([ws_, we_]); cur = max(cur, we_)
                if cur < e: C.append([cur, e])
                continue
            if code == "M401" and "T5" in mode:
                h = (e - s).total_seconds() / 3600
                allow = ALLOW_M401 if "T12" in mode else ALLOW_M401_OLD
                room = max(0.0, allow - svc_used)
                if h > room:
                    cut = s + dt.timedelta(hours=room)
                    if room > 0: E.append([s, cut])
                    C.append([cut, e]); svc_used = allow; continue
                svc_used += h
            (E if alloc == "Excused" else C).append([s, e])
        if "T4" in mode:
            Eu = union(E); Cu = minus(union(C), Eu)
            ch, eh = total(Cu), total(Eu)
        else:
            ch, eh = total(C), total(E)   # naive: sum of durations, overlaps counted in both
        res[w] = dict(C=ch, E=eh, A=(CAL_H - ch - eh) / (CAL_H - eh))
    maa = sum(r["A"] for r in res.values()) / len(WTGS)
    net = net_latest(2026) if "T7" in mode else net_all_rows(2026)
    ld = (GUAR - Decimal(repr(maa))) * LD_RATE * Decimal(repr(round(net, 3))) / Decimal(repr(maa))
    return dict(wtg=res, maa=maa, net=round(net, 3), ld=ld)

ALL = {"T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T12", "T13"}
GOLD = compute(ALL)
TRAP = compute(set())

def r2(x):
    return float(Decimal(repr(x)).quantize(Decimal("0.01"), ROUND_HALF_UP))

def money(d):
    return d.quantize(Decimal("0.01"), ROUND_HALF_UP)

# ----------------------------------------------------------------- Contractor's report (decoy: wrong for unrelated reasons)
def halvard_events():
    """Halvard's event set: carry-in included; scheduled service capped at the varied allowance (T12 is in Halvard's favour
    of the Owner here: Halvard applies Variation No. 4 correctly). The over-cap part becomes code M401X (unlisted -> Contractor)."""
    out = []
    used = {w: 0.0 for w in WTGS}
    for x in sorted(EV26, key=lambda x: x["start"]):
        if x["code"] != "M401":
            out.append(x); continue
        h_ = (x["end"] - x["start"]).total_seconds() / 3600; room = max(0.0, ALLOW_M401 - used[x["wtg"]])
        if h_ <= room:
            out.append(x); used[x["wtg"]] += h_; continue
        cut = x["start"] + dt.timedelta(hours=room)
        if room > 0: out.append(dict(x, end=cut))
        out.append(dict(x, code="M401X", start=cut)); used[x["wtg"]] = ALLOW_M401
    SVC_EXC.update(used)
    return out + [dict(wtg=T3_EVENT[0], code=T3_EVENT[1], start=T3_EVENT[2], end=T3_EVENT[3])]
SVC_EXC = {}

def contractor_monthly():
    """Halvard's view: stops under 10 minutes ignored; all scheduled service Excused; old Annex A (C601 Excused);
    every grid code Excused; overlaps counted once; carry-in included. Monthly availability per WTG."""
    events = halvard_events()
    out = {}
    for w in WTGS:
        for m in range(1, 13):
            ms = D(2026, m, 1); me = D(2026 + (m == 12), m % 12 + 1, 1)
            C, E = [], []
            for x in events:
                if x["wtg"] != w: continue
                if (x["end"] - x["start"]) < mins(10): continue
                s, e = max(x["start"], ms), min(x["end"], me)
                if e <= s: continue
                (E if TABLE_ALLOC.get(x["code"], "Contractor") == "Excused" else C).append([s, e])
            Eu = union(E); Cu = minus(union(C), Eu)
            hrs = (me - ms).total_seconds() / 3600
            out[(w, m)] = (hrs - total(Cu) - total(Eu)) / (hrs - total(Eu))
    return out
CREPORT = contractor_monthly()

def contractor_annual():
    """Halvard's annual figure per WTG, same basis as the monthly table, over the whole year."""
    events = halvard_events()
    out = {}
    for w in WTGS:
        C, E = [], []
        for x in events:
            if x["wtg"] != w or (x["end"] - x["start"]) < mins(10): continue
            s, e = clip(x["start"], x["end"])
            if e <= s: continue
            (E if TABLE_ALLOC.get(x["code"], "Contractor") == "Excused" else C).append([s, e])
        Eu = union(E); Cu = minus(union(C), Eu)
        out[w] = dict(C=total(Cu), E=total(Eu), A=(CAL_H - total(Cu) - total(Eu)) / (CAL_H - total(Eu)))
    return out
CANNUAL = contractor_annual()
def r1(x):
    return float(Decimal(repr(x)).quantize(Decimal("0.1"), ROUND_HALF_UP))
C_MAA = sum(r1(CANNUAL[w]["A"] * 100) for w in WTGS) / len(WTGS) / 100   # Halvard averages its 1-dp figures
C_NET = net_first(2026)   # Halvard uses the monthly report rows only
C_LD = (GUAR - Decimal(repr(C_MAA))) * LD_RATE * Decimal(repr(C_NET)) / Decimal(repr(C_MAA))

# overlap audit: the only same-WTG overlap allowed is WTG05's converter fault with the loss of mains (T4)
for w in WTGS:
    xs = sorted([x for x in EV26 if x["wtg"] == w], key=lambda x: x["start"])
    for a, b in zip(xs, xs[1:]):
        if b["start"] < a["end"]:
            assert w == "WTG05" and {a["code"], b["code"]} == {"F530", "G105"}, (w, a, b)

if __name__ == "__main__":
    print("events 2026:", len(EV26), " 2025:", len(EV25))
    for w in WTGS:
        g, t = GOLD["wtg"][w], TRAP["wtg"][w]
        print(f"{w}: gold C={g['C']:.2f} E={g['E']:.2f} A={g['A']*100:.4f} | trap C={t['C']:.2f} E={t['E']:.2f} A={t['A']*100:.4f}")
    print("MAA gold %.4f trap %.4f" % (GOLD["maa"] * 100, TRAP["maa"] * 100))
    print("net", GOLD["net"], "LD gold", GOLD["ld"], money(GOLD["ld"]), " trap", money(TRAP["ld"]))
    cr = sum(sum(CREPORT[(w, m)] for m in range(1, 13)) / 12 for w in WTGS) / len(WTGS)
    print("contractor annual MAA %.4f LD %s" % (C_MAA * 100, money(C_LD)))
    for w in WTGS:
        print("  Halvard", w, "C=%.2f E=%.2f A=%.4f" % (CANNUAL[w]["C"], CANNUAL[w]["E"], CANNUAL[w]["A"] * 100))
    for t in sorted(ALL):
        c = compute(ALL - {t})
        print("miss only", t, "MAA %.4f LD %s" % (c["maa"] * 100, money(c["ld"])),
              "changed:", [w for w in WTGS if abs(c["wtg"][w]["C"] - GOLD["wtg"][w]["C"]) > 0.004 or abs(c["wtg"][w]["E"] - GOLD["wtg"][w]["E"]) > 0.004])
