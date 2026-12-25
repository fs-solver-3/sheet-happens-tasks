"""Independent re-derivation of the golden from workbook.xlsx only (+ the picture's two corrected weeks)."""
import sys, os, re, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from decimal import Decimal, ROUND_HALF_UP
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "workbook.xlsx")
wb = openpyxl.load_workbook(p, rich_text=True)   # formats needed (strike runs, kg formats)
from openpyxl.cell.rich_text import CellRichText
def txt(v): return str(v) if v is not None else None
def run_struck(c):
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
base = float(re.search(r"HRC \$([\d,]+\.\d\d)", live["7.1"][0]).group(1).replace(",", ""))
crc_base = float(re.search(r"CRC \$([\d,]+\.\d\d)", live["7.1"][0]).group(1).replace(",", ""))
crc = {r[0]: r[1] for r in wb["CRC index"].iter_rows(min_row=2, values_only=True) if isinstance(r[0], dt.datetime)}
crc_q2 = sum(crc[dt.datetime(2026, m, 1)] for m in (4, 5, 6)) / 3
print("CRC base", crc_base, "CRC Q2 avg", round(crc_q2, 4))
cap_live = not live["7.4"][1]
# picture facts (MetalsWire notice MW-2026-118)
CORR = {dt.datetime(2026, 5, 15): 1058, dt.datetime(2026, 5, 22): 1053}
ix = wb["Index"]
vals = []
shift = dt.timedelta(days=4) if "commencing" in str(ix["A1"].value).lower() else dt.timedelta(0)
if shift: print("index dated by week commencing -> +4 days to week ending (clause 7.3 uses weeks ending)")
for r in ix.iter_rows(min_row=2, max_col=2, values_only=True):
    if not isinstance(r[0], dt.datetime): continue
    wk_end = r[0] + shift
    if dt.datetime(2026, 4, 1) <= wk_end <= dt.datetime(2026, 6, 30):
        vals.append(CORR.get(wk_end, r[1]))
q2 = sum(vals) / len(vals)
print("base", base, "Q2 corrected avg", round(q2, 4), "weeks", len(vals), "cap live?", cap_live)
apx = {}
for r in wb["Appendix B"].iter_rows(min_row=4):
    if not r[0].value: continue
    w = r[4].value * (2.20462262 if 'kg' in (r[4].number_format or '') else 1)
    if 'kg' in (r[4].number_format or ''): print("kg weight:", r[0].value, r[4].value, "kg ->", round(w, 5), "lb")
    apx[r[0].value] = dict(price=r[3].value, blank=w, idx=r[8].value)
cal2cust = {r[1]: r[0] for r in wb["Appendix B"].iter_rows(min_row=4, values_only=True) if r[0]}
ships = []
for row in wb["Shipments"].iter_rows(min_row=2):
    note = row[0].comment.text if row[0].comment else ""
    if "cancelled" in note.lower(): print("cancelled ASN (note):", row[0].value, row[4].value, row[6].value); continue
    ships.append(tuple(c.value for c in row))
# v12: independent record checks from workbook facts only
import collections
paid = {r[2]: r[3] for r in wb["Remittances"].iter_rows(min_row=2, values_only=True) if r[2]}
grp = collections.defaultdict(list)
for s in ships: grp[(s[0], s[8])].append(s)
drop = set()
for k, L in grp.items():
    for s in L:
        if len(L) > 2 and s[6] == sum(x[6] for x in L) - s[6]:
            assert abs(paid[s[8]] - s[6] * s[7]) < .005, "remittance proof"; drop.add(id(s)); print("total line beside lots:", s[0], s[6])
ships = [list(s) for s in ships if id(s) not in drop]
recv = {r[2]: r[4] for r in wb["Remittances"].iter_rows(min_row=2, values_only=True) if r[2]}
both = 0; payd = {r[2]: r[0] for r in wb["Remittances"].iter_rows(min_row=2, values_only=True) if r[2]}
invn = lambda s: int(s[8][4:])
for s in ships:
    if s[3] != "4410" or not s[7] or s[8] not in payd: continue
    lag = (payd[s[8]] - s[9]).days
    if not 45 <= lag <= 51 and abs((s[9] - s[1]).days) <= 10:
        real = dt.datetime(s[1].year, s[1].day, s[1].month)
        for key in (lambda x: int(x[0][4:]), invn):
            near = sorted((x for x in ships if x is not s and 0 < abs(key(x) - key(s)) <= 2 and abs((x[9] - x[1]).days) <= 10), key=key)
            assert near and all(abs((x[1] - real).days) <= 1 for x in near), (s, near)
        assert 45 <= (payd[s[8]] - dt.datetime(s[9].year, s[9].day, s[9].month)).days <= 51, s
        print("both dates swapped:", s[0], s[4], s[6], s[1].date(), "->", real.date()); s[1] = real; s[9] = dt.datetime(s[9].year, s[9].day, s[9].month); both += 1
assert both == 2, both
moved = 0
for s in ships:
    if s[3] == "4470":
        lan_price = s[7] == apx[s[4]]["price"]; assert lan_price == (recv.get(s[8]) == "4410"), ("price and remittance proofs disagree", s)
        if lan_price: print("keyed to 4470, really Lansing:", s[0], s[4], s[6]); s[2], s[3] = "NVS-LAN", "4410"; moved += 1
assert moved == 3
num = lambda a: int(a[4:])
for s in ships:
    if s[9] < s[1] - dt.timedelta(days=3) or s[9] > s[1] + dt.timedelta(days=10):
        real = dt.datetime(s[1].year, s[1].day, s[1].month)
        near = [x[1] for x in ships if 0 < abs(num(x[0]) - num(s[0])) <= 2]
        assert all(abs((n - real).days) <= 3 for n in near), (s, near); print("ship date day/month swapped:", s[0], s[1].date(), "->", real.date()); s[1] = real
asnd = {s[0]: s for s in ships}; asnq = collections.Counter()
for s in ships: asnq[s[0]] += s[6]
def real_asn(r):
    k = asnd.get(r[5])
    if not k or r[2] != "NVS-LAN" or (k[1] <= r[1]): return r[5]
    c = []
    for i in range(1, 4):
        l = list(r[5][4:]); l[i], l[i+1] = l[i+1], l[i]; a = "ASN-" + "".join(l); t = asnd.get(a)
        if t and t[1] < r[1] and t[2] == "NVS-LAN" and t[4] == r[3] and asnq[a] == r[4]: c.append(a)
    assert len(set(c)) == 1, (r, c); print("RMA ASN swapped:", r[0], r[5], "->", c[0]); return c[0]
q3 = lambda d: dt.datetime(2026, 7, 1) <= d <= dt.datetime(2026, 9, 30)
q3asn = {s[0] for s in ships if q3(s[1])}
pcs = {}
for s in ships:
    cp = cal2cust.get(s[5], s[4])
    if cp != s[4]: print("customer part keyed", s[4], "for Calder part", s[5], "->", cp, s[0])
    if s[3] == "4410" and q3(s[1]) and s[7] and s[7] > 0 and cp in apx:
        pcs[cp] = pcs.get(cp, 0) + s[6]
for r in wb["Returns"].iter_rows(min_row=2, values_only=True):
    if r[5] and real_asn(r) in q3asn and r[3] in pcs and r[2] == "NVS-LAN":
        pcs[r[3]] -= r[4]; print("netted", r[0], r[3], r[4])
interim = [r[5] for r in wb["Steel memos"].iter_rows(min_row=2, values_only=True) if r[2] == "NVS-LAN" and r[3] == "Q3 2026"]
tot = 0; out = {}
for cp in sorted(pcs):
    a = ((crc_q2 - crc_base) if apx[cp]["idx"] == "CRC" else (q2 - base)) / 2000 * apx[cp]["blank"]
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
