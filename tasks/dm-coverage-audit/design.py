#!/usr/bin/env python3
"""Single source of truth for the dm-coverage-audit task (hardened, frontier-aimed).
Holds all workbook data, computes the golden + naive answers, and emits CSVs +
solver_input.md. No openpyxl needed for design iteration; a separate writer makes
the real .xlsx once the design passes local solver simulation.
"""
import csv, datetime, os, random

ASOF = datetime.date(2026, 9, 30)
WIN_START = ASOF - datetime.timedelta(days=365)          # 2025-09-30
OUTDIR = "/tmp/claude-1000/-home-desktopuser-Work-sheet/a90cb248-881d-449f-b9f5-b7e2c7bf555b/scratchpad/wb2"
os.makedirs(OUTDIR, exist_ok=True)
rng = random.Random(4242)

def D(y, m, d):
    return datetime.date(y, m, d)

SUR = ["Ahmed","Baker","Chen","Doyle","Evans","Farr","Gill","Hughes","Iqbal","Jones",
       "Khan","Lewis","Morgan","Nolan","Owen","Patel","Quinn","Reid","Shah","Taylor",
       "Usher","Vance","Wells","Young","Zaman","Abbott","Blake","Cole","Dunn","Ellis",
       "Frost","Grant","Hale","Innes","Judd","Kerr","Lamb","Mills","Nash","Oakes",
       "Price","Rhodes","Sims","Todd","Vine","Ward","Yates","Bray","Cross","Dale",
       "Field","Gray","Holt","Kemp","Lane","Mott","Nye","Platt","Rees","Stark"]
FOR = ["Alex","Raj","Ela","Sam","Ivy","Ben","Mary","Omar","Lily","Noah",
       "Sara","Tom","Nina","Paul","Ruth","Dan","Kim","Leo","Amy","Joe",
       "Zoe","Max","Isla","Finn","Beth","Cole","Ana","Hugo","Jade","Kye",
       "Lena","Marc","Nic","Opal","Pia","Rory","Sian","Troy","Uma","Vic",
       "Will","Xena","Yuki","Zane","Ada","Bram","Cleo","Dot","Esme","Fay",
       "Gus","Hana","Ira","Jax","Kit","Lux","Moe","Neve","Otis","Pax"]

# ---- Build 60 patients DMR-100..DMR-159 ----
patients = {}
for i in range(60):
    pid = f"DMR-{100+i}"
    patients[pid] = {
        "id": pid, "surname": SUR[i], "forename": FOR[i],
        "dob": D(rng.randint(1945,1998), rng.randint(1,12), rng.randint(1,28)),
        "sex": rng.choice(["M","F"]),
        "dx": rng.choice(["E10","E11","E11","E11"]),
        "reg": D(rng.randint(2008,2022), rng.randint(1,12), rng.randint(1,28)),
        "status": "Active", "dereg": "",
    }

# ---- Exclusions from the active register (unsignalled by terse definitions) ----
# 3 deregistered, 1 deceased, 1 future-registration, 1 deregistered-used-in-transposed-review
patients["DMR-108"].update(status="Deregistered", dereg=D(2025,4,10))
patients["DMR-129"].update(status="Deregistered", dereg=D(2026,3,2))
patients["DMR-141"].update(status="Deregistered", dereg=D(2024,11,20))
patients["DMR-150"].update(status="Deregistered", dereg=D(2025,8,15))   # name reused in transposed review
patients["DMR-133"].update(status="Deceased",     dereg=D(2026,5,6))    # died -> not active
patients["DMR-158"].update(reg=D(2026,11,1))                            # registered AFTER reporting date

EXCLUDED = {"DMR-108","DMR-129","DMR-141","DMR-150","DMR-133","DMR-158"}

# ---- NON-CELL trap 1 (frontier): a cell COMMENT on the status cell says the patient left,
# while the status cell still reads "Active". Decisive fact lives only in the comment. ----
patients["DMR-130"]["left_comment"] = ("Patient left the practice on 5 September 2026; "
    "deregistration not yet processed on the system.")
LEFT_BY_COMMENT = {"DMR-130"}

def is_active(p):
    pt = patients[p]
    if pt["status"] != "Active":
        return False
    if pt["reg"] > ASOF:               # not yet registered at the reporting date
        return False
    if pt.get("left_comment"):         # cell comment: patient has actually left
        return False
    return True

active = [p for p in patients if is_active(p)]

# ---- HbA1c results log (buried trap rows) ----
def nm(p):
    return f"{patients[p]['forename']} {patients[p]['surname']}"
def dobf(p):
    return patients[p]["dob"]

# default: each patient gets a few historic results + one recent (monitored)
hba1c = []  # (pid, patient_name, dob, date, result, comment)
def add_hb(pid, dt, res, comment="", asp=None):
    """asp: if set, this row's name+dob are that OTHER patient's (a mis-filed result)."""
    src = pid if asp is None else asp
    hba1c.append((pid, nm(src), dobf(src), dt, res, comment))

# patients NOT monitored (edge cases):
#  DMR-104: future-dated 2027 result; latest valid is Mar 2025 (stale) -> not monitored
#  DMR-112: most recent (in-window) result is a rejected/haemolysed sample -> not reportable;
#           prior valid result is >12m old -> not monitored (unstated clinical convention)
#  DMR-119: genuinely stale (last result Feb 2025) -> not monitored (no trick, realism)
#  DMR-125: most recent (in-window) result is 5 mmol/mol - physiologically impossible for
#           mmol/mol (a mis-entered % value / typo); not a valid result. Prior valid >12m.
#  DMR-126: most recent (in-window) result is mis-filed - its name+dob are DMR-141's (a real
#           deregistered patient), so it is not DMR-126's result; DMR-126's own latest is >12m.
#  DMR-135: most recent (in-window) result is VOIDED on a HIDDEN 'Lab corrections' sheet
#           (sample mislabelled); its remaining valid result is >12m old -> not monitored.
NOT_MONITORED = {"DMR-122","DMR-156",  # (DMR-111/143 ARE monitored: their percent-format results are valid)
"DMR-104","DMR-112","DMR-119","DMR-125","DMR-126","DMR-135","DMR-114","DMR-138","DMR-147"}
HB_MIN, HB_MAX = 20, 150   # plausible HbA1c range in mmol/mol; outside = data error
# ---- NON-CELL trap 3 (v7, frontier): an uncaptioned PICTURE (scanned lab letter) on the HbA1c tab
# withdraws every result from analyser B (sample numbers ending "-B") for samples taken 1-31 July 2026.
# Nothing in the cells points to it. Three active, reviewed patients have their ONLY in-window result
# in that batch -> not monitored. Two decoys have a withdrawn July -B row but another valid result. ----
WD_START, WD_END = D(2026,7,1), D(2026,7,31)
WITHDRAWN_PTS = {"DMR-114": D(2026,7,9), "DMR-138": D(2026,7,16), "DMR-147": D(2026,7,23)}
DECOY_JULY_B = {"DMR-117": D(2026,7,14), "DMR-153": D(2026,7,28)}
def withdrawn(sample, dt):
    return sample.endswith("-B") and WD_START <= dt <= WD_END
# ---- FORMAT trap (v7b, frontier): two in-window results keyed in DCCT percent. The cell holds 6.9 / 7.6
# and only the NUMBER FORMAT (0.0"%") shows the unit; Excel displays "6.9%". They are valid results
# (= ~52 / ~60 mmol/mol). A values-only reader sees "6.9 mmol/mol", treats it like DMR-125's impossible 5,
# and wrongly drops the patient. DMR-125's 5 is in the general format (shows "5") -> still a data error. ----
PCT_ROWS = {"DMR-111": (D(2026,3,17), 6.9), "DMR-143": (D(2026,8,4), 7.6),
            "DMR-107": (D(2026,7,3), 8.0), "DMR-148": (D(2026,3,9), 9.8)}   # v11b: 2 more for spread
def is_pct(p, dt):
    return p in PCT_ROWS and PCT_ROWS[p][0] == dt
# ---- CALIBRATION trap (v7c, lookup-table rule break): the practice's point-of-care HbA1c analyser
# (sample numbers POC-...) passed its calibration due date on 2 Jul 2026, yet the Equipment register still
# lists it "In service". The register header says devices must not be used for patient testing after the
# due date -> POC results taken after 2 Jul 2026 are not valid. DMR-122 / DMR-156 have their ONLY in-window
# result on the out-of-calibration device -> not monitored. Decoys: POC tests before the due date are valid;
# DMR-146 has a late POC test but also a valid lab result. ----
CAL_DUE = D(2026,7,2)
POC_LATE = {"DMR-122": D(2026,8,11), "DMR-156": D(2026,9,3)}
POC_EXTRA = {("DMR-146", D(2026,8,27)), ("DMR-140", D(2026,5,14)), ("DMR-101", D(2026,2,12)),
             ("DMR-128", D(2026,3,30)), ("DMR-152", D(2026,6,2)), ("DMR-118", D(2026,1,21))}
def poc_invalid(sample, dt):
    return sample.startswith("POC-") and dt > CAL_DUE
# ---- NON-CELL trap 2 (frontier): recent result voided only on a hidden sheet ----
VOIDED = {("DMR-135", D(2026,4,12))}   # (patient, test_date) voided per hidden 'Lab corrections' sheet

for p in sorted(patients):
    if p == "DMR-104":
        add_hb(p, D(2023,6,14), 58)
        add_hb(p, D(2024,8,2), 55)
        add_hb(p, D(2025,3,19), 52)
        add_hb(p, D(2027,2,8), 49)          # future-dated error (after reporting date)
    elif p == "DMR-112":
        add_hb(p, D(2024,9,10), 61)
        add_hb(p, D(2025,4,22), 59)         # last VALID result (>12m before ASOF)
        add_hb(p, D(2026,6,18), "")         # recent but no result recorded (v11: G77 note blanked per reviewer)
    elif p == "DMR-119":
        add_hb(p, D(2023,12,1), 70)
        add_hb(p, D(2025,2,14), 66)         # stale, nothing more recent
    elif p == "DMR-125":
        add_hb(p, D(2023,7,9), 62)
        add_hb(p, D(2024,10,30), 58)
        add_hb(p, D(2025,1,15), 57)         # last VALID result (>12m before ASOF)
        add_hb(p, D(2026,5,10), 5, "Below reportable range (20-150 mmol/mol) - transcription error, not a valid result; repeat requested")  # v11 lab note per reviewer
    elif p == "DMR-126":
        add_hb(p, D(2023,9,2), 64)
        add_hb(p, D(2024,11,12), 60)
        add_hb(p, D(2025,2,20), 59)         # last result that is genuinely DMR-126's (>12m)
        add_hb(p, D(2026,7,1), 51, asp="DMR-141")  # recent row mis-filed: name+dob are DMR-141's
    elif p in POC_LATE:
        add_hb(p, D(2024,rng.randint(1,12),rng.randint(1,28)), rng.randint(42,85))   # historic (>12m)
        rng.randint(10,350)
        add_hb(p, POC_LATE[p], rng.randint(42,85))   # only in-window result: POC device past calibration
    elif p in PCT_ROWS:
        add_hb(p, D(2024,rng.randint(1,12),rng.randint(1,28)), rng.randint(42,85))   # historic (>12m)
        rng.randint(10,350); rng.randint(42,85)
        add_hb(p, PCT_ROWS[p][0], PCT_ROWS[p][1])   # only in-window result, keyed in % (format shows unit)
    elif p in WITHDRAWN_PTS:
        add_hb(p, D(2024,rng.randint(1,12),rng.randint(1,28)), rng.randint(42,85))   # historic (>12m)
        rng.randint(10,350)
        add_hb(p, WITHDRAWN_PTS[p], rng.randint(42,85))   # only in-window result: July, analyser B -> withdrawn
    elif p == "DMR-135":
        add_hb(p, D(2024,3,5), 60)          # historic (>12m before ASOF)
        add_hb(p, D(2026,4,12), 54)         # recent in-window, BUT voided per hidden 'Lab corrections' sheet
    else:
        # clean monitored patient: a couple historic + one recent in-window
        add_hb(p, D(2024,rng.randint(1,12),rng.randint(1,28)), rng.randint(42,85))
        recent = WIN_START + datetime.timedelta(days=rng.randint(10,350))
        add_hb(p, recent, rng.randint(42,85))

for (p, dt) in sorted(POC_EXTRA):
    add_hb(p, dt, rng.randint(42,85))      # point-of-care tests (valid before the due date; DMR-146's is late)
POC_SET = set(POC_LATE.items()) | POC_EXTRA
for p, dt in DECOY_JULY_B.items():
    add_hb(p, dt, rng.randint(42,85))      # withdrawn July -B row, but the patient has another valid result

# ---- v10 F (struck RULE): Definitions has a struck-through (deleted) row saying point-of-care results are not
# accepted. It no longer applies. DMR-100 / DMR-115 / DMR-151's only in-window result is a VALID point-of-care
# test taken before the analyser's 2 Jul 2026 due date -> monitored. Applying the deleted rule drops them. ----
POC_ONLY_PTS = ("DMR-100", "DMR-115", "DMR-151")
POC_ONLY = set()
for p in POC_ONLY_PTS:
    inw = [r for r in hba1c if r[0] == p and WIN_START <= r[3] <= ASOF]
    assert len(inw) == 1 and inw[0][3] <= CAL_DUE, (p, inw)
    POC_ONLY.add((p, inw[0][3]))
POC_SET = POC_SET | POC_ONLY

# ---- sample numbers (separate rng so the rest of the data is unchanged) ----
srng = random.Random(777)
FORCE_B = set(WITHDRAWN_PTS.items()) | set(DECOY_JULY_B.items())
_hb = []
_seen = set()
for (pid,name,dob,dt,res,c) in hba1c:
    if (pid,dt) in POC_SET:
        num = f"POC-{dt.year%100:02d}-{srng.randint(1000,1999)}"
        _hb.append((pid,name,dob,dt,res,c,num)); continue
    if (pid,dt) in FORCE_B:
        an = "B"
    elif WD_START <= dt <= WD_END:
        an = "A"                         # no accidental withdrawals
    else:
        an = srng.choice("AAB")
    while True:
        num = f"MP{dt.year%100:02d}-{srng.randint(100000,999999)}-{an}"
        if num not in _seen: _seen.add(num); break
    _hb.append((pid,name,dob,dt,res,c,num))
hba1c = _hb

# shuffle the log so trap rows aren't adjacent / ordered
rng.shuffle(hba1c)

# ---- v9 STRIKE traps (formatting-level: openpyxl value dumps don't show font.strike) ----
# E (HbA1c side): DMR-120 / DMR-155's only in-window result row is struck through (entered in error) ->
#   not monitored. Decoy DMR-134: its in-window row is struck but a later valid result follows.
STRUCK_HB = set()
for p in ("DMR-120", "DMR-155", "DMR-134"):
    inwin = [r for r in hba1c if r[0] == p and WIN_START <= r[3] <= ASOF]
    assert len(inwin) == 1, (p, inwin)
    STRUCK_HB.add((p, inwin[0][3]))
xrng = random.Random(1357)
_r134 = [r for r in hba1c if r[0] == "DMR-134" and WIN_START <= r[3] <= ASOF][0]
_d134 = min(_r134[3] + datetime.timedelta(days=9), ASOF - datetime.timedelta(days=2))
_new = ("DMR-134", nm("DMR-134"), dobf("DMR-134"), _d134, xrng.randint(42, 85), "", f"MP{_d134.year%100:02d}-{xrng.randint(100000,999999)}-A")
hba1c.insert(xrng.randint(5, len(hba1c) - 5), _new)

def monitored(p):
    """Latest VALID result on/before ASOF, within 12 months. A valid result is a
    reportable numeric reading in range, that actually belongs to the patient (the
    row's name+dob match the register, i.e. not a mis-filed result)."""
    valid = [(dt,res) for (pid,name,dob,dt,res,c,smp) in hba1c
             if pid==p and dt<=ASOF and ((isinstance(res,int) and HB_MIN<=res<=HB_MAX) or is_pct(p,dt))
             and name==nm(p) and dob==dobf(p) and (p,dt) not in VOIDED
             and not withdrawn(smp, dt) and not poc_invalid(smp, dt) and (p, dt) not in STRUCK_HB]
    if not valid:
        return False
    latest = max(valid, key=lambda x: x[0])[0]
    return latest >= WIN_START

mon = [p for p in active if monitored(p)]

# ---- Reviews log ----
# A valid completed annual review: type is the annual diabetes review, completed, not
# cancelled, in the 12-month window, and the row's patient name matches the register.
reviews = []  # (pid, patient_name, dob, date, type, completed, status, reviewed_by, note)
def add_rv(pid, dt, typ, completed, status, asp=None, by=None, note=""):
    """asp: if set, this row's name+dob are that OTHER patient's (a mis-filed review)."""
    src = pid if asp is None else asp
    reviews.append([pid, nm(src), dobf(src), dt, typ, completed, status, by, note])

# Overdue (not validly reviewed) among ACTIVE patients, via several trap families:
#  DMR-105: review row filed under 105 but carries DMR-150's NAME+DOB -> wrong patient (transposed id)
#  DMR-137: only a completed MEDICATION review in window (no annual review) -> wrong type
#  DMR-109: annual review completed=TRUE but status Cancelled -> not completed
#  DMR-121: last annual review is >12m old (stale) -> overdue (realism, mild)
#  DMR-144: no review on record at all -> overdue
OVERDUE = {"DMR-105","DMR-137","DMR-109","DMR-121","DMR-144"}

for p in sorted(patients):
    if p == "DMR-105":
        add_rv(p, D(2026,2,11), "Annual review", "TRUE", "Completed", asp="DMR-150")  # name+dob are DMR-150's
    elif p == "DMR-137":
        add_rv(p, D(2026,3,4), "Medication review", "TRUE", "Completed")        # wrong type
    elif p == "DMR-109":
        add_rv(p, D(2026,1,20), "Annual review", "TRUE", "Cancelled")           # cancelled
    elif p == "DMR-121":
        add_rv(p, D(2025,6,2), "Annual review", "TRUE", "Completed")            # stale (>12m)
    elif p == "DMR-144":
        pass                                                                    # no review
    else:
        dt = WIN_START + datetime.timedelta(days=rng.randint(15,350))
        add_rv(p, dt, "Annual review", "TRUE", "Completed")

# a deregistered patient still has a review row (noise)
add_rv("DMR-150", D(2026,4,1), "Annual review", "TRUE", "Completed")

# ---- v8 REVIEW-SIDE traps (each removes reviewed patients, cascading into the review lines) ----
# A (format-masked outcome): the Reviews 'outcome' column holds codes; ONLY the cell's custom number format
#   [=10]"Completed";[=30]"Cancelled";"Did not attend" shows what they mean. DMR-103 / DMR-139 have
#   completed=TRUE but outcome 20 -> displays "Did not attend" -> no completed review.
OUTCOME_CODE = {"Completed": 10, "Cancelled": 30, "DNA": 20}
OUTCOME_FMT = '[=10]"Completed";[=30]"Cancelled";"Did not attend"'
DNA_PTS = {"DMR-103", "DMR-139"}
# B (lookup rule break): reviewed_by -> Staff tab role. The Staff tab header says healthcare assistants can do
#   the checks but cannot sign off an annual review. DMR-116 / DMR-149's only annual review is HCA-signed.
#   Decoy DMR-123: HCA-signed review plus a later nurse review -> still reviewed.
STAFF = [("GP-01","Dr A. Rahman","GP"),("GP-02","Dr C. Lowe","GP"),("GP-03","Dr E. Marsh","GP"),
         ("PN-01","S. Kaur","Practice nurse"),("PN-02","J. Doherty","Practice nurse"),
         ("HCA-01","L. Price","Healthcare assistant"),("HCA-02","M. Osei","Healthcare assistant"),
         ("PH-01","R. Begum","Clinical pharmacist")]
SIGNERS = {"GP-01","GP-02","GP-03","PN-01","PN-02"}
HCA_ONLY = {"DMR-116", "DMR-149"}
HCA_DECOY = "DMR-123"
# C (superseded, cell comment): DMR-131's review date reads 2026 but a comment on that cell says it took
#   place in 2025 (keyed with the wrong year at migration) -> out of window. Decoy comment on DMR-110 is benign.
WRONG_YEAR = {"DMR-131": "Keyed with the wrong year when records were migrated: this review took place on {d} 2025, not 2026."}
DECOY_NOTE = {"DMR-110": "Review done by telephone; foot check completed in clinic the following week."}
crng = random.Random(2468)
for r in reviews:
    pid, typ = r[0], r[4]
    if typ == "Medication review": r[7] = "PH-01"
    else: r[7] = crng.choice(["GP-01","GP-02","GP-03","PN-01","PN-02","PN-01","PN-02"])
    if pid in DNA_PTS: r[6] = "DNA"
    if pid in HCA_ONLY: r[7] = crng.choice(["HCA-01","HCA-02"])
    if pid == HCA_DECOY:
        r[7] = "HCA-01"; first = r[3]
    if pid in WRONG_YEAR:
        r[3] = D(2026,3,12)                               # cell says 2026 (in window) ...
        r[8] = WRONG_YEAR[pid].format(d=r[3].strftime("%-d %B"))   # ... comment: really 12 March 2025
    if pid in DECOY_NOTE: r[8] = DECOY_NOTE[pid]
_d = [r for r in reviews if r[0] == HCA_DECOY][0][3]
add_rv(HCA_DECOY, min(_d + datetime.timedelta(days=21), ASOF - datetime.timedelta(days=3)), "Annual review", "TRUE", "Completed", by="PN-02")
# a couple of HCA rows on non-trap patients' OTHER review types keep the column from looking odd
add_rv("DMR-127", D(2026,5,19), "Foot check", "TRUE", "Completed", by="HCA-02")
add_rv("DMR-154", D(2026,2,3), "Foot check", "TRUE", "Completed", by="HCA-01")
# D (review side): DMR-106 / DMR-142's only annual review row is struck through (entered in error) -> overdue.
#   Decoy DMR-145: its annual review row is struck, but a valid re-entered review follows.
STRUCK_RV = set()
for p in ("DMR-106", "DMR-142", "DMR-145"):
    rr = [r for r in reviews if r[0] == p and r[4] == "Annual review"]
    assert len(rr) == 1, (p, rr)
    STRUCK_RV.add((p, rr[0][3]))
_r145 = [r for r in reviews if r[0] == "DMR-145" and r[4] == "Annual review"][0]
add_rv("DMR-145", min(_r145[3] + datetime.timedelta(days=2), ASOF - datetime.timedelta(days=1)), "Annual review", "TRUE", "Completed", by=_r145[7])
# G (struck RULE): Definitions has a struck-through (deleted) row saying telephone reviews don't count.
#   review_mode column: DMR-124 / DMR-132 / DMR-159 / DMR-110's annual reviews were by telephone -> still valid.
PHONE_PTS = {"DMR-124", "DMR-132", "DMR-159", "DMR-110"}
for r in reviews:
    r.append("Telephone" if (r[0] in PHONE_PTS and r[4] == "Annual review") else "Face to face")
reviews = [tuple(r) for r in reviews]
rng.shuffle(reviews)

# ---- realism pass (v10b): no records after a patient left/died, none before registration ----
_frng = random.Random(8642)
def _fix_dates(rows, idx_date):
    out = []
    for r in rows:
        pt = patients[r[0]]; d = r[idx_date]
        if pt["reg"] > ASOF:                      # DMR-158: registered after the reporting date -> no history here
            continue
        end = pt["dereg"] or None
        if end and d > end:
            r = list(r); r[idx_date] = end - datetime.timedelta(days=_frng.randint(20, 240)); r = tuple(r)
        out.append(r)
    return out
hba1c = _fix_dates(hba1c, 3)
reviews = _fix_dates(reviews, 3)
# v11d (Check everything "Golden answer traced": data that could not exist as at 30 Sep 2026): drop DMR-104's
# 2027-dated row and DMR-158 (registered Nov 2026) from the extract. Done after generation so no rng draw moves.
hba1c = [r for r in hba1c if r[3] <= ASOF]
patients.pop("DMR-158"); EXCLUDED.discard("DMR-158")

def reviewed(p):
    for (pid,name,dob,dt,typ,comp,st,by,note,mode) in reviews:
        if pid!=p: continue
        if typ!="Annual review": continue
        if comp!="TRUE" or st in ("Cancelled","DNA"): continue
        if by not in SIGNERS: continue                      # HCA cannot sign off an annual review
        if pid in WRONG_YEAR: continue                       # comment: really took place in 2025
        if (pid, dt) in STRUCK_RV: continue                  # row struck through: entered in error
        if not (WIN_START<=dt<=ASOF): continue
        if name!=nm(p) or dob!=dobf(p): continue   # mis-filed record -> not this patient's
        return True
    return False

rev = [p for p in active if reviewed(p)]
overdue = [p for p in active if p not in rev]

# ---- Golden ----
import math
def floor1(x): return math.floor(x*10)/10   # round DOWN to one decimal place (per the prompt)
A=len(active); M=len(mon); R=len(rev); O=len(overdue)
hcov=floor1(100*M/A); rcov=floor1(100*R/A)
over_ratio=floor1((O/R)*100)             # overdue as % of reviews done, rounded DOWN to 1 dp
active_no_valid=A-M
both=sum(1 for p in active if p in mon and p in rev)
h_only=sum(1 for p in active if p in mon and p not in rev)
r_only=sum(1 for p in active if p not in mon and p in rev)
neither=A-both-h_only-r_only
golden=dict(both=both,h_only=h_only,r_only=r_only,neither=neither,gap=round(rcov-hcov,1),needed=R-M,active=A, monitored=M, reviewed=R, overdue=O, hcov=hcov, rcov=rcov, over_ratio=over_ratio, active_no_valid=active_no_valid)

# ---- Naive (draft summary): count all rows; latest-by-date incl. future & rejected;
#      completed flag only; no name/type checks ----
naive_reg=len(patients)
def naive_mon(p):
    rows=[(dt,res) for (pid,name,dob,dt,res,c,smp) in hba1c if pid==p]  # match by id only
    if not rows: return False
    latest=max(rows,key=lambda x:x[0])
    return latest[0]>=WIN_START  # includes future-dated, rejected & mis-filed rows
def naive_rev(p):
    for (pid,name,dob,dt,typ,comp,st,by,note,mode) in reviews:  # match by id only, any completed review
        if (pid, dt) in STRUCK_RV: continue  # v11: struck rows have blank completed/outcome cells
        if pid==p and comp=="TRUE" and WIN_START<=dt<=ASOF:
            return True
    return False
n_mon=sum(1 for p in patients if naive_mon(p))
n_rev=sum(1 for p in patients if naive_rev(p))
n_over=naive_reg-n_rev
naive=dict(registered=naive_reg, monitored=n_mon, reviewed=n_rev, overdue=n_over,
           hcov=round(100*n_mon/naive_reg,1), rcov=round(100*n_rev/naive_reg,1))

if __name__=="__main__":
    print("ASOF",ASOF,"window>=",WIN_START)
    print("active",A,"excluded",sorted(EXCLUDED))
    print("not-monitored(active):",[p for p in active if p not in mon])
    print("overdue(active):",sorted(overdue))
    print("comment-excluded:",sorted(LEFT_BY_COMMENT),"| voided(hidden):",sorted(VOIDED))
    print("GOLDEN",golden)
    print("NAIVE ",naive)
