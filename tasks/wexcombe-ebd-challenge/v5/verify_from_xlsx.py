"""Re-derive the golden answer from workbook.xlsx alone (+ the letter's MFFD table, transcribed from the picture)."""
import sys, os, json, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx"))
ct = wb["Contract notes"]
struck = {ct.cell(r, 1).value for r in range(4, ct.max_row + 1) if ct.cell(r, 3).font and ct.cell(r, 3).font.strike}
print("struck clauses:", struck)
tar = {r[0]: (r[2], r[3], r[4]) for r in wb["Tariff"].iter_rows(min_row=4, values_only=True) if r[0]}
ours = {r[0] for r in wb["Practices"].iter_rows(min_row=2, values_only=True) if r[3] == "Harrowfield & Tensbury ICB"}
ACP = [r for r in wb["Critical care"].iter_rows(min_row=2, values_only=True) if r[0]]
def cc_days(nhs, adm, dis):   # match on NHS number + period inside the spell (spell IDs in the ACP extract are unreliable)
    return sum((r[5] - r[4]).days for r in ACP if r[1] == nhs and adm.date() <= r[4].date() and r[5].date() <= dis.date())
LETTER = {"WX2604859": "04/09/2026", "WX2605848": "21/09/2026", "WX2606064": "26/09/2026"}   # read off letter.png
use_factor = "5.5" not in struck
out = {}; inv = 0.0
for r in wb["EBD schedule"].iter_rows(min_row=2, values_only=True):
    sid, nhs, prac, adm, dis, fce_hrg, hrg = r[0], r[2], r[3], r[6], r[7], r[9], r[10]
    if not (sid and str(sid).startswith("WX") and hrg): continue
    btrim, bprice, bfac = tar[fce_hrg]; trim, price, fac = tar[hrg]
    los_b = (dis.date() - adm.date()).days;   # changes of calendar day (times hidden by the dd/mm/yyyy format)
    ex_b = max(0, los_b - btrim); inv += ex_b * bprice * bfac
    if ex_b == 0: continue
    out.setdefault(hrg, [0, 0.0])
    if prac not in ours: continue
    end = dt.datetime.strptime(LETTER[sid], "%d/%m/%Y") if sid in LETTER else dis
    los = ((end.date() if hasattr(end, "date") else end) - adm.date()).days - cc_days(nhs, adm, dis)
    ex = max(0, los - max(trim, 5))
    f = fac if use_factor else 1.0
    out[hrg][0] += ex; out[hrg][1] += round(ex * price * f, 2)
tot = round(sum(v[1] for v in out.values()), 2)
for h, v in out.items(): print(h, v)
print("invoiced", round(inv, 2), "validated", tot, "challenge", round(inv - tot, 2))
import design as X
ok = all(tuple(out[h]) == (X.golden[h][0], X.golden[h][1]) for h in X.HRGS) and abs(tot - X.G_TOTAL) < .005 and abs(inv - X.INVOICED) < .005
print("MATCHES design golden" if ok else "MISMATCH")
