"""Grade a solver reply against the design golden (per treatment function counts + totals). Usage: grade.py reply.txt"""
import sys, re, design as X
t = open(sys.argv[1]).read()
def nums(s): return [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*\.?\d*', s)]
rows = {}
for ln in t.splitlines():
    if '|' not in ln: continue
    cells = [c.strip() for c in ln.strip().strip('|').split('|')]
    for sc, nm in X.SPECS:
        if cells and (cells[0].startswith(sc) or re.search(r'\b' + re.escape(nm) + r'\b', cells[0], re.I)) and sc not in rows: rows[sc] = cells
def line_has(pat, v, tol=0):
    return any(abs(x - v) <= tol + 1e-9 for L in re.findall(pat + r'[^\n]*', t, re.I) for x in nums(L))
res = []; miss = []
for sc, nm in X.SPECS:
    c = rows.get(sc, [])
    nn = [nums(x) for x in c[1:]]
    flat = [v for x in nn for v in x]
    ok1 = len(flat) >= 1 and abs(flat[0] - X.golden[sc][0]) < .01
    ok2 = len(flat) >= 2 and abs(flat[1] - X.golden[sc][1]) < .01
    res += [ok1, ok2]
    if not ok1: miss.append(f"{sc} incomplete {X.golden[sc][0]}")
    if not ok2: miss.append(f"{sc} 52+ {X.golden[sc][1]}")
for pat, v, tol, lab in [(r'Total incomplete', X.G_N, 0, 'total incomplete'), (r'Total 52', X.G_52, 0, 'total 52+'), (r'under 18 weeks', X.G_18, 0.05, '% <18')]:
    ok = line_has(pat, v, tol); res.append(ok)
    if not ok: miss.append(f"{lab} {v}")
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
for m in miss: print("  miss:", m)
