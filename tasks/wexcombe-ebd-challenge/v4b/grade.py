"""Grade a solver reply against rubric_spec.json. Usage: grade.py reply.txt"""
import sys, re, json, design as X
t = open(sys.argv[1]).read()
def nums(s): return [float(x.replace(',', '')) for x in re.findall(r'\d[\d,]*\.?\d*', s)]
rows = {}
for ln in t.splitlines():
    mm = re.search(r'\b([A-Z]{2}\d{2}[A-Z])\b', ln)
    if mm and '|' in ln and mm.group(1) in X.HRGS: rows.setdefault(mm.group(1), ln)
def cell_nums(h):
    parts = [p for p in rows.get(h, '').split('|') if p.strip()]
    return [nums(p) for p in parts[1:]]
def line_has(pat, v):
    return any(abs(x - v) <= 1 for L in re.findall(pat + r'[^\n]*', t, re.I) for x in nums(L))
res = []; miss = []
for c in json.load(open('rubric_spec.json')):
    s = c['text']; h = (re.search(r'\b([A-Z]{2}\d{2}[A-Z])\b', s) or [None, None])[1]
    cn = cell_nums(h) if h else []
    if 'excess bed days as' in s: ok = len(cn) >= 1 and any(abs(x - X.golden[h][0]) < .01 for x in cn[0])
    elif 'EBD amount as' in s and h: ok = len(cn) >= 2 and any(abs(x - X.golden[h][1]) <= 1 for x in cn[1])
    elif 'total validated' in s: ok = line_has(r'Total validated', X.G_TOTAL)
    elif 'challenge amount' in s: ok = line_has(r'Challenge amount', X.G_CHAL)
    else: ok = False
    res.append(ok)
    if not ok: miss.append(s[:60])
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
for x in miss: print("  miss:", x)
