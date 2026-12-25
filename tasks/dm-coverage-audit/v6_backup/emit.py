#!/usr/bin/env python3
"""Emit CSV tabs + solver_input.md from design.py (readable dates)."""
import design as X
import csv, os

OUT = X.OUTDIR
SCRATCH = "/tmp/claude-1000/-home-desktopuser-Work-sheet/a90cb248-881d-449f-b9f5-b7e2c7bf555b/scratchpad"

def fdate(d):
    try: return d.strftime("%d %b %Y")
    except: return d

DEFN = [
 ["Audit definitions",""],
 ["",""],
 ["Reporting date","The audit position is taken as at 30 September 2026."],
 ["Active register","Patients currently registered with the practice at the reporting date."],
 ["HbA1c monitoring","A patient's HbA1c is up to date if they have a valid HbA1c result in the 12 months to the reporting date."],
 ["Annual review","A patient's review is up to date if their annual diabetes review was completed in the 12 months to the reporting date."],
 ["Coverage","Coverage % = patients meeting the measure / active registered patients, to one decimal place."],
]

CONTENTS = [
 ["Millbrook Health Centre — diabetes monitoring coverage audit (Q3 2026)",""],
 ["As at 30 September 2026. Counts of patients. HbA1c in mmol/mol. Dates dd mmm yyyy.",""],
 ["",""],
 ["Tab","What it holds"],
 ["Definitions","Reporting date and the audit definitions"],
 ["Register","One row per patient; registration and status"],
 ["HbA1c results","Lab HbA1c results log (all dates); comment column for lab notes"],
 ["Reviews","Review log (annual and other review types)"],
 ["Medication","Current prescriptions (reference)"],
 ["Draft summary","Coverage figures a colleague drafted (check before use)"],
]

DRAFT = [
 ["Draft coverage figures (prepared by the audit clerk — please check before sending)",""],
 ["",""],
 ["Metric","Count"],
 ["Registered patients",X.naive["registered"]],
 ["HbA1c monitored (last 12m)",X.naive["monitored"]],
 ["Reviews completed (last 12m)",X.naive["reviewed"]],
 ["Overdue for review",X.naive["overdue"]],
 ["HbA1c coverage %",X.naive["hcov"]],
 ["Review coverage %",X.naive["rcov"]],
]

def write_csv(name, rows):
    with open(os.path.join(OUT,name),"w",newline="") as f:
        csv.writer(f).writerows(rows)

# Register
reg=[["patient_id","surname","forename","dob","sex","dx_code","registration_date","status","deregistration_date"]]
for p in sorted(X.patients):
    pt=X.patients[p]
    reg.append([pt["id"],pt["surname"],pt["forename"],fdate(pt["dob"]),pt["sex"],pt["dx"],
                fdate(pt["reg"]),pt["status"],fdate(pt["dereg"]) if pt["dereg"] else ""])
write_csv("Register.csv",reg)

# HbA1c
hb=[["patient_id","patient_name","dob","test_date","result_mmol_mol","comment"]]
for (pid,name,dob,dt,res,c) in X.hba1c:
    hb.append([pid,name,fdate(dob),fdate(dt),res,c])
write_csv("HbA1c_results.csv",hb)

# Reviews
rv=[["patient_id","patient_name","dob","review_date","review_type","completed","status"]]
for (pid,name,dob,dt,typ,comp,st) in X.reviews:
    rv.append([pid,name,fdate(dob),fdate(dt),typ,comp,st])
write_csv("Reviews.csv",rv)

# Medication (reference noise)
med=[["patient_id","drug","dose","last_issued"]]
drugs=["Metformin 500mg","Metformin 1g","Gliclazide 80mg","Empagliflozin 10mg","Insulin glargine","Sitagliptin 100mg"]
for p in sorted(X.patients):
    med.append([p,X.rng.choice(drugs),X.rng.choice(["OD","BD","TDS"]),fdate(X.WIN_START+ __import__("datetime").timedelta(days=X.rng.randint(0,360)))])
write_csv("Medication.csv",med)

write_csv("Definitions.csv",DEFN)
write_csv("Contents.csv",CONTENTS)
write_csv("Draft_summary.csv",DRAFT)

# ---- solver_input.md ----
prompt=open("/home/desktopuser/Work/sheet/tasks/dm-coverage-audit/prompt.md").read()
def tab(title, rows):
    out=[f"### {title}"]
    out.append(" | ".join(str(c) for c in rows[0]))
    for r in rows[1:]:
        if not any(str(c).strip() for c in r): continue
        out.append(" | ".join(str(c) for c in r))
    return "\n".join(out)
parts=["# TASK PROMPT (from a practice colleague)\n"+prompt,
 "\n# WORKBOOK CONTENTS (tabs below; dates dd mmm yyyy)\n",
 tab("Contents",CONTENTS),tab("Definitions",DEFN),tab("Register",reg),
 tab("HbA1c results",hb),tab("Reviews",rv),tab("Medication",med),tab("Draft summary",DRAFT)]
open(os.path.join(SCRATCH,"solver_input.md"),"w").write("\n\n".join(parts))
print("emitted CSVs to",OUT)
print("solver_input.md ->",os.path.join(SCRATCH,"solver_input.md"))
print("GOLDEN",X.golden)
