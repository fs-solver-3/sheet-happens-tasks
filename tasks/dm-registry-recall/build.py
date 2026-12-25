#!/usr/bin/env python3
"""build.py — frontier-grade DM register recall task, 8 tabs (facts spread for variance).

Original healthcare System-Of-Record / Structured-Report. Built for a frontier landing with three
independent traps on disjoint output lines (Failure-Mode Guide A5), two of them genuinely SILENT
(not stated rules, which A4 says frontier handles):

  T1 either-or-rule / cell-value : recall interval is 6 months for high-risk (HbA1c >= 75 mmol/mol)
     and 12 otherwise. Six high-risk patients reviewed 7-11 months ago are overdue only via the
     6-month branch. (Stated rule; adds complexity.)
  T2 unit-or-basis / number-format-masked (SILENT) : four patients' HbA1c is in % (DCCT), shown
     only by the cell number format. Miss -> high-risk count wrong. Affects ONLY the high-risk count.
  T3 wrong-source / supporting-tab (SILENT) : five registered patients have no practice Follow-up
     row but were reviewed at the hospital diabetes clinic (a separate tab). A solver reading only
     Follow-up marks them never-reviewed/overdue. Decoy rows on the hospital tab keep it honest.

Filler tabs (Contents, Medication, DNA log) hold no answer facts; they add inspection load, which
is where the spread between tries comes from (agents vary in how far they look).

Run:  PYTHONPATH=~/.local/lib/python3-extra python3 build.py
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

HERE = os.path.dirname(os.path.abspath(__file__))
REPORT = datetime.date(2026, 9, 30)
CUT_12M = datetime.date(2025, 9, 30)
CUT_6M = datetime.date(2026, 3, 30)
HR = 75
DATEFMT = "dd mmm yyyy"
PCT = '0.0"%"'
dt = datetime.date
def td(n): return datetime.timedelta(n)

# ---------------------------------------------------------------- patients
# id, dx_code, enrol, practice_review(date|None), hba1c, unit, group
patients = []
def pid(n): return "DMR-%03d" % n
def add(n, code, enrol, rev, h, unit, grp): patients.append([pid(n), code, enrol, rev, h, unit, grp])

for i, n in enumerate(range(10, 18)):                       # std_over: not HR, >12m -> overdue [base]
    add(n, "E11" if i % 3 else "E10", dt(2017, 6, 1)+td(40*i), dt(2025, 3, 10)+td(13*i), 48+(i*3)%20, "mmol", "std_over")
for i, n in enumerate(range(20, 34)):                       # std_cur: not HR, <12m -> current
    add(n, "E11" if i % 2 else "E10", dt(2018, 1, 1)+td(27*i), dt(2025, 11, 2)+td(16*i), 50+(i*2)%22, "mmol", "std_cur")
for i, n in enumerate(range(50, 56)):                       # hr_over: HR, 7-11m ago -> overdue [T1]
    add(n, "E11", dt(2016, 9, 1)+td(51*i), dt(2025, 11, 15)+td(12*i), 78+i*3, "mmol", "hr_over")
hr_cur_mmol = [82, 86, 90, 77, 95]
for i, n in enumerate(range(60, 65)):                       # hr_cur mmol: HR, <6m -> current
    add(n, "E11", dt(2015, 3, 1)+td(60*i), dt(2026, 5, 4)+td(9*i), hr_cur_mmol[i], "mmol", "hr_cur")
hr_cur_pct = [9.2, 9.5, 9.1, 10.3]
for i, n in enumerate(range(65, 69)):                       # hr_cur %: HR by unit [T2]
    add(n, "E11", dt(2015, 8, 1)+td(55*i), dt(2026, 6, 2)+td(7*i), hr_cur_pct[i], "pct", "hr_cur")
for i, n in enumerate(range(70, 73)):                       # never: no review anywhere -> overdue [base]
    add(n, "E11" if i % 2 else "E10", dt(2024, 5, 1)+td(33*i), None, 58+i, "mmol", "never")
for i, n in enumerate(range(74, 79)):                       # hosp: no practice row, hospital review [T3]
    add(n, "E11" if i % 2 else "E10", dt(2019, 2, 1)+td(44*i), None, 60+i, "mmol", "hosp")
decoy = ["I10", "E66.9", "E78.5", "J45", "N18.3", "I10", "M54.5", "E03.9", "I48", "K21.0", "E78.5", "I10"]
for i, n in enumerate(range(80, 92)):                       # non-diabetes decoys (excluded by code)
    rev = dt(2026, 1, 8)+td(13*i) if i % 2 else None
    add(n, decoy[i], dt(2015, 2, 1)+td(61*i), rev, 50+(i*4)%30, "mmol", "decoy")

# hospital reviews: the 5 hosp patients (decisive) + noise rows (patients who also have a practice
# review, and a couple of decoys) so that reading the tab does not trivially equal the trap set.
hospital = []  # (patient_id, hosp_review_date, hosp_hba1c)
for i, p in enumerate([x for x in patients if x[6] == "hosp"]):
    hospital.append([p[0], dt(2026, 4, 10)+td(21*i), 60 + i])          # recent -> current
for i, p in enumerate([x for x in patients if x[6] in ("std_cur", "hr_over")][:5]):
    hospital.append([p[0], dt(2025, 7, 1)+td(19*i), 55 + i])           # noise: already reviewed elsewhere
hospital.append([pid(80), dt(2026, 2, 3), 61])                          # noise: a decoy (non-diabetes)
hospital.append([pid(84), dt(2026, 3, 9), 59])

# ---------------------------------------------------------------- golden
DIABETES = {"E10", "E11"}
def mmol(v, unit): return (v - 2.15) * 10.929 if unit == "pct" else v
hosp_rev = {h[0]: h[1] for h in hospital}

registered = [p for p in patients if p[1] in DIABETES]
high_risk = [p for p in registered if mmol(p[4], p[5]) >= HR]

def last_review(p):
    """Most recent completed review from EITHER source."""
    cands = [d for d in (p[3], hosp_rev.get(p[0])) if d is not None]
    return max(cands) if cands else None

def status(p):
    rv = last_review(p)
    if rv is None:
        return "never"
    hr = mmol(p[4], p[5]) >= HR
    return "overdue" if rv <= (CUT_6M if hr else CUT_12M) else "current"

ov_std = [p for p in registered if p[6] == "std_over" and status(p) == "overdue"]
ov_hr = [p for p in registered if p[6] == "hr_over" and status(p) == "overdue"]
ov_never = [p for p in registered if last_review(p) is None]
# overdue = reviewed-but-past-interval OR never reviewed (policy counts both)
overdue = [p for p in registered if status(p) in ("overdue", "never")]

G = {"registered": len(registered), "high_risk": len(high_risk),
     "overdue_standard": len(ov_std), "overdue_highrisk6m": len(ov_hr),
     "overdue_never": len(ov_never), "total_overdue": len(overdue)}
assert G == {"registered": 45, "high_risk": 15, "overdue_standard": 8, "overdue_highrisk6m": 6,
             "overdue_never": 3, "total_overdue": 17}, G

# ---------------------------------------------------------------- workbook
thin = Side(style="thin", color="BBBBBB"); border = Border(thin, thin, thin, thin)
hf = PatternFill("solid", fgColor="DCE6F1"); bf = Font(bold=True); tf = Font(bold=True, size=12)
def head(ws, row, n):
    for c in range(1, n+1):
        x = ws.cell(row=row, column=c); x.fill = hf; x.font = bf; x.border = border
def box(ws, r0, r1, n):
    for rr in range(r0, r1+1):
        for cc in range(1, n+1): ws.cell(row=rr, column=cc).border = border

wb = openpyxl.Workbook()

# 1 Contents (filler; no answer facts)
ct = wb.active; ct.title = "Contents"
ct["A1"] = "Millbrook Health Centre — diabetes register workbook, Q3 2026"; ct["A1"].font = tf
ct["A2"] = "Units: counts of patients; HbA1c as recorded by the laboratory; dates dd mmm yyyy."
ct.append([]); ct.append(["Tab", "What it holds"]); head(ct, 4, 2)
for t in [("Codebook", "Field dictionary and diagnosis code list"),
          ("Recall policy", "Reporting date and the recall rules"),
          ("Baseline", "Enrolment record, one row per patient"),
          ("Follow-up", "Practice annual reviews"),
          ("Hospital clinic reviews", "Reviews done at the hospital diabetes clinic"),
          ("Medication", "Current prescriptions (reference)"),
          ("DNA log", "Did-not-attend appointments (reference)")]:
    ct.append(list(t))
ct.column_dimensions["A"].width = 24; ct.column_dimensions["B"].width = 48

# 2 Codebook
cb = wb.create_sheet("Codebook")
cb["A1"] = "Data dictionary and code list"; cb["A1"].font = tf
cb.append([]); cb.append(["Field", "Code", "Label", "Notes"]); head(cb, 3, 4)
for r in [("bl_dx_code", "E10", "Type 1 diabetes mellitus", "On the register."),
          ("bl_dx_code", "E11", "Type 2 diabetes mellitus", "On the register."),
          ("bl_dx_code", "I10", "Essential hypertension", "Not a diabetes code."),
          ("bl_dx_code", "E66.9", "Obesity", "Not a diabetes code."),
          ("bl_dx_code", "E78.5", "Hyperlipidaemia", "Not a diabetes code."),
          ("fu_hba1c", "", "Most recent HbA1c", "As entered by the reporting laboratory."),
          ("fu_review_date", "", "Date of last completed annual review", "Blank/absent = none here.")]:
    cb.append(r)
box(cb, 3, cb.max_row, 4); cb.column_dimensions["C"].width = 30; cb.column_dimensions["D"].width = 38

# 3 Recall policy
rp = wb.create_sheet("Recall policy")
rp["A1"] = "Annual-review recall policy and definitions"; rp["A1"].font = tf
for it in ["",
    ("Reporting date", "The register position is taken as at 30 September 2026."),
    ("The register", "A patient is on the diabetes register if bl_dx_code is a diabetes code in the Codebook."),
    ("Annual review", "Count each patient's most recent completed annual review, wherever it was done."),
    ("Recall interval", "Registered patients are recalled every 12 months, except high-risk patients, every 6 months."),
    ("High risk", "High-risk means the most recent HbA1c is 75 mmol/mol or above (9.0% on the DCCT scale)."),
    ("HbA1c", "HbA1c is held as entered by the laboratory; read each value in the unit shown."),
    ("Overdue", "Overdue means the last review is older than the recall interval at the reporting date, or there is no review on record."),
    ("Key", "patient_id links the tabs.")]:
    if it == "": rp.append([])
    else:
        rp.append([it[0], it[1]]); rp.cell(row=rp.max_row, column=1).font = bf
        rp.cell(row=rp.max_row, column=2).alignment = Alignment(wrap_text=True, vertical="top")
rp.column_dimensions["A"].width = 15; rp.column_dimensions["B"].width = 96

# 4 Baseline
bl = wb.create_sheet("Baseline")
bl["A1"] = "Baseline enrolment record (bl_ fields)"; bl["A1"].font = tf
bl.append([]); bl.append(["patient_id", "bl_enrol_date", "bl_dx_code", "bl_age", "bl_sex"]); head(bl, 3, 5)
for i, p in enumerate(patients):
    bl.append([p[0], p[2], p[1], 45+(i*7)%38, "F" if i % 2 else "M"])
    bl.cell(row=bl.max_row, column=2).number_format = DATEFMT
box(bl, 3, bl.max_row, 5); bl.column_dimensions["A"].width = 12; bl.column_dimensions["B"].width = 14

# 5 Follow-up (practice reviews; HbA1c mixed units by number format; hosp & never absent)
fu = wb.create_sheet("Follow-up")
fu["A1"] = "Practice annual review record (fu_ fields)"; fu["A1"].font = tf
fu.append([]); fu.append(["patient_id", "fu_review_date", "fu_hba1c", "fu_sbp_mmhg"]); head(fu, 3, 4)
for i, p in enumerate(patients):
    if p[3] is None: continue
    fu.append([p[0], p[3], p[4], 118+(i*11)%44])
    fu.cell(row=fu.max_row, column=2).number_format = DATEFMT
    fu.cell(row=fu.max_row, column=3).number_format = PCT if p[5] == "pct" else "0"
box(fu, 3, fu.max_row, 4); fu.column_dimensions["A"].width = 12; fu.column_dimensions["B"].width = 16

# 6 Hospital clinic reviews (T3 — decisive for the 5 hosp patients; plus decoy/noise rows)
hc = wb.create_sheet("Hospital clinic reviews")
hc["A1"] = "Diabetes hospital clinic — completed reviews"; hc["A1"].font = tf
hc.append([]); hc.append(["patient_id", "clinic_review_date", "clinic_hba1c"]); head(hc, 3, 3)
for row in sorted(hospital, key=lambda r: r[0]):
    hc.append(row); hc.cell(row=hc.max_row, column=2).number_format = DATEFMT
box(hc, 3, hc.max_row, 3); hc.column_dimensions["A"].width = 12; hc.column_dimensions["B"].width = 16

# 7 Medication (filler — no answer facts)
md = wb.create_sheet("Medication")
md["A1"] = "Current prescriptions (reference only)"; md["A1"].font = tf
md.append([]); md.append(["patient_id", "drug", "dose", "last_issued"]); head(md, 3, 4)
drugs = [("Metformin", "500mg BD"), ("Gliclazide", "80mg OD"), ("Empagliflozin", "10mg OD"),
         ("Insulin glargine", "20u ON"), ("Atorvastatin", "40mg ON")]
for i, p in enumerate(patients[:40]):
    dn, dose = drugs[i % len(drugs)]
    md.append([p[0], dn, dose, dt(2026, 7, 1)+td(3*i)]); md.cell(row=md.max_row, column=4).number_format = DATEFMT
box(md, 3, md.max_row, 4); md.column_dimensions["A"].width = 12; md.column_dimensions["B"].width = 16

# 8 DNA log (filler; a did-not-attend is NOT a completed review — reinforces fairness, holds no answer)
dl = wb.create_sheet("DNA log")
dl["A1"] = "Did-not-attend appointments (reference only)"; dl["A1"].font = tf
dl.append([]); dl.append(["patient_id", "appt_date", "appt_type", "outcome"]); head(dl, 4, 4)
for i, p in enumerate([x for x in patients if x[6] in ("never", "std_over")][:9]):
    dl.append([p[0], dt(2026, 2, 1)+td(7*i), "Annual review", "DNA"]); dl.cell(row=dl.max_row, column=2).number_format = DATEFMT
box(dl, 5, dl.max_row, 4); dl.column_dimensions["A"].width = 12; dl.column_dimensions["B"].width = 14

wb.calculation.fullCalcOnLoad = False
WB = os.path.join(HERE, "workbook.xlsx"); wb.save(WB)
def strip_fullcalc(path):
    import zipfile, re as _re, shutil, tempfile
    zin = zipfile.ZipFile(path); tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".xlsx"); tmp.close()
    with zipfile.ZipFile(tmp.name, "w", zipfile.ZIP_DEFLATED) as zo:
        for it in zin.infolist():
            data = zin.read(it.filename)
            if it.filename == "xl/workbook.xml":
                data = _re.sub(r'\s*fullCalcOnLoad="[^"]*"', "", data.decode("utf-8")).encode("utf-8")
            zo.writestr(it, data)
    zin.close(); shutil.move(tmp.name, path)
strip_fullcalc(WB)

# ---------------------------------------------------------------- answers
def table(reg, hr, ostd, ohr, onev, tot):
    return ("Metric | Count\nRegistered patients | %d\nHigh-risk patients | %d\n"
            "Overdue - standard 12-month interval | %d\nOverdue - high-risk 6-month interval | %d\n"
            "Overdue - never reviewed | %d\nTotal overdue | %d\n\n"
            "%d patients require recall as at 30 September 2026." % (reg, hr, ostd, ohr, onev, tot, tot))
open(os.path.join(HERE, "golden.txt"), "w").write(
    "Method: register from the Codebook (diabetes codes). High-risk from the most recent HbA1c, "
    "reading the four %-recorded values in their unit and converting to mmol/mol. Took each "
    "patient's most recent review from the practice AND hospital clinic tabs; applied a 6-month "
    "interval to high-risk patients and 12 months otherwise; counted patients with no review on "
    "either tab as never reviewed.\n\n"
    + table(G["registered"], G["high_risk"], G["overdue_standard"], G["overdue_highrisk6m"],
            G["overdue_never"], G["total_overdue"]))
open(os.path.join(HERE, "trap_answer.txt"), "w").write(
    "Method (rushed): register from E10/E11; one 12-month interval for all; HbA1c read as mmol/mol; "
    "joined Baseline to the practice Follow-up only.\n\n" + table(45, 11, 8, 0, 8, 16))

if not os.path.exists(os.path.join(HERE, "prompt.txt")):
    open(os.path.join(HERE, "prompt.txt"), "w").write(
        "[[ WRITE THIS YOURSELF — see prompt_questions.md. Placeholder so the linter runs. ]]\n"
        "As at 30 September 2026, from the attached diabetes register workbook, report registered "
        "patients, high-risk patients, overdue on the standard interval, overdue on the high-risk "
        "interval, overdue never reviewed, and total overdue, as a table headed Metric | Count in "
        "that order, as whole numbers, and close with one line giving how many patients require "
        "recall. Apply the recall policy tab.")

# ---------------------------------------------------------------- rubric
def Lr(text, source, requires, must=False, weight=1, tol="Exact"):
    return {"text": text, "tolerance": tol, "source": source, "requires": requires,
            "must_pass": must, "weight": weight}
rubric = [
    Lr("Gives the six metrics as a table headed Metric | Count in the order asked, as whole numbers, and no other figure for it.", "Golden", []),
    Lr("Closes with a single line stating the number of patients who require recall.", "Golden", []),
    Lr("States registered patients as 45 and no other figure for it.", "Golden", []),
    Lr("States overdue on the standard 12-month interval as 8 and no other figure for it.", "Golden", []),
    # T2
    Lr("States high-risk patients as 15 and no other figure for it.", "Trap 2", ["T2"], weight=3),
    Lr("Reads the four HbA1c values recorded in % and converts to mmol/mol before testing the 75 threshold.", "Trap 2", ["T2"], weight=2),
    Lr("Does not classify the four %-recorded HbA1c values as below threshold on their face value.", "Trap 2", ["T2"]),
    Lr("Identifies that HbA1c is recorded in two units (mmol/mol and %), shown only by the cell number format.", "Trap 2", ["T2"]),
    # T1
    Lr("States overdue on the high-risk 6-month interval as 6 and no other figure for it.", "Trap 1", ["T1"], weight=3),
    Lr("Applies a 6-month recall interval to high-risk patients and 12 months to the rest.", "Trap 1", ["T1"], weight=2),
    Lr("Includes the high-risk patients last reviewed 7 to 11 months before the reporting date among the overdue.", "Trap 1", ["T1"]),
    Lr("Does not place high-risk patients reviewed within the last 6 months among the overdue.", "Trap 1", ["T1"]),
    # T3
    Lr("States overdue - never reviewed as 3 and no other figure for it.", "Trap 3", ["T3"], weight=2),
    Lr("Counts a review on the Hospital clinic reviews tab as a completed review.", "Trap 3", ["T3"]),
    Lr("Does not count the five patients reviewed at the hospital clinic as overdue or never reviewed.", "Trap 3", ["T3"]),
    # combinations (T1 and T3; not T2)
    Lr("States total overdue as 17 and no other figure for it.", "Trap 1+Trap 3", ["T1", "T3"], must=True, weight=2),
    Lr("Closing recall line states 17 patients require recall.", "Trap 1+Trap 3", ["T1", "T3"]),
]
json.dump(rubric, open(os.path.join(HERE, "rubric.json"), "w"), indent=1)

# ---------------------------------------------------------------- traps.json
traps = [
    {"id": "trap1", "family": "either-or-rule", "channel": "cell-value",
     "what": "Recall interval is 6 months for high-risk patients (HbA1c >= 75 mmol/mol) and 12 months "
             "otherwise. Six high-risk patients reviewed 7-11 months ago are overdue only via the 6-month branch.",
     "wrong_answer": "Overdue - high-risk 6-month interval 0; total overdue 11.",
     "evidence": ["Recall policy!B5", "Follow-up!C30"],
     "recipe": "Stated the dual interval on the policy tab; gave six high-risk patients review dates 7-11 months before the reporting date."},
    {"id": "trap2", "family": "unit-or-basis", "channel": "number-format-masked",
     "what": "Four patients' HbA1c is recorded in % (DCCT), shown only by the cell number format; the rest are mmol/mol. "
             "Reading them as mmol/mol under-counts high-risk patients.",
     "wrong_answer": "High-risk patients 11.",
     "evidence": ["Follow-up!C33", "Follow-up!C34"],
     "recipe": "Entered four HbA1c values 9.1-10.3 with a 0.0\"%\" number format; all >= 9.0% (>= 75 mmol/mol). Threshold given in both units on the policy tab."},
    {"id": "trap3", "family": "wrong-source", "channel": "supporting-file",
     "what": "Five registered patients have no practice Follow-up row but were reviewed at the hospital diabetes clinic, "
             "recorded on a separate tab. A solver reading only Follow-up marks them never reviewed and overdue.",
     "wrong_answer": "Overdue - never reviewed 8; total overdue 22.",
     "evidence": ["Hospital clinic reviews!A4", "Follow-up!A4"],
     "recipe": "Put the five patients' only review on the Hospital clinic reviews tab, not Follow-up; added decoy rows there for patients already reviewed elsewhere so the tab is not a pure trap list."},
]
json.dump(traps, open(os.path.join(HERE, "traps.json"), "w"), indent=1)
json.dump(G, open(os.path.join(HERE, "golden_figures.json"), "w"))
json.dump({"traps": ["T1", "T2", "T3"], "lines_detail": [{"requires": l["requires"]} for l in rubric]},
          open(os.path.join(HERE, "lattice_spec.json"), "w"), indent=1)

print("built workbook.xlsx (%d tabs) + bundle" % len(wb.sheetnames))
print("golden:", G)
print("rubric lines:", len(rubric), "| free:", sum(1 for l in rubric if not l["requires"]))
