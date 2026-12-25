"""Re-derive the golden answer from workbook.xlsx alone (+ the sign-off picture, transcribed)."""
import sys, os, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
H = os.path.dirname(os.path.abspath(__file__))
wb = openpyxl.load_workbook(os.path.join(H, "workbook.xlsx"))
census = wb["Read me"]["B4"].value.date()
po = wb["Access policy"]
struck = {po.cell(r, 1).value for r in range(4, po.max_row + 1) if po.cell(r, 3).font and po.cell(r, 3).font.strike}
ptl = [r for r in wb["PTL"].iter_rows(min_row=2, values_only=True) if r[0]]
STOP = {"30", "32", "34", "35", "36"}
def nhs_ok(n):
    d = [int(c) for c in n if c.isdigit()]; c = 11 - sum(x * (10 - i) for i, x in enumerate(d[:9])) % 11
    return (0 if c == 11 else c) == d[9]
byname = {}
for q in ptl: byname.setdefault((q[2], str(q[3]), q[6]), set()).add(q[1])
first = {}
stops = {}   # (nhs, spec) -> earliest stop date on/before census
ws_o = wb["Outcomes"]
for row in ws_o.iter_rows(min_row=2):
    r = [c.value for c in row]
    if row[4].comment and "keyed in error" in row[4].comment.text.lower(): continue   # validation comment reverses the outcome
    if r[0] and not nhs_ok(r[1]):
        c = byname.get((r[6], str(r[2]), r[7]), set())
        if len(c) == 1 and sorted(next(iter(c))) == sorted(r[1]): r[1] = next(iter(c))
    if r[0] and str(r[4]) == "10": first.setdefault((r[1], str(r[2])), []).append(r[3].date())
    if r[0] and str(r[4]) in STOP and r[3].date() <= census:
        k = (r[1], str(r[2])); stops[k] = min(stops.get(k, r[3].date()), r[3].date())
rebook = {(r[0], str(r[2])): r[4].date() for r in wb["Rebooking log"].iter_rows(min_row=2, values_only=True)
          if r[0] and not any(x < r[3].date() for x in first.get((r[0], str(r[2])), []))}
import design as X
SIGNOFF = {p["id"] for p in X.T4}   # read off signoff.png (pathway IDs in the picture)
seen = set(); out = {}
for r in sorted(ptl, key=lambda r: (r[8] == "MIGRATION",)):   # keep the USER row of a duplicate pair
    pid, nhs, spec, start, created, pc = r[0], r[1], str(r[3]), r[6].date(), r[8], r[9]
    key = (nhs, spec, start)
    o = out.setdefault(spec, [0, 0, 0])
    if key in seen: continue
    seen.add(key)
    if pid in SIGNOFF: continue
    if (nhs, spec) in stops and stops[(nhs, spec)] >= start: continue
    s = rebook.get((nhs, spec), start)
    s = s if s > start else start
    w = (census - s).days // 7
    o[0] += 1; o[1] += w >= 52 and not ("7.2" not in struck and pc == "PC"); o[2] += w < 18
tn = sum(v[0] for v in out.values()); t52 = sum(v[1] for v in out.values()); tu = sum(v[2] for v in out.values())
ok = all(tuple(out[s][:2]) == X.golden[s][:2] for s, _ in X.SPECS) and tn == X.G_N and t52 == X.G_52 and round(100 * tu / tn, 1) == X.G_18
print("struck:", struck, "| total", tn, t52, round(100 * tu / tn, 1)); print("MATCHES design golden" if ok else "MISMATCH")
if not ok:
    for s, _ in X.SPECS: print(s, out[s], X.golden[s])
