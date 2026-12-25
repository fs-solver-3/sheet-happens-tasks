"""Re-derive the golden answer from workbook.xlsx alone (cells + strikethrough); the picture's fact is typed in (EX/TQ -> B)."""
import sys, os, datetime as dt; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"), data_only=True)
ct = wb["Contract"]
zone = {ct.cell(r, 1).value: ct.cell(r, 2).value for r in range(6, 9)}
acct = {ct.cell(r, 1).value: ct.cell(r, 2).value for r in range(12, 14) if not ct.cell(r, 1).font.strike}
master = {r[1]: (r[3], r[6]) for r in wb["Consignees"].iter_rows(min_row=5, values_only=True) if r[0]}
canc = {r[3] for r in wb["Despatch log"].iter_rows(min_row=3, values_only=True) if r[8] == "Cancelled"}
pod = {r[0]: r[4] for r in wb["POD returns"].iter_rows(min_row=5, values_only=True) if r[0]}
iv = wb["Invoice"]; tot = 0; out = {}
for r in range(5, 17):
    cid, name, z, pal = (iv.cell(r, c).value for c in range(1, 5))
    if cid in canc or cid not in pod: out[cid] = (None, 0.0); continue
    pc, mz = master[name]; mz = "B" if pc[:2] in ("EX", "TQ") else mz
    rate = acct.get(name, zone[mz]); out[cid] = (rate, round(round(pod[cid] * rate, 2) * 1.09 + 1e-9, 2))
tot = round(sum(v[1] for v in out.values()), 2); inv = iv["F19"].value
import design as X
ok = out == X.golden and abs(tot - X.G_TOTAL) < 0.005 and abs(inv - X.INVOICED) < 0.005
print(out); print("total", tot, "invoiced", inv, "short", round(inv - tot, 2)); print("VERIFY", "MATCHES" if ok else "MISMATCH")
