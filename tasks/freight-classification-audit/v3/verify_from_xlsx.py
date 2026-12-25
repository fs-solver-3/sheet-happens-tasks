import sys, os, re; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl, datetime as dt
D = os.path.dirname(os.path.abspath(__file__)); wb = openpyxl.load_workbook(os.path.join(D, "workbook.xlsx"), data_only=True)
rows = lambda s, a, c: [r for r in wb[s].iter_rows(min_row=a, max_col=c, values_only=True) if r[0]]
zm = wb["Zone map"]; live = {}; reg = {}; rz = {}
for i in range(5, 60):
    a, r, z = (zm.cell(i, j).value for j in (1, 2, 3))
    if a: reg[a] = r; live.update({} if zm.cell(i, 3).font.strike else {a: z})
    if zm.cell(i, 5).value: rz[zm.cell(i, 5).value] = zm.cell(i, 6).value
pc = {r[1]: r[5] for r in rows("Consignees", 5, 7)}; acct = {wb["Contract"]["A10"].value: wb["Contract"]["B10"].value}; rate = {wb["Contract"].cell(i, 1).value: wb["Contract"].cell(i, 2).value for i in (5, 6, 7)}
lab = lambda s: (int(s.split("-")[0][1:]), int(s.split("-")[-1][1:]))
inv = [r for r in rows("Invoice", 5, 7) if str(r[0]).startswith("HL-")]; ids = {r[0]: r[1] for r in inv}; canc = {r[3] for r in rows("Despatch log", 3, 9) if r[8] == "Cancelled"}
own = {}
for r in rows("POD returns", 5, 7):
    if r[0] in ids and r[0] not in canc:
        for p in range(lab(r[4])[0], lab(r[4])[1] + 1): assert own.setdefault(p, r[2]) == r[2]
for r in rows("Returns log", 5, 4):
    for p in range(lab(r[3])[0], lab(r[3])[1] + 1): own.pop(p, None)
import design as X; tot = 0; ok = True
for n in X.CUST:
    a = pc[n]; z = "B" if a in ("EX", "TQ") else live.get(a, rz[reg[a]]); k = sum(v == n for v in own.values())
    v = (z, k, round(round(k * acct.get(n, rate[z]), 2) * 1.09 + 1e-9, 2)); tot += v[2]
    if v != X.golden[n]: ok = False; print("DIFF", n, v, X.golden[n])
t = wb["Invoice"]["G41"].value; print("total", round(tot, 2), "invoiced", t, "VERIFY", "MATCHES" if ok and abs(t - tot - X.G_SHORT) < .01 else "MISMATCH")
