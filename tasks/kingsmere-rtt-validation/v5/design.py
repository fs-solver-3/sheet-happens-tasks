"""Kingsmere University Hospitals NHS Trust - RTT waiting list validation for the October Board, census 30 Sep 2026.
Single source of truth: workbook data, golden answer and naive (trap-test) answer.

Access policy (transcribed, Policy tab):
  5.1 an incomplete pathway is one whose RTT clock is running at the census date
  5.2 waiting time = completed weeks from clock start to census date (days // 7)
  5.3 a clock stops on the date of an outcome with code 30 (first definitive treatment), 34 (decision not to treat),
      35 (patient declined treatment) or 36 (referral returned / patient discharged)
  6.3 first-appointment DNA: the original clock is nullified and a new clock starts on the date the patient
      contacts the trust to rebook (Rebooking log)
  7.2 [STRUCK THROUGH - withdrawn 2026/27] pathways flagged PC (patient choice deferral) excluded from the 52-week figure
Traps:
  T1 legacy IDs   - clock-stop outcomes keyed under pre-migration pathway IDs (L-...), link by NHS number + specialty
  T2 rebook       - DNA rebooking log (NHS number + specialty) gives new clock starts
  T3 strike       - 7.2 struck; PC-flagged pathways still count
  T4 picture      - signed validation sign-off: pathways treated at an independent sector provider (clock stopped)
  T5 duplicates   - migration-created duplicate pathways (same NHS number, specialty, clock start)
"""
import random, datetime as dt

R = random.Random(30926); RT = random.Random(77)
D = lambda y, m, d: dt.date(y, m, d)
CENSUS = D(2026, 9, 30)
MIGRATION = D(2026, 7, 1)
SPECS = [("110", "Trauma & Orthopaedics"), ("120", "ENT"), ("130", "Ophthalmology"), ("101", "Urology"),
         ("330", "Dermatology"), ("320", "Cardiology"), ("502", "Gynaecology"), ("100", "General Surgery")]
SPN = dict(SPECS)
STOP = {"30": "Start of first definitive treatment", "32": "Start of active monitoring (clinician)", "34": "Decision not to treat",
        "35": "Patient declined offered treatment", "36": "Patient died before treatment"}
NONSTOP = {"10": "First activity - clock continues", "20": "Subsequent activity - clock continues",
           "21": "Transfer to another provider - clock continues"}

def nhs_no(rng=R):
    while True:
        d = [rng.randint(0, 9) for _ in range(9)]
        s = sum(x * (10 - i) for i, x in enumerate(d)); c = 11 - s % 11
        if c == 11: c = 0
        if c != 10:
            n = "".join(map(str, d + [c])); return f"{n[:3]} {n[3:6]} {n[6:]}"
SURN = ["Ahmed", "Bennett", "Clarke", "Dawson", "Ellis", "Fraser", "Gill", "Hussain", "Ingram", "Jordan", "Kaur", "Lowe",
        "Mason", "Nolan", "Okafor", "Price", "Quinn", "Rahman", "Singh", "Turner", "Underwood", "Vance", "Walsh", "Yates"]

def weeks(start, at=CENSUS): return (at - start).days // 7

# ---------------- PTL (open pathways as reported by PAS at census) ----------------
PTL = []
used_ids = set()
def pid(rng=R, prefix="P"):
    while True:
        i = f"{prefix}{rng.randint(100000, 999999)}"
        if i not in used_ids: used_ids.add(i); return i
def add_path(spec, start, created="USER", pc=False, nhs=None, **kw):
    p = dict(id=pid(), nhs=nhs or nhs_no(), spec=spec, start=start, created=created, pc=pc,
             cons=f"C{R.randint(1000000, 9999999)}", name=f"{R.choice(SURN)}", **kw)
    if created == "MIGRATION" and start >= MIGRATION: p["created"] = "USER"
    PTL.append(p); return p
# volumes per specialty and a long tail of long waiters
VOL = {"110": 170, "120": 120, "130": 150, "101": 95, "330": 110, "320": 85, "502": 100, "100": 115}
for sc, n in VOL.items():
    for _ in range(n):
        r = R.random()
        if r < 0.55: days = R.randint(3, 125)          # < 18 weeks
        elif r < 0.85: days = R.randint(126, 360)      # 18-51 weeks
        elif r < 0.97: days = R.randint(366, 449)      # 52-64 weeks
        else: days = R.randint(455, 520)               # 65+ weeks
        start = CENSUS - dt.timedelta(days=days)
        add_path(sc, start, created="MIGRATION" if start < MIGRATION and R.random() < 0.7 else "USER")

def pick(spec, lo_w, hi_w, used):
    c = [p for p in PTL if p["spec"] == spec and lo_w <= weeks(p["start"]) <= hi_w and p["id"] not in used and not p["pc"]]
    p = R.choice(c); used.add(p["id"]); return p
USED = set()

# T1: clock stops keyed under legacy IDs (52+ waiters mostly) - pathway still on the PTL
T1 = [pick("110", 52, 70, USED), pick("110", 40, 51, USED), pick("130", 52, 70, USED), pick("101", 52, 70, USED),
      pick("320", 52, 70, USED), pick("502", 30, 51, USED), pick("330", 52, 70, USED)]
for p in T1:
    p["created"] = "MIGRATION"; assert p["start"] < MIGRATION   # a legacy-ID outcome implies a migrated pathway
    p["legacy"] = f"L-{R.randint(4000000, 4999999)}"
    p["stop_date"] = CENSUS - dt.timedelta(days=R.randint(6, 70)); p["stop_code"] = R.choice(["30", "30", "34", "32"])
# T6: two of those legacy "treated" outcomes were keyed in error - a validation comment on the outcome cell says so
T6 = [T1[2], T1[6]]
for p in T6: p["stop_code"] = "30"; p["reversed"] = True
# T2: DNA'd first appointment, rebooked later -> new clock start
T2 = [pick("120", 52, 60, USED), pick("110", 52, 58, USED), pick("100", 52, 62, USED), pick("330", 52, 56, USED),
      pick("502", 52, 57, USED)]
for p in T2:
    p["dna"] = p["start"] + dt.timedelta(days=R.randint(28, 60))
    p["rebook"] = p["dna"] + dt.timedelta(days=R.randint(25, 70))
    assert weeks(p["rebook"]) < 52
# T3: patient-choice flagged pathways (all genuinely open)
T3 = [pick("110", 52, 64, USED), pick("130", 52, 60, USED), pick("120", 52, 66, USED), pick("100", 52, 60, USED),
      pick("320", 52, 58, USED), pick("101", 18, 40, USED), pick("502", 20, 45, USED)]
for p in T3: p["pc"] = True
# T4: treated at an independent sector provider - only in the signed sign-off picture
T4 = [pick("130", 52, 64, USED), pick("100", 40, 51, USED), pick("502", 52, 60, USED)]
for p in T4: p["isp_date"] = CENSUS - dt.timedelta(days=R.randint(8, 40))
# T5: migration duplicates (second row created by the migration for the same pathway)
T5 = [pick("120", 52, 62, USED), pick("101", 30, 45, USED), pick("320", 52, 60, USED)]
DUPS = []
for p in T5:
    p["created"] = "USER"
    d = add_path(p["spec"], p["start"], created="MIGRATION", nhs=p["nhs"]); d["name"] = p["name"]; d["cons"] = p["cons"]; d["dup_of"] = p["id"]; USED.add(d["id"])
    DUPS.append(d)
# make sure the original of each duplicate is a pre-migration start (so a MIGRATION row is plausible)
for p in T5: assert p["start"] < MIGRATION

# T7: the booking log lists a "first appointment" DNA, but PAS shows the first appointment was attended before it (6.4)
T7 = [pick("101", 52, 64, USED), pick("330", 52, 64, USED), pick("502", 52, 64, USED)]
for k, p in enumerate(T7):
    p["attended"] = D(2026, 7, 3) + dt.timedelta(days=5 * k); p["fdna"] = D(2026, 8, 4) + dt.timedelta(days=3 * k); p["fre"] = D(2026, 8, 24) + dt.timedelta(days=4 * k)
# T8: clock stop keyed with two NHS digits swapped (fails the check digit); patient, function and clock start identify it
def nhs_ok(n):
    d = [int(c) for c in n if c.isdigit()]; c = 11 - sum(x * (10 - i) for i, x in enumerate(d[:9])) % 11
    return (0 if c == 11 else c) == d[9]
def swap(n):
    d = [c for c in n if c.isdigit()]
    for i in (7, 6, 5, 4, 3):
        if d[i] != d[i + 1]:
            e = d[:]; e[i], e[i + 1] = e[i + 1], e[i]; e = "".join(e)
            m = f"{e[:3]} {e[3:6]} {e[6:]}"
            if not nhs_ok(m) and all(q["nhs"] != m for q in PTL): return m
T8 = [pick("120", 20, 50, USED), pick("101", 20, 50, USED), pick("320", 20, 50, USED), pick("110", 20, 50, USED)]
for p in T8:
    p["created"] = "MIGRATION"; p["legacy"] = f"L-{R.randint(4000000, 4999999)}"; p["bad_nhs"] = swap(p["nhs"])
    p["t8_date"] = CENSUS - dt.timedelta(days=R.randint(8, 70)); p["t8_code"] = R.choice(["30", "34"])

R.shuffle(PTL)
PTL.sort(key=lambda p: (p["spec"], p["start"]))

# ---------------- outcome extract (Jul-Sep 2026 outcomes) ----------------
OUTC = []
for p in T1:
    OUTC.append(dict(pid=p["legacy"], nhs=p["nhs"], spec=p["spec"], date=p["stop_date"], code=p["stop_code"], reversed=p.get("reversed", False)))
for p in T8: OUTC.append(dict(pid=p["legacy"], nhs=p["bad_nhs"], spec=p["spec"], date=p["t8_date"], code=p["t8_code"], name=p["name"], start=p["start"]))
for p in T7: OUTC.append(dict(pid=p["id"], nhs=p["nhs"], spec=p["spec"], date=p["attended"], code="10"))
# routine outcomes on open pathways (non-stop codes, new IDs)
for p in R.sample(PTL, 260):
    if p["start"] >= CENSUS - dt.timedelta(days=5) or p in T7 or p in T8 or p in T2 or p in DUPS: continue
    dd = p["start"] + dt.timedelta(days=R.randint(1, max(1, min(120, (CENSUS - p["start"]).days - 1))))
    if dd < D(2026, 7, 1): dd = D(2026, 7, 1) + dt.timedelta(days=R.randint(0, 80))
    if dd >= CENSUS: dd = CENSUS - dt.timedelta(days=1)
    code = R.choice(list(NONSTOP))
    if "stop_date" in p and not p.get("reversed") and dd >= p["stop_date"]:
        continue   # no clock-continuing activity after a real clock stop (would make the stop look undone)
    OUTC.append(dict(pid=p["id"], nhs=p["nhs"], spec=p["spec"], date=dd, code=code))
# stop outcomes for pathways already closed (not on the PTL): new IDs and legacy IDs
for _ in range(330):
    sc = R.choice(list(VOL)); dd = D(2026, 7, 1) + dt.timedelta(days=R.randint(0, 90))
    legacy = R.random() < 0.3
    OUTC.append(dict(pid=(f"L-{R.randint(4000000, 4999999)}" if legacy else pid()), nhs=nhs_no(), spec=sc, date=dd, code=R.choice(list(STOP))))
# decoys: legacy stop outcomes for patients who are on the PTL but in a DIFFERENT specialty (they do not stop the open pathway)
DECOY = []
for p in R.sample([q for q in PTL if q["id"] not in USED and weeks(q["start"]) >= 52], 4):
    other = R.choice([s for s, _ in SPECS if s != p["spec"]])
    OUTC.append(dict(pid=f"L-{R.randint(4000000, 4999999)}", nhs=p["nhs"], spec=other, date=CENSUS - dt.timedelta(days=R.randint(10, 60)), code="30"))
    DECOY.append(p); USED.add(p["id"])
# post-census stop outcome on a PTL pathway (does not close it at census)
LATE = R.choice([q for q in PTL if q["id"] not in USED and weeks(q["start"]) >= 52]); USED.add(LATE["id"])
OUTC.append(dict(pid=LATE["id"], nhs=LATE["nhs"], spec=LATE["spec"], date=CENSUS + dt.timedelta(days=3), code="30"))
OUTC.sort(key=lambda o: o["date"])

# ---------------- rebooking log ----------------
REBOOK = []
for p in T2:
    REBOOK.append(dict(nhs=p["nhs"], spec=p["spec"], dna=p["dna"], rebook=p["rebook"], name=p["name"]))
for p in T7: REBOOK.append(dict(nhs=p["nhs"], spec=p["spec"], dna=p["fdna"], rebook=p["fre"], name=p["name"]))
# routine rebooks for patients no longer on the PTL or already short waiters
for _ in range(38):
    sc = R.choice(list(VOL)); dna = D(2025, 9, 1) + dt.timedelta(days=R.randint(0, 330))
    REBOOK.append(dict(nhs=nhs_no(), spec=sc, dna=dna, rebook=min(dna + dt.timedelta(days=R.randint(5, 60)), CENSUS - dt.timedelta(days=R.randint(25, 40))), name=R.choice(SURN)))
for p in R.sample([q for q in PTL if q["id"] not in USED and weeks(q["start"]) < 30], 9):   # short waiters: no effect on 52+
    dna = p["start"] + dt.timedelta(days=R.randint(10, 30))
    if dna >= CENSUS: continue
    REBOOK.append(dict(nhs=p["nhs"], spec=p["spec"], dna=dna, rebook=min(CENSUS - dt.timedelta(days=1), dna + dt.timedelta(days=R.randint(5, 25))), name=p["name"]))
    p["rebook_minor"] = REBOOK[-1]["rebook"]
# every background rebook belongs to a pathway that has since closed: give it a clock-stop outcome after the rebook
for r in REBOOK:
    if any(r["nhs"] == q["nhs"] for q in PTL): continue
    lo = max(r["rebook"] + dt.timedelta(days=14), D(2026, 7, 1))
    if lo >= CENSUS: lo = CENSUS - dt.timedelta(days=3)
    sd = lo + dt.timedelta(days=R.randint(0, max(0, (CENSUS - lo).days - 1)))
    OUTC.append(dict(pid=pid(), nhs=r["nhs"], spec=r["spec"], date=sd, code=R.choice(["30", "30", "34", "32"])))
OUTC.sort(key=lambda o: o["date"])
REBOOK.sort(key=lambda r: r["dna"])

# a genuine first-appointment DNA has no attended first activity: drop any random code 10 on those pathways
_minor = {p["id"] for p in PTL if "rebook_minor" in p}
OUTC = [o for o in OUTC if not (o["pid"] in _minor and o["code"] == "10")]
# patient and clock start on every outcome row
_key = {(p["nhs"], p["spec"]): p for p in PTL}; _rb = {(r["nhs"], r["spec"]): r for r in REBOOK}; _nm = {p["nhs"]: p["name"] for p in PTL}
_rows = {(p["name"], p["spec"], p["start"]) for p in PTL}
for o in OUTC:
    if "name" in o: continue
    p = _key.get((o["nhs"], o["spec"]))
    if p: o["name"], o["start"] = p["name"], p["start"]; continue
    r = _rb.get((o["nhs"], o["spec"]))
    o["name"] = r["name"] if r else _nm.get(o["nhs"]) or RT.choice(SURN)
    end = r["dna"] if r else o["date"]
    while True:
        o["start"] = end - dt.timedelta(days=RT.randint(20, 45) if r else RT.randint(25, 420))
        if (o["name"], o["spec"], o["start"]) not in _rows: break
for p in T8: assert sum((q["name"], q["spec"], q["start"]) == (p["name"], p["spec"], p["start"]) for q in PTL) == 1 and p["bad_nhs"]

# ---------------- golden / naive ----------------
def eff_start(p, miss):
    if "T2" not in miss and "rebook" in p: return p["rebook"]
    if "T7" in miss and "T2" not in miss and "fre" in p: return p["fre"]
    if "rebook_minor" in p and "T2" not in miss: return p["rebook_minor"]
    return p["start"]
def is_open(p, miss):
    if "T1" not in miss and "stop_date" in p and p["stop_date"] <= CENSUS and not (p.get("reversed") and "T6" not in miss): return False
    if "T8" not in miss and "t8_date" in p: return False
    if "T4" not in miss and "isp_date" in p: return False
    if "T5" not in miss and "dup_of" in p: return False
    return True
def solve(miss=()):
    out = {}
    for sc, _ in SPECS:
        ps = [p for p in PTL if p["spec"] == sc and is_open(p, miss)]
        n = len(ps)
        w52 = sum(1 for p in ps if weeks(eff_start(p, miss)) >= 52 and not ("T3" in miss and p["pc"]))
        u18 = sum(1 for p in ps if weeks(eff_start(p, miss)) < 18)
        out[sc] = (n, w52, u18)
    tn = sum(v[0] for v in out.values()); t52 = sum(v[1] for v in out.values()); tu = sum(v[2] for v in out.values())
    return out, tn, t52, round(100 * tu / tn, 1)
ALL = ("T1", "T2", "T3", "T4", "T5", "T6", "T7", "T8")
golden, G_N, G_52, G_18 = solve()
naive, N_N, N_52, N_18 = solve(ALL)

if __name__ == "__main__":
    print("PTL rows", len(PTL), "outcomes", len(OUTC), "rebooks", len(REBOOK))
    print("golden", G_N, G_52, G_18, "| naive", N_N, N_52, N_18)
    for sc, nm in SPECS: print(sc, nm, "golden", golden[sc][:2], "naive", naive[sc][:2])
    for T in ALL:
        a, n, w, u = solve((T,))
        print(T, "specs hit:", [sc for sc, _ in SPECS if a[sc][:2] != golden[sc][:2]], "tot", n - G_N, w - G_52, round(u - G_18, 1))
