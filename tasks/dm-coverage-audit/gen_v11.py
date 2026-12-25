"""v11 (reviewer send-back round 1): prompt asks for a per-patient table; rubric lines 16-39 become facts in it."""
import json, os, re, csv, io
H = os.path.dirname(os.path.abspath(__file__)); P = lambda f: os.path.join(H, f)
PT = json.load(open(P("patient_table.json")))
G, T = PT["golden"], PT["trap"]
gd = {r[0]: r for r in G["rows"]}

# ---- prompt: one sentence added to the user's last paragraph ----
pr = open(P("prompt.md")).read()
OLD = "Could you please provide all of the above data in a table in your reply?"
NEW = (OLD + " Below it, please add a second table listing every active patient with the date of their most recent "
       "valid HbA1c and the date of their most recent completed annual review within the period (write \"none\" if there isn't one).")
if NEW not in pr: pr = pr.replace(OLD, NEW); assert NEW in pr
open(P("prompt.md"), "w").write(pr)

LONG0 = None
LONG = {"Jan":"January","Feb":"February","Mar":"March","Apr":"April","May":"May","Jun":"June","Jul":"July","Aug":"August","Sep":"September","Oct":"October","Nov":"November","Dec":"December"}
def longd(s): d, m, y = s.split(); return f"{d} {LONG[m]} {y}"
def ptable(rows):
    return "\n".join(["Patient | Most recent valid HbA1c | Most recent completed annual review"] + [f"{p} | {longd(h) if h != 'none' else h} | {longd(r) if r != 'none' else r}" for p, h, r in rows])

# ---- golden: insert the patient table right under the figures table ----
ref = open(P("reference.md")).read()
ref = re.sub(r"\nPatient \| Most recent valid HbA1c.*?\n\n", "\n", ref, flags=re.S)       # idempotent
anchor = "Completed review only (no valid HbA1c) | 13\n"
ref = ref.replace(anchor, anchor + "\n" + ptable(G["rows"]) + "\n", 1)
ref = ref.replace("DMR-112 (a haemolysed sample, not reportable)", "DMR-112 (its June 2026 sample has no result recorded)")
ref = ref.replace("DMR-125 (5 mmol/mol, an out-of-range data error; that cell is in the general format, so it reads 5 mmol/mol, not a percent)",
                  "DMR-125 (5 mmol/mol; the lab note beside it says it is below the reportable range, a transcription error and not a valid result)")
ref = ref.replace("- DMR-106's and DMR-142's only annual review rows are struck through, so they are overdue. DMR-145's struck row is followed by a valid re-entered review, so it counts.",
                  "- DMR-106's and DMR-142's only annual review rows are struck through, with the completed and outcome cells left blank, so they are overdue. DMR-145's struck row is followed by a valid re-entered review, so it counts.")
NOTE = "- DMR-107's 8.0% HbA1c of 3 July 2026 and DMR-148's 9.8% HbA1c of 9 March 2026 are also valid results recorded in percent units (about 64 and 84 mmol/mol). Both are monitored.\n"
if NOTE not in ref and "- DMR-130 is not on the active register" in ref:
    k = ref.index("- DMR-130 is not on the active register")
    ref = ref[:k] + NOTE + ref[k:]
open(P("reference_full.md"), "w").write(ref) if "Why the figures differ" in ref else None
# v11c (Check everything "Golden answer fits the prompt"): the golden stops after the patient table
lines = ref.split("\n"); hdr = lines.index("Patient | Most recent valid HbA1c | Most recent completed annual review")
end = hdr + 1
while end < len(lines) and lines[end].startswith("DMR-"): end += 1
ref = "\n".join(lines[:end]) + "\n\nDMR-130 is not in the table: a comment on its status cell records that the patient left the practice on 5 September 2026, so it is not an active patient.\n"
open(P("reference.md"), "w").write(ref)

# ---- trap answer: the naive solver's figures + table ----
f = T["figures"]
ta = f"""Reporting date: 30 September 2026. 12-month window 1 October 2025 to 30 September 2026.

Metric | Value
Active patients | {f['active']}
Active patients with a valid HbA1c (last 12 months) | {f['monitored']}
Patients with a completed annual review (last 12 months) | {f['reviewed']}
Overdue for review | {f['overdue']}
HbA1c coverage % | {f['hcov']}
Review coverage % | {f['rcov']}
Lower coverage rate | HbA1c coverage
Percentage points below review coverage | {f['gap']}
Active patients with no valid HbA1c (last 12 months) | {f['no_valid']}
No valid HbA1c compared with overdue for review | More ({f['no_valid']} against {f['overdue']})
Additional active patients with a valid HbA1c needed to match review coverage | {f['needed']}
Valid HbA1c and completed review | {f['both']}
Valid HbA1c only (no completed review) | {f['h_only']}
Completed review only (no valid HbA1c) | {f['r_only']}

{ptable(T['rows'])}

Point-of-care results aren't accepted and telephone reviews don't count, per the Definitions tab. The 6.9, 7.6, 8.0 and 9.8 readings are impossible as mmol/mol, so DMR-107, DMR-111, DMR-143 and DMR-148 have no valid HbA1c.
"""
assert f["no_valid"] > f["overdue"]
open(P("trap_answer.md"), "w").write(ta)

# ---- rubric lines 16-39 -> facts in the patient table ----
spec = json.load(open(P("rubric_spec.json")))
def hb(p): v = gd[p][1]; return f"Patient table shows no valid HbA1c (none) for {p}." if v == "none" else f"Patient table shows {p}'s most recent valid HbA1c as {longd(v)}."
def rv(p): v = gd[p][2]; return f"Patient table shows no completed annual review (none) for {p}." if v == "none" else f"Patient table shows {p}'s most recent completed annual review as {longd(v)}."
NEWTXT = {7: rv("DMR-123"), 8: hb("DMR-146"),
          16: hb("DMR-114"), 17: hb("DMR-138"), 18: hb("DMR-147"),
          19: "Leaves DMR-130 out of the patient table, as it is not an active patient.",
          20: hb("DMR-135"), 21: hb("DMR-126"), 22: rv("DMR-105"), 23: hb("DMR-111"), 24: hb("DMR-143"),
          25: hb("DMR-122"), 26: hb("DMR-156"), 27: rv("DMR-103"), 28: rv("DMR-139"), 29: rv("DMR-116"), 30: rv("DMR-149"),
          31: rv("DMR-131"), 32: rv("DMR-106"), 33: rv("DMR-142"), 34: hb("DMR-120"), 35: hb("DMR-155"),
          36: hb("DMR-100"), 37: hb("DMR-151"), 38: rv("DMR-124"), 39: rv("DMR-159"),
          40: hb("DMR-107"), 41: hb("DMR-148")}
while len(spec) < 41: spec.append({"text": "", "type": "trap", "trap": "6" if len(spec) == 39 else "7"})   # v11b
for i, t in NEWTXT.items(): spec[i-1]["text"] = t
spec[8]["text"] = "States that HbA1c coverage is the lower of the two rates, 1.9 percentage points below review coverage."   # v11d: rubric alignment
json.dump(spec, open(P("rubric_spec.json"), "w"), indent=1)
json.dump({"criteria": [c["text"] for c in spec]}, open(P("rubric.json"), "w"), indent=1)

# ---- mirror scorer lines 16-39 ----
ms = json.load(open(P("mirror_score.json")))
NONE = r"(?:none|[—–-]{1,2}|n/?a|no valid[^|\n]*|not (?:valid|counted)[^|\n]*)"
ROW = lambda p: r"(?im)^\|?(?:\s*\d+\s*\|)?\s*\**" + p + r"\**\s*\|(?:\s*[A-Za-z][A-Za-z .'-]*\|)?"
def datepat(s):
    d, m, y = s.split(); mm = list(LONG).index(m) + 1
    return rf"(?:0?{d} {m}(?:{LONG[m][3:]})? {y}|{y}-{mm:02d}-{int(d):02d}|{int(d):02d}/{mm:02d}/{y})"
def mline(i):
    t = NEWTXT[i]; p = re.search(r"DMR-\d+", t).group(0)
    if i == 19: return {"absent": ROW(p), "text": "DMR-130 not in table"}
    col = 1 if "HbA1c" in t else 2
    v = gd[p][col]; cell = rf"\s*\**{NONE if v == 'none' else datepat(v)}"
    pat = ROW(p) + (cell if col == 1 else r"[^|\n]*\|" + cell)
    return {"present": pat, "text": f"{p} {'HbA1c' if col == 1 else 'review'} {v}"}
while len(ms["lines"]) < 41: ms["lines"].append({})
for i in [7, 8] + list(range(16, 42)): ms["lines"][i-1] = mline(i)
ms["task"] = "DM coverage audit v11d (Millbrook, Q3 2026) — 39 rubric lines; 16-39 are facts in the per-patient table"
json.dump(ms, open(P("mirror_score.json"), "w"), indent=1)
print("ok", len(spec), "lines")
