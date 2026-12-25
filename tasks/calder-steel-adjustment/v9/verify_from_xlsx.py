"""Independent re-derivation of the golden from workbook.xlsx only (+ the picture's two corrected weeks)."""
import sys, os, re, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from decimal import Decimal, ROUND_HALF_UP
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx")
wb = openpyxl.load_workbook(p, rich_text=True)   # formats needed (strike runs, kg formats)
from openpyxl.cell.rich_text import CellRichText
def txt(v): return str(v) if v is not None else None
def cf_struck(ws, c):
    for rng in ws.conditional_formatting:
        if c.coordinate in rng.sqref:
            for rule in rng.rules:
                if rule.dxf is not None and rule.dxf.font is not None and rule.dxf.font.strike: return True
    return False
def run_struck(c):
    if cf_struck(c.parent, c): return True
    v = c.value
    if isinstance(v, CellRichText): return all(getattr(b, "font", None) is not None and b.font.strike for b in v if hasattr(b, "font"))
    return bool(c.font is not None and c.font.strike)
ct = wb["Contract terms"]
live = {}
for r in ct.iter_rows(min_row=4):
    if r[0].value is None: continue
    struck = run_struck(r[2])
    live[txt(r[0].value)] = (txt(r[2].value), struck)
    if struck: print("struck clause:", txt(r[0].value), "-", txt(r[2].value)[:70])
base = float(re.search(r"\$([\d,]+\.\d\d)", live["7.1"][0]).group(1).replace(",", ""))
cap_live = not live["7.4"][1]
# picture facts (MetalsWire notice MW-2026-118)
CORR = {dt.datetime(2026, 5, 15): 1058, dt.datetime(2026, 5, 22): 1053}
ix = wb["Index"]
vals = []
for r in ix.iter_rows(min_row=2, max_col=2, values_only=True):
    if not isinstance(r[0], dt.datetime): continue
    if dt.datetime(2026, 4, 1) <= r[0] <= dt.datetime(2026, 6, 30):
        vals.append(CORR.get(r[0], r[1]))
q2 = sum(vals) / len(vals)
print("base", base, "Q2 corrected avg", round(q2, 4), "weeks", len(vals), "cap live?", cap_live)
apx = {}
for r in wb["Appendix B"].iter_rows(min_row=4):
    if not r[0].value: continue
    w = r[4].value * (2.20462262 if 'kg' in (r[4].number_format or '') else 1)
    if 'kg' in (r[4].number_format or ''): print("kg weight:", r[0].value, r[4].value, "kg ->", round(w, 5), "lb")
    apx[r[0].value] = dict(price=r[3].value, blank=w)
cal2cust = {r[1]: r[0] for r in wb["Appendix B"].iter_rows(min_row=4, values_only=True) if r[0]}
ships = []
for row in wb["Shipments"].iter_rows(min_row=2):
    note = row[0].comment.text if row[0].comment else ""
    if "cancelled" in note.lower(): print("cancelled ASN (note):", row[0].value, row[4].value, row[6].value); continue
    ships.append(tuple(c.value for c in row))
q3 = lambda d: dt.datetime(2026, 7, 1) <= d <= dt.datetime(2026, 9, 30)
q3asn = {s[0] for s in ships if q3(s[1])}
pcs = {}
for s in ships:
    cp = cal2cust.get(s[5], s[4])
    if cp != s[4]: print("customer part keyed", s[4], "for Calder part", s[5], "->", cp, s[0])
    if s[3] == "4410" and q3(s[1]) and s[7] and s[7] > 0 and cp in apx:
        pcs[cp] = pcs.get(cp, 0) + s[6]
for r in wb["Returns"].iter_rows(min_row=2, values_only=True):
    if r[5] in q3asn and r[3] in pcs and r[2] == "NVS-LAN":
        pcs[r[3]] -= r[4]; print("netted", r[0], r[3], r[4])
interim = [r[5] for r in wb["Steel memos"].iter_rows(min_row=2, values_only=True) if r[2] == "NVS-LAN" and r[3] == "Q3 2026"]
tot = 0; out = {}
for cp in sorted(pcs):
    a = (q2 - base) / 2000 * apx[cp]["blank"]
    if cap_live: a = max(-0.06 * apx[cp]["price"], min(0.06 * apx[cp]["price"], a))
    a = round(a + 1e-12, 4); amt = float((Decimal(pcs[cp]) * Decimal(repr(a))).quantize(Decimal("0.01"), ROUND_HALF_UP)); tot += amt
    out[cp] = (pcs[cp], a, amt); print(cp, out[cp])
tot = float(Decimal(repr(tot)).quantize(Decimal("0.01"), ROUND_HALF_UP)); bal = float((Decimal(repr(tot)) - sum(Decimal(repr(x)) for x in interim)).quantize(Decimal("0.01"), ROUND_HALF_UP))
print("TOTAL", tot, "interim", interim, "BAL", bal)
import design as X
for cp, (q, a, amt) in out.items():
    g = X.golden[cp]; assert (q, a, amt) == (g["pieces"], g["adj"], g["amount"]), (cp, g, out[cp])
assert set(out) == set(X.SHIPPING) and tot == X.G_TOTAL and bal == X.G_BAL
print("MATCHES design golden")
