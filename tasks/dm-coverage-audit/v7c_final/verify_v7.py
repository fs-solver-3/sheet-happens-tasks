"""Independent golden check: reads workbook.xlsx only (+ the letter's stated rule) and recomputes all figures."""
import sys, os, math, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"))
A0, A1 = dt.datetime(2025,10,1), dt.datetime(2026,9,30)
reg = {r[0]: r for r in wb["Register"].iter_rows(min_row=2, values_only=True)}
left = {wb["Register"].cell(c.row,1).value for row in wb["Register"].iter_rows() for c in row if c.comment and "left" in c.comment.text}
active = [p for p, r in reg.items() if r[7] == "Active" and r[6] <= A1 and p not in left]
void = {(r[0], r[1]) for r in wb["Lab corrections"].iter_rows(min_row=4, values_only=True) if r[0]}
eq = {r[1]: r for r in wb["Equipment"].iter_rows(min_row=5, values_only=True) if r[0]}
poc_due = eq["HbA1c analyser (point of care)"][5]
def mine(p, name, dob): return name == f"{reg[p][2]} {reg[p][1]}" and dob == reg[p][3]
def ok_hb(r):
    p, name, dob, smp, d, res, com = r
    return (isinstance(res, (int, float)) and 20 <= res <= 150 and d <= A1 and mine(p, name, dob)
            and (p, d) not in void and not (smp.startswith("POC-") and d > poc_due) and not (smp.endswith("-B") and dt.datetime(2026,7,1) <= d <= dt.datetime(2026,7,31)))
hbws = wb["HbA1c results"]
hb = []
for row in hbws.iter_rows(min_row=2):
    vals = [c.value for c in row]
    if "%" in row[5].number_format and isinstance(vals[5], (int, float)):
        vals[5] = round(10.929 * (vals[5] - 2.15))   # DCCT % -> IFCC mmol/mol
    hb.append(tuple(vals))
mon = {p for p in active if any(r[0]==p and ok_hb(r) and r[4] >= A0 for r in hb)}
rv = [r for r in wb["Reviews"].iter_rows(min_row=2, values_only=True)]
rev = {p for p in active if any(r[0]==p and r[4]=="Annual review" and str(r[5]).upper()=="TRUE" and r[6]=="Completed"
                                and A0 <= r[3] <= A1 and mine(p, r[1], r[2]) for r in rv)}
A, M, R = len(active), len(mon), len(rev)
f = lambda x: math.floor(x*1000+1e-9)/10
print(dict(active=A, monitored=M, reviewed=R, overdue=A-R, hcov=f(M/A), rcov=f(R/A), gap=round(f(R/A)-f(M/A),1),
           no_valid=A-M, needed=R-M, both=len(mon&rev), h_only=len(mon-rev), r_only=len(rev-mon), neither=A-len(mon|rev)))
print("overdue:", sorted(set(active)-rev)); print("not monitored:", sorted(set(active)-mon))
print("images on HbA1c sheet:", len(wb["HbA1c results"]._images), "| hidden:", [s.title for s in wb if s.sheet_state!="visible"])
