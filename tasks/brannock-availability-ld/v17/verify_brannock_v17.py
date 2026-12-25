"""Independent recomputation of the Brannock golden from workbook cells only (no design.py)."""
import sys, os, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
wb = openpyxl.load_workbook(sys.argv[1])
ax = wb["Annex A codes"]; alloc = {}
for r in range(6, ax.max_row + 1):
    c = ax.cell(r, 1)
    if c.value and not c.font.strike: alloc[c.value] = ax.cell(r, 3).value
gl = wb["Grid operator log"]
BST = {2025: (dt.datetime(2025, 3, 30, 2), dt.datetime(2025, 10, 26, 2)), 2026: (dt.datetime(2026, 3, 29, 2), dt.datetime(2026, 10, 25, 2))}
def utc(d):   # portal shows UK local time
    a, b = BST[d.year]; return d - dt.timedelta(hours=1) if a <= d < b else d
grid = [(utc(gl.cell(r, 4).value), utc(gl.cell(r, 5).value)) for r in range(5, gl.max_row + 1) if gl.cell(r, 2).value == "Brannock Rigg 33 kV POC"]
Y0, Y1 = dt.datetime(2026, 1, 1), dt.datetime(2027, 1, 1)
ev = []
for name in ("Stop log 2025", "Stop log 2026"):
    ws = wb[name]
    for r in range(5, ws.max_row + 1):
        w, code, s, e = ws.cell(r, 2).value, ws.cell(r, 3).value, ws.cell(r, 5).value, ws.cell(r, 6).value
        if w and e > Y0 and s < Y1: ev.append((w, code, s, e))
# work orders whose text says the WTG was stopped, with no stop-log row overlapping them (clause 4.2: counts anyway)
wo = wb["Work orders"]
for r in range(5, wo.max_row + 1):
    if wo.cell(r, 5).value == "Corrective":   # a corrective job means the WTG was out of service
        w, s, e = wo.cell(r, 2).value, wo.cell(r, 3).value, wo.cell(r, 4).value
        if not any(x[0] == w and x[2] < e and s < x[3] for x in ev):
            print("WO-only stop", wo.cell(r, 1).value, w, s, e); ev.append((w, "WO", s, e))
import re as _re
hs = wb["Halvard statement"]; ct = wb["Contract terms"]
var4 = [ct.cell(r, 2).value for r in range(1, ct.max_row + 1) if "Variation No. 4" in str(ct.cell(r, 2).value) and "4.3(b)" in str(ct.cell(r, 2).value)]
ALLOW = 40
col = [hs.cell(4, c).value for c in range(1, hs.max_column + 1)].index("Service excused (h)") + 1
vals = [hs.cell(r, col).value for r in range(5, 17)]
if var4: ALLOW = max(vals); print("allowance = ceiling of Halvard service-excused column", ALLOW, vals)
orq = wb["Owner requests"]; REQ = []
for r in range(5, orq.max_row + 1):
    w_ = orq.cell(r, 2).value
    if w_: REQ.append((w_, orq.cell(r, 3).value, orq.cell(r, 4).value))
print("owner requests sheet state:", orq.sheet_state, len(REQ))
import datetime as _dt
_resets=[(wo.cell(r,2).value, wo.cell(r,3).value) for r in range(5, wo.max_row+1) if 'grid voltage dip' in str(wo.cell(r,6).value)]
_fixed=[]
for k,(w_,code,s_,e_) in enumerate(ev):
    if code.startswith('G') and not any(gs < e_ and s_ <= ge for gs, ge in grid) and s_.day <= 12:
        t=s_.replace(month=s_.day, day=s_.month)
        if any(rw==w_ and rs.date()==t.date() for rw,rs in _resets):
            ev[k]=(w_,code,t,e_.replace(month=e_.day, day=e_.month)); _fixed.append((w_,s_.date(),t.date()))
print('corrected via reset WO + swap:', _fixed)
def union(iv):
    out = []
    for s, e in sorted(iv):
        if out and s <= out[-1][1]: out[-1][1] = max(out[-1][1], e)
        else: out.append([s, e])
    return out
def minus(a, b):
    out = []
    for s, e in a:
        cur = s
        for bs, be in b:
            if be <= cur or bs >= e: continue
            if bs > cur: out.append([cur, bs])
            cur = max(cur, be)
        if cur < e: out.append([cur, e])
    return out
tot = lambda iv: sum((e - s).total_seconds() for s, e in iv) / 3600
A = {}
for w in sorted({x[0] for x in ev}):
    C, E, used = [], [], 0.0
    for _, code, s, e in sorted([x for x in ev if x[0] == w], key=lambda x: x[2]):
        s, e = max(s, Y0), min(e, Y1)
        a = alloc.get(code, "Contractor")
        if code == "E201":   # genuine high-wind stops take the whole site down; a lone one before an anemometer replacement is a sensor fault
            others = sum(1 for (w2, c2, s2, e2) in ev if c2 == "E201" and w2 != w and s2 < e and s < e2)
            fix = any(wo.cell(r, 2).value == w and "anemometer" in str(wo.cell(r, 6).value).lower() and 0 <= (wo.cell(r, 3).value - e).days <= 30 for r in range(5, wo.max_row + 1))
            if others == 0 and fix: a = "Contractor"; print("false high-wind stop", w, s)
        if code.startswith("G") and not any(gs < e and s <= ge for gs, ge in grid): a = "Contractor"
        if code == "O301":
            cur = s
            for ws_, rs, re_ in sorted(REQ, key=lambda q: q[1]):
                if (ws_ == "All WTGs" or w in ws_.split(", ")) and rs < e and s < re_:
                    a_, b_ = max(s, rs), min(e, re_)
                    if a_ > cur: C.append([cur, a_])
                    E.append([a_, b_]); cur = max(cur, b_)
            if cur < e: C.append([cur, e])
            continue
        if code == "M401":
            hh = (e - s).total_seconds() / 3600; room = max(0, ALLOW - used)
            if hh > room:
                cut = s + dt.timedelta(hours=room); E.append([s, cut]); C.append([cut, e]); used = ALLOW; continue
            used += hh
        (E if a == "Excused" else C).append([s, e])
    Eu = union(E); Cu = minus(union(C), Eu)
    c, x = tot(Cu), tot(Eu); A[w] = (8760 - c - x) / (8760 - x)
    print(w, "%.2f %.2f %.2f" % (c, x, A[w] * 100))
maa = sum(A.values()) / len(A)
mt = wb["Revenue meter"]
order = {"SF": 0, "R1": 1, "R2": 2, "R3": 3, "RF": 4}; latest = {}
for r in range(5, mt.max_row + 1):
    if mt.cell(r, 1).value == 2026:
        k = mt.cell(r, 2).value; run = mt.cell(r, 3).value
        if k not in latest or order[run] > order[latest[k][0]]: latest[k] = (run, mt.cell(r, 4).value - mt.cell(r, 5).value)
net = sum(v[1] for v in latest.values()); print("months", len(latest))
print("MAA %.4f net %.3f LD %.2f" % (maa * 100, net, (0.97 - maa) * 55 * net / maa))
