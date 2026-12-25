"""Harrowfield & Tensbury ICB - validation of Wexcombe Hospitals NHS FT's elective excess bed day (EBD) charges,
September 2026 discharges (month 6). Single source of truth: workbook data, golden answer, naive (trap-test) answer.

Contract notes (2026/27 NHS Standard Contract, Schedule 3 / local terms, transcribed):
  5.1 EBDs payable only for patients registered with a GP practice in Harrowfield & Tensbury ICB (Practices tab)
  5.2 length of stay (LoS) = changes of calendar day between admission and discharge, less days in adult critical
      care (Critical care tab)
  5.3 excess bed days = LoS - trim point, not below zero; trim point = elective trim point (Tariff tab), floor 5 days
  5.4 EBD price = elective EBD unit price on the Tariff tab (trust MFF already applied)
  5.5 [STRUCK THROUGH - withdrawn by CV-07 from 1 Sep 2026] LV-2025-02: HN-chapter EBDs paid at 115% of the price
  5.6 agreed outcomes of the monthly data challenge process apply to the invoice for the month concerned
Traps:
  T1 strike   - 5.5 struck through; trust still bills HN at 115% via the Tariff tab factor; Aug challenge accepted it
  T2 picture  - signed data-challenge outcome (MFFD dates) for 3 spells, pasted as an uncaptioned picture
  T3 floor    - Tariff tab holds trim points of 3 and 4 days; the trust's VLOOKUP uses them raw
  T4 crit care- the trust's LoS does not deduct critical care days for 3 spells
  T5 practice - 2 spells for patients registered with practices in North Avonmere ICB (Practices tab)
"""
import random, datetime as dt

R = random.Random(26092)
D = lambda y, m, d: dt.date(y, m, d)
SEP_A, SEP_B = D(2026, 9, 1), D(2026, 9, 30)
FLOOR, HN_FACTOR = 5, 1.15

# ---------------- tariff (elective trim point, EBD unit price incl. MFF) ----------------
# HRG, description, elective trim, EBD price
TARIFF = [
 ("CA97Z", "Minor Skin Procedures, 19 years and over", 5, 251),
 ("EA14Z", "Coronary Bypass", 11, 405),
 ("EA36A", "Standard Cardiac Catheterisation, with CC Score 4+", 5, 298),
 ("EY42B", "Complex Cardiac Ablation, with CC Score 0-2", 3, 386),
 ("FF31B", "Major Large Intestine Procedures, 19 years and over, with CC Score 2-4", 16, 296),
 ("FF32C", "Very Major Large Intestine Procedures, with CC Score 0-1", 12, 309),
 ("FE12A", "Laparoscopic Cholecystectomy, with CC Score 3+", 4, 279),
 ("GA10G", "Endoscopic or Intermediate Hernia Procedures, 19 years and over", 2, 266),
 ("HC04B", "Extradural Spine Major 2, with CC Score 2+", 8, 335),
 ("HC05C", "Extradural Spine Intermediate, with CC Score 0-1", 4, 311),
 ("HN12A", "Very Major Hip Procedures for Non-Trauma, with CC Score 9+", 13, 318),
 ("HN13B", "Major Hip Procedures for Non-Trauma, with CC Score 4-5", 7, 296),
 ("HN14C", "Intermediate Hip Procedures for Non-Trauma, with CC Score 0-1", 4, 288),
 ("HN22B", "Very Major Knee Procedures for Non-Trauma, with CC Score 4-6", 9, 302),
 ("HN23C", "Major Knee Procedures for Non-Trauma, with CC Score 0-1", 5, 281),
 ("HN24C", "Intermediate Knee Procedures for Non-Trauma, with CC Score 0-1", 6, 274),
 ("HN33A", "Major Foot Procedures for Non-Trauma, with CC Score 2+", 3, 268),
 ("HN52B", "Major Hand Procedures for Non-Trauma, with CC Score 0-2", 2, 259),
 ("JA07B", "Major Breast Procedures, with CC Score 2+", 4, 263),
 ("LB40C", "Major Open Prostate or Bladder Neck Procedures, with CC Score 0-2", 3, 271),
 ("LB65D", "Major Endoscopic Kidney or Ureter Procedures, with CC Score 0-1", 3, 255),
 ("MA07E", "Major Open Upper Genital Tract Procedures, with CC Score 0-2", 5, 249),
 ("MA08B", "Major Open Lower Genital Tract Procedures, with CC Score 3+", 6, 262),
 ("YQ22B", "Aortic Procedures, with CC Score 3+", 10, 388),
]
TAR = {t[0]: dict(desc=t[1], trim=t[2], price=t[3]) for t in TARIFF}
def eff_trim(h): return max(TAR[h]["trim"], FLOOR)

# ---------------- practices ----------------
OUR, OTHER = "Harrowfield & Tensbury ICB", "North Avonmere ICB"
PLACES = ["Wexcombe", "Harrowfield", "Tensbury", "Ashby Moor", "Kelling", "Stour Vale", "Brimley", "Cotterton",
          "Fenwick", "Hollins", "Marlow Green", "Oakden", "Pennick", "Radley", "Sallow", "Thorncombe"]
KINDS = ["Medical Centre", "Surgery", "Health Centre", "Family Practice", "Medical Practice"]
PRACTICES = []
used = set()
for i in range(46):
    while True:
        name = f"{R.choice(PLACES)} {R.choice(KINDS)}"
        if name not in used: used.add(name); break
    icb = OUR if i < 34 else OTHER
    code = ("J8" if icb == OUR else "K3") + f"{R.randint(1000, 9999)}"
    PRACTICES.append(dict(code=code, name=name, icb=icb, pcn=f"PCN {chr(65 + i % 9)}"))
OURP = [p["code"] for p in PRACTICES if p["icb"] == OUR]
OTHP = [p["code"] for p in PRACTICES if p["icb"] == OTHER]

# ---------------- charged spells (the designed ones) ----------------
# hrg, LoS as billed (discharge - admission), cc days, mffd day offset (LoS to MFFD), other-ICB practice
CHARGED = [
 ("HN12A", 17, 0, None, False), ("HN12A", 19, 2, None, False), ("HN12A", 15, 0, None, False),
 ("HN13B", 10, 0, None, False), ("HN13B", 11, 2, None, False),
 ("HN14C", 5, 0, None, False), ("HN14C", 8, 0, None, False), ("HN14C", 7, 0, None, False),
 ("HN22B", 14, 0, None, False), ("HN22B", 16, 0, 11, False), ("HN22B", 12, 0, None, False),
 ("HN24C", 9, 0, None, False), ("HN24C", 10, 0, None, True), ("HN24C", 8, 0, None, False),
 ("HC04B", 12, 0, None, False), ("HC04B", 10, 0, None, False),
 ("FF31B", 22, 4, None, False), ("FF31B", 25, 0, 18, False), ("FF31B", 19, 0, None, False),
 ("LB40C", 4, 0, None, False), ("LB40C", 6, 0, None, False), ("LB40C", 10, 0, None, False),
 ("MA08B", 10, 0, 7, False), ("MA08B", 8, 0, None, False),
 ("EA14Z", 15, 0, None, True), ("EA14Z", 13, 0, None, False), ("EA14Z", 14, 0, None, False),
]
HRGS = []  # charged HRGs in schedule order (first appearance)
for c in CHARGED:
    if c[0] not in HRGS: HRGS.append(c[0])
HN = [h for h in HRGS if h.startswith("HN")]

SPECIALTY = {"HN": ("110", "Trauma & Orthopaedics"), "HC": ("108", "Spinal Surgery"), "FF": ("104", "Colorectal Surgery"),
             "FE": ("100", "General Surgery"), "GA": ("100", "General Surgery"), "LB": ("101", "Urology"),
             "MA": ("502", "Gynaecology"), "EA": ("172", "Cardiac Surgery"), "EY": ("320", "Cardiology"),
             "YQ": ("107", "Vascular Surgery"), "JA": ("103", "Breast Surgery"), "CA": ("160", "Plastic Surgery")}
def spec(h): return SPECIALTY[h[:2]]

SURN = ["Ahmed", "Barker", "Clarke", "Davies", "Evans", "Foster", "Green", "Hughes", "Iqbal", "Jones", "Khan", "Lewis",
        "Morgan", "Nash", "Owen", "Patel", "Quinn", "Reid", "Shaw", "Taylor", "Usman", "Vaughan", "Walsh", "Young"]

def nhs_no():
    while True:
        d = [R.randint(0, 9) for _ in range(9)]
        s = sum(x * (10 - i) for i, x in enumerate(d)); c = 11 - s % 11
        if c == 11: c = 0
        if c != 10:
            n = "".join(map(str, d + [c])); return f"{n[:3]} {n[3:6]} {n[6:]}"

SPELLS = []
def mk_spell(hrg, los, cc=0, mffd=None, other=False, method="11"):
    disch = SEP_A + dt.timedelta(days=R.randint(0, 29))
    adm = disch - dt.timedelta(days=los)
    s = dict(hrg=hrg, los=los, cc=cc, mffd_off=mffd, other=other, adm=adm, disch=disch, method=method,
             practice=R.choice(OTHP if other else OURP), nhs=nhs_no(), charged=False)
    s["mffd"] = adm + dt.timedelta(days=mffd) if mffd is not None else None
    SPELLS.append(s); return s

for c in CHARGED:
    s = mk_spell(*c); s["charged"] = True
# background elective spells with LoS within trim (raw table trim, so the trust charges nothing)
for _ in range(268):
    h = R.choice(list(TAR))
    t = TAR[h]["trim"]
    los = R.choice([0, 0, 1, 1, 2, 3]) if t <= 3 else R.randint(max(0, t - 6), t)
    los = min(los, t)
    mk_spell(h, los, method=R.choice(["11", "11", "11", "12", "13"]))
# a few background spells with critical care that do not change any charge (decoys)
bg_cc = [s for s in SPELLS if not s["charged"] and s["los"] >= 4][:9]
for s in bg_cc: s["cc"] = R.randint(1, min(3, s["los"] - 1))
# an other-ICB background spell (no charge anyway)
for s in [s for s in SPELLS if not s["charged"]][:5]:
    s["practice"] = R.choice(OTHP); s["other"] = True

SPELLS.sort(key=lambda s: (s["disch"], s["adm"]))
for i, s in enumerate(SPELLS):
    s["id"] = f"WX{2600000 + 4117 + i * 7 + R.randint(0, 5):07d}"
    s["pat"] = f"{R.choice(SURN)[0]}{R.choice(SURN)[0]}{R.randint(100000, 999999)}"
    s["cons"] = f"C{R.randint(1000000, 9999999)}"
# T7: genuine critical care on two charged spells, keyed in the ACP extract under a transposed spell ID
def pick(h, los): return next(x for x in SPELLS if x["charged"] and x["hrg"] == h and x["los"] == los)
MISKEY = [pick("LB40C", 10), pick("HN24C", 9)]
for x in MISKEY: x["cc"] = 2
IDS = {x["id"] for x in SPELLS}
def transpose(i):
    for k in (2, 3, 4):   # swap two adjacent digits near the end
        j = len(i) - k; t = i[:j] + i[j + 1] + i[j] + i[j + 2:]
        if t != i and t not in IDS: return t
    raise ValueError(i)
ACP = []  # critical care periods
for x in SPELLS:
    if x["cc"]:
        st = x["adm"] + dt.timedelta(days=1 if x["los"] > x["cc"] + 1 else 0)
        ACP.append(dict(spell=transpose(x["id"]) if x in MISKEY else x["id"], nhs=x["nhs"], unit=R.choice(["ICU", "HDU", "ICU/HDU"]),
                        start=st, end=st + dt.timedelta(days=x["cc"]), days=x["cc"], level=R.choice(["Level 2", "Level 3"])))
# T6: two ACP periods keyed under charged spells' IDs that belong to other patients (NHS number + dates fit another,
# uncharged spell on the schedule) -> nothing to deduct from the charged spells
DECOY = []
for h, los in (("EA14Z", 13), ("MA08B", 8)):
    t = pick(h, los)
    # the period follows its true owner's pattern (starts the day after the OWNER's admission) and still falls
    # inside the charged spell's dates, so dates and NHS number both point to the owner
    o = next(x for x in SPELLS if not x["charged"] and not x["other"] and not x["cc"] and x["los"] >= 4
             and t["adm"] < x["adm"] and x["adm"] + dt.timedelta(days=3) <= min(x["disch"], t["disch"]))
    st = o["adm"] + dt.timedelta(days=1)
    o["cc"] = 2; t["decoy"] = 2
    ACP.append(dict(spell=t["id"], nhs=o["nhs"], unit="ICU", start=st, end=st + dt.timedelta(days=2), days=2, level="Level 3"))
    DECOY.append((t, o))
# orphan rows for non-elective spells (spell ids not on the schedule)
for k in range(11):
    st = SEP_A + dt.timedelta(days=R.randint(-20, 25)); dd = R.randint(1, 6)
    ACP.append(dict(spell=f"WX{2610000 + R.randint(0, 9999):07d}", nhs=nhs_no(), unit=R.choice(["ICU", "HDU"]), start=st,
                    end=st + dt.timedelta(days=dd), days=dd, level=R.choice(["Level 2", "Level 3"])))
ACP.sort(key=lambda a: a["start"])
OPRAC = {p["code"]: p for p in PRACTICES}

# T8: admission/discharge are date-times in the SLAM extract, shown dd/mm/yyyy (times hidden by the number format).
# Most elective patients come in the morning and leave in the afternoon; five charged patients were admitted the
# evening before surgery and discharged in the morning, so a date-time subtraction loses one calendar day each.
RT = random.Random(918)
TIMED = [pick("HN12A", 17), pick("HN22B", 14), pick("EA14Z", 14), pick("FF31B", 19), pick("HN13B", 10)]
for x in SPELLS:
    if x in TIMED:
        at = dt.time(RT.randint(17, 20), RT.choice([0, 10, 15, 25, 30, 40, 45, 50])); dtm = dt.time(RT.randint(9, 11), RT.choice([0, 5, 20, 30, 35, 50]))
    else:
        at = dt.time(RT.randint(6, 9), RT.choice([0, 15, 30, 45])); dtm = dt.time(RT.randint(12, 17), RT.choice([0, 10, 25, 40, 55]))
        if x["los"] == 0: dtm = dt.time(max(at.hour + 4, 12), 30)
    x["adm_dt"] = dt.datetime.combine(x["adm"], at); x["dis_dt"] = dt.datetime.combine(x["disch"], dtm)

# T9: the schedule carries the first-episode HRG (which the trust's formulas use) and, next to it, the spell HRG.
# Clause 5.3 prices the spell's HRG. Three multi-episode spells group to a different spell HRG.
for x in SPELLS: x["spell_hrg"] = x["hrg"]; x["episodes"] = 1
REGROUP = [(pick("HN22B", 14), "HN12A"), (pick("HN13B", 10), "HN22B"), (pick("HN14C", 8), "HN13B")]
for x, sh in REGROUP: x["spell_hrg"] = sh; x["episodes"] = 2
for x in SPELLS:
    if not x["charged"] and x["los"] >= 3 and RT.random() < 0.06: x["episodes"] = 2   # ordinary multi-episode spells, same HRG

# ---------------- calculations ----------------
def billed_excess(s): return max(0, s["los"] - TAR[s["hrg"]]["trim"])
def lfac(h): return HN_FACTOR if h.startswith("HN") else 1.0   # local factor on the Tariff tab (from struck LV-2025-02)
def billed_price(h): return round(TAR[h]["price"] * lfac(h), 2)
def billed_amount(s): return round(billed_excess(s) * billed_price(s["hrg"]), 2)
def spell_line(s, miss=()):
    """excess days and amount for one spell under the golden method, skipping the fixes in `miss`."""
    if s["other"] and "T5" not in miss: return 0, 0.0
    los = s["los"] - (1 if ("T8" in miss and s in TIMED) else 0)
    if s["mffd"] is not None and "T2" not in miss: los = s["mffd_off"]
    if "T4" not in miss:
        los -= 0 if (s in MISKEY and "T7" in miss) else s["cc"]
        los -= s.get("decoy", 0) if "T6" in miss else 0
    h = s["hrg"] if "T9" in miss else s["spell_hrg"]
    trim = TAR[h]["trim"] if "T3" in miss else eff_trim(h)
    ex = max(0, los - trim)
    price = billed_price(h) if "T1" in miss else TAR[h]["price"]
    return ex, round(ex * price, 2)

def solve(miss=()):
    out = {}
    for h in HRGS:
        rows = [spell_line(s, miss) for s in SPELLS if (s["hrg"] if "T9" in miss else s["spell_hrg"]) == h and s["charged"]]
        out[h] = (sum(r[0] for r in rows), round(sum(r[1] for r in rows), 2))
    tot = round(sum(v[1] for v in out.values()), 2)
    return out, tot, round(INVOICED - tot, 2)

INVOICED = round(sum(billed_amount(s) for s in SPELLS), 2)
assert all(billed_excess(s) == 0 for s in SPELLS if not s["charged"]), "background spell over trim"
golden, G_TOTAL, G_CHAL = solve()
ALL = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8", "T9")
naive, N_TOTAL, N_CHAL = solve(tuple(t for t in ALL if t != "T8"))   # T9 in: the trust charged on the FCE HRG   # trap test = accept the schedule as billed

# August challenge as filed by the ICB (Aug discharges, LV-2025-02 still in force then)
# (HRG, excess days billed, excess days validated) - Aug challenge was on days only; HN paid with the local factor
AUG = [("HN12A", 11, 11), ("HN22B", 6, 4), ("HN13B", 4, 4), ("HN23C", 3, 3),
       ("FF31B", 5, 2), ("HC04B", 3, 3), ("LB65D", 2, 0), ("YQ22B", 4, 4)]
# cc / mffd / other spells (for refs)
MFFD_SPELLS = [s for s in SPELLS if s["mffd"] is not None]
CC_SPELLS = [s for s in SPELLS if s["charged"] and s["cc"] and s not in MISKEY]
OTHER_SPELLS = [s for s in SPELLS if s["charged"] and s["other"]]
FLOOR_HRGS = [h for h in HRGS if TAR[h]["trim"] < FLOOR]

if __name__ == "__main__":
    print("spells", len(SPELLS), "charged", sum(s["charged"] for s in SPELLS), "ACP", len(ACP))
    print("INVOICED", INVOICED, "golden total", G_TOTAL, "challenge", G_CHAL, "| naive", N_TOTAL, N_CHAL)
    for h in HRGS: print(h, "golden", golden[h], "naive", naive[h], "billed days", sum(billed_excess(s) for s in SPELLS if s['hrg'] == h))
    for T in ALL:
        a, t, c = solve((T,))
        print(T, "lines hit:", [h for h in HRGS if a[h] != golden[h]], "total", round(t - G_TOTAL, 2))
    for s in MFFD_SPELLS: print("MFFD", s["id"], s["hrg"], s["adm"], s["mffd"], s["disch"])

# ======================= v6 scale: realistic noise tabs (separate RNG; golden untouched) =======================
RN = random.Random(6061)
NE_HRG = [("FD10M", "Non-Malignant Gastrointestinal Tract Disorders, CC 0-2", 4), ("DZ19L", "Other Respiratory Disorders, CC 0-3", 5),
          ("EB03E", "Heart Failure or Shock, CC 0-3", 9), ("WJ06J", "Sepsis, CC 0-1", 6), ("LA04S", "Kidney or Urinary Tract Infections, CC 0-1", 5),
          ("AA35F", "Stroke, CC 0-3", 15), ("HE11C", "Hip Fracture, CC 0-4", 18), ("DZ65K", "COPD or Bronchitis, CC 0-3", 6),
          ("FD01J", "Gastrointestinal Infections, CC 0-1", 3), ("EB10E", "Actual or Suspected Myocardial Infarction, CC 0-3", 6),
          ("WD11Z", "Other Admissions for Unexplained Symptoms", 2), ("JD07K", "Skin Disorders, CC 0-1", 4)]
NE_TRIM = {h: t for h, _, t in NE_HRG}
ALL_PRAC = [p["code"] for p in PRACTICES]
USED_IDS = {x["id"] for x in SPELLS} | {a["spell"] for a in ACP}   # never reuse an ACP id (incl. the transposed T7 ids)
def new_id(lo, hi):
    while True:
        i = f"WX{RN.randint(lo, hi):07d}"
        if i not in USED_IDS: USED_IDS.add(i); return i
def nhs2():
    while True:
        d = [RN.randint(0, 9) for _ in range(9)]
        sm = sum(v * (10 - k) for k, v in enumerate(d)); c = 11 - sm % 11
        if c == 11: c = 0
        if c != 10:
            n = "".join(map(str, d + [c])); return f"{n[:3]} {n[3:6]} {n[6:]}"
NONEL = []
for _ in range(268):
    h, desc, t = RN.choice(NE_HRG)
    los = RN.randint(0, t + RN.choice([0, 0, 1, 3, 6]))
    dis = SEP_A + dt.timedelta(days=RN.randint(0, 29)); adm = dis - dt.timedelta(days=los)
    NONEL.append(dict(id=new_id(2604000, 2607999), nhs=nhs2(), practice=RN.choice(ALL_PRAC), method=RN.choice(["21", "21", "21", "22", "28", "2A"]),
                      adm=dt.datetime.combine(adm, dt.time(RN.randint(0, 23), RN.choice([5, 20, 35, 50]))),
                      dis=dt.datetime.combine(dis, dt.time(RN.randint(9, 19), RN.choice([0, 15, 30, 45]))), hrg=h, los=los, trim=t))
NONEL.sort(key=lambda x: x["dis"])
# extra critical care periods for real non-elective spells (the bulk of a real ACP extract)
for ne in RN.sample([x for x in NONEL if x["los"] >= 3], 96):
    st = ne["adm"].date() + dt.timedelta(days=RN.choice([0, 1, 1])); dd = RN.randint(1, max(1, min(6, ne["los"] - 1)))
    ACP.append(dict(spell=ne["id"], nhs=ne["nhs"], unit=RN.choice(["ICU", "HDU", "ICU/HDU", "CCU"]), start=st, end=st + dt.timedelta(days=dd),
                    days=dd, level=RN.choice(["Level 2", "Level 3"])))
ACP.sort(key=lambda a: (a["start"], a["spell"]))
# month 5 (August discharges) elective schedule as paid
AUG_A = D(2026, 8, 1)
M5 = []
for _ in range(281):
    h = RN.choice(list(TAR)); t = TAR[h]["trim"]
    los = RN.randint(max(0, t - 5), t + RN.choice([0, 0, 0, 0, 1, 2, 4]))
    dis = AUG_A + dt.timedelta(days=RN.randint(0, 30)); adm = dis - dt.timedelta(days=los)
    ex = max(0, los - t); pr = round(TAR[h]["price"] * lfac(h), 2)
    M5.append(dict(id=new_id(2600200, 2604000), nhs=nhs2(), practice=RN.choice(OURP), hrg=h, adm=adm, dis=dis, los=los, trim=t, ex=ex, amt=round(ex * pr, 2)))
M5.sort(key=lambda x: x["dis"])
# ward transfer log (elective + non-elective)
WARDS = ["Ward 3 (Ortho)", "Ward 4 (Ortho)", "Ward 7 (Surgical)", "Ward 8 (Surgical)", "Ward 11 (Urology)", "Ward 12 (Gynae)",
         "Cardiac Surgery Unit", "Discharge Lounge", "Ward 15 (Care of Elderly)", "Ward 17 (Medical)", "AMU", "SAU"]
XFER = []
for x in RN.sample(SPELLS, 170) + RN.sample(NONEL, 150):
    adm = x["adm_dt"] if "adm_dt" in x else x["adm"]; dis = x["dis_dt"] if "dis_dt" in x else x["dis"]
    span = max(1, int((dis - adm).total_seconds() // 3600))
    for k in range(RN.choice([1, 1, 2, 3])):
        when = adm + dt.timedelta(hours=RN.randint(1, span))
        a, b = RN.sample(WARDS, 2)
        XFER.append(dict(spell=x["id"], when=when.replace(minute=RN.choice([0, 10, 25, 40, 55]), second=0), frm=a, to=b))
XFER.sort(key=lambda r: r["when"])
# coding query log (routine, closed with no change; none on charged spells)
QTXT = ["Secondary diagnosis not supported by discharge summary", "Procedure date differs from theatre system", "Comorbidity not coded from clerking notes",
        "Laterality missing on procedure code", "Primary diagnosis sequencing queried", "Anaesthetic type not recorded", "Consultant code invalid on FCE 1"]
CQ = []
for x in RN.sample([s for s in SPELLS if not s["charged"]], 38) + RN.sample(NONEL, 16):
    raised = (x["dis_dt"] if "dis_dt" in x else x["dis"]).date() + dt.timedelta(days=RN.randint(2, 12))
    CQ.append(dict(spell=x["id"], raised=raised, query=RN.choice(QTXT), status="Closed", outcome=RN.choice(["No change", "No change", "No change", "Recoded - no HRG change"]),
                   closed=raised + dt.timedelta(days=RN.randint(1, 9))))
CQ.sort(key=lambda r: r["raised"])
