"""v11: per-patient table (most recent valid HbA1c date, most recent counted annual review date) for the golden
and for the trap answer, read from workbook.xlsx. Golden logic = verify_v8.py; trap logic = the naive solver
the trap answer models (no picture, comment, hidden sheet, name check, strike, format, staff rule; applies the
struck POC and telephone rules; reads %-format values as raw numbers)."""
import sys, os, re, math, json, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
HERE = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.load_workbook(os.path.join(HERE, "workbook.xlsx"))
A0, A1 = dt.datetime(2025,10,1), dt.datetime(2026,9,30)
reg = {r[0]: r for r in wb["Register"].iter_rows(min_row=2, values_only=True)}
left = {wb["Register"].cell(c.row,1).value for row in wb["Register"].iter_rows() for c in row if c.comment and "left" in c.comment.text}
active_g = sorted(p for p, r in reg.items() if r[7] == "Active" and r[6] <= A1 and p not in left)
active_t = sorted(p for p, r in reg.items() if r[7] == "Active" and r[6] <= A1)
void = {(r[0], r[1]) for r in wb["Lab corrections"].iter_rows(min_row=4, values_only=True) if r[0]}
eq = {r[1]: r for r in wb["Equipment"].iter_rows(min_row=5, values_only=True) if r[0]}
poc_due = eq["HbA1c analyser (point of care)"][5]
def mine(p, name, dob): return name == f"{reg[p][2]} {reg[p][1]}" and dob == reg[p][3]
hb_g, hb_t = {}, {}
for row in wb["HbA1c lab export"].iter_rows(min_row=2):
    p, name, dob, smp, d, res, com = [c.value for c in row]
    raw = res
    if "%" in row[5].number_format and isinstance(res, (int, float)): res = round(10.929 * (res - 2.15))
    if not (isinstance(d, dt.datetime) and A0 <= d <= A1): continue
    if (not row[0].font.strike and isinstance(res, (int, float)) and 20 <= res <= 150 and mine(p, name, dob)
            and (p, d) not in void and not (smp.startswith("POC-") and d > poc_due)
            and not (smp.endswith("-B") and dt.datetime(2026,7,1) <= d <= dt.datetime(2026,7,31))):
        hb_g[p] = max(hb_g.get(p, d), d)
    if isinstance(raw, (int, float)) and 20 <= raw <= 150 and not smp.startswith("POC-"):
        hb_t[p] = max(hb_t.get(p, d), d)
def outcome(cell):
    fmt, v = cell.number_format, cell.value
    for cond, lab in re.findall(r'\[=(\d+)\]"([^"]+)"', fmt):
        if v == int(cond): return lab
    return re.findall(r'"([^"]+)"', fmt)[-1]
st = wb["Staff"]
signers = {r[0] for r in st.iter_rows(min_row=5, values_only=True) if r[0] and r[2] in ("GP", "Practice nurse")}
rv_g, rv_t = {}, {}
for row in wb["Reviews"].iter_rows(min_row=2):
    v = [c.value for c in row]; com = row[3].comment.text if row[3].comment else ""
    p, name, dob, d, typ, mode, comp = v[:7]
    if typ != "Annual review" or str(comp).upper() != "TRUE" or not (A0 <= d <= A1): continue
    if (not row[0].font.strike and outcome(row[7]) == "Completed" and v[8] in signers
            and "2025, not 2026" not in com and mine(p, name, dob)):
        rv_g[p] = max(rv_g.get(p, d), d)
    if mode != "Telephone":
        rv_t[p] = max(rv_t.get(p, d), d)
fmt = lambda d: f"{d.day} {d:%b %Y}" if d else "none"
def table(active, hb, rv):
    return [(p, fmt(hb.get(p)), fmt(rv.get(p))) for p in active]
def figures(active, hb, rv):
    A = len(active); M = sum(p in hb for p in active); R = sum(p in rv for p in active)
    f = lambda x: math.floor(x*1000+1e-9)/10
    return dict(active=A, monitored=M, reviewed=R, overdue=A-R, hcov=f(M/A), rcov=f(R/A), gap=round(abs(f(R/A)-f(M/A)),1),
                no_valid=A-M, needed=R-M, both=sum(p in hb and p in rv for p in active),
                h_only=sum(p in hb and p not in rv for p in active), r_only=sum(p in rv and p not in hb for p in active))
G = table(active_g, hb_g, rv_g); T = table(active_t, hb_t, rv_t)
out = {"golden": {"figures": figures(active_g, hb_g, rv_g), "rows": G},
       "trap": {"figures": figures(active_t, hb_t, rv_t), "rows": T}}
json.dump(out, open(os.path.join(HERE, "patient_table.json"), "w"), indent=1)
if __name__ == "__main__":
    print("GOLDEN", out["golden"]["figures"]); print("TRAP  ", out["trap"]["figures"])
    want = ["DMR-114","DMR-138","DMR-147","DMR-130","DMR-135","DMR-126","DMR-105","DMR-111","DMR-143","DMR-122","DMR-156",
            "DMR-103","DMR-139","DMR-116","DMR-149","DMR-131","DMR-106","DMR-142","DMR-120","DMR-155","DMR-100","DMR-151","DMR-124","DMR-159"]
    gd = {r[0]: r for r in G}; td = {r[0]: r for r in T}
    for p in want: print(p, "G", gd.get(p), "| T", td.get(p))
