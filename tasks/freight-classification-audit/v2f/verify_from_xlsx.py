"""Re-derive the golden answer from workbook.xlsx alone (cells + strikethrough); the picture's fact is typed in (EX/TQ -> B)."""
import sys, os, datetime as dt; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"), data_only=True)
ct = wb["Contract"]
hist = [r for r in wb["Rate history"].iter_rows(min_row=5, max_col=4, values_only=True) if r[0]]
up = wb["Rate history"]["G5"].value
zone = {}
for z in "ABC": zone[z] = round(round(max((r for r in hist if r[1] == z), key=lambda r: r[2])[3] * (1 + up) + 1e-9, 1), 2)
wbr = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"), rich_text=True)["Contract"]
def live(cell):
    v = cell.value
    if isinstance(v, str): return v
    return "".join(b if isinstance(b, str) else ("" if b.font.strike else b.text) for b in v)
txt = {wbr.cell(r, 1).value: live(wbr.cell(r, 3)) for r in range(11, 22)}
import re as _re
acct = {n: float(x) for n, x in _re.findall(r"(Marrick Stores|Hartwell Homeware) GBP ([\d.]+)", txt["3.2"])}
reb = "rebate" in txt["4.2"]
print("live acct", acct, "rebate live:", reb)
master = {r[1]: (r[3], r[6]) for r in wb["Consignees"].iter_rows(min_row=5, max_col=8, values_only=True) if r[0]}
area_zone = {}
for pc_, z_ in master.values(): area_zone.setdefault(pc_.split()[0].rstrip("0123456789"), set()).add(z_)
canc = {r[3] for r in wb["Despatch log"].iter_rows(min_row=3, values_only=True) if r[8] == "Cancelled"}
pod = {r[0]: r[5] for r in wb["POD returns"].iter_rows(min_row=5, values_only=True) if r[0]}
podpc = {r[0]: r[4] for r in wb["POD returns"].iter_rows(min_row=5, values_only=True) if r[0]}
iv = wb["Invoice"]; tot = 0; out = {}
for r in range(5, 19):
    cid, name, z, pal = (iv.cell(r, c).value for c in range(1, 5))
    if cid in canc or cid not in pod: out[cid] = (None, 0.0); continue
    if name in master: pc, mz = master[name]
    else: pc = podpc[cid]; zs = area_zone[pc.split()[0].rstrip("0123456789")]; assert len(zs) == 1; mz = zs.pop()
    mz = "B" if pc[:2] in ("EX", "TQ") else mz
    rate = acct.get(name, zone[mz]); fr = round(pod[cid] * rate, 2)
    if reb and pod[cid] >= 10: fr = round(fr - round(fr * 0.05, 2), 2)
    out[cid] = (rate, round(fr * 1.09 + 1e-9, 2))
tot = round(sum(v[1] for v in out.values()), 2); inv = iv["F21"].value

import design as X
ok = out == X.golden and abs(tot - X.G_TOTAL) < 0.005 and abs(inv - X.INVOICED) < 0.005
print(out); print("total", tot, "invoiced", inv, "short", round(inv - tot, 2)); print("VERIFY", "MATCHES" if ok else "MISMATCH")
