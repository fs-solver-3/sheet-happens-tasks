"""Grade a solver reply against rubric_spec.json by value matching. Usage: grade.py reply.txt"""
import sys, re, json, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import design as X
t = open(sys.argv[1]).read()
def nums(s): return [float(x.replace(',', '')) for x in re.findall(r'(?<![\w-])(\d[\d,]*\.?\d*)', s)]
rows = {}
for ln in t.splitlines():
    mm = re.search(r'(HL-61\d\d)', ln)
    if mm and '|' in ln: rows.setdefault(mm.group(1), ln.replace(mm.group(1), ''))
def cells(cid): return [c.strip() for c in rows.get(cid, '').split('|') if c.strip()]
def line_has(pat, v, tol):
    return any(abs(x - v) <= tol + 1e-9 for L in re.findall(pat + r'[^\n]*', t, re.I) for x in nums(L))
res = []
for c in json.load(open(os.path.join(D, 'rubric_spec.json'))):
    s = c['text']; tol = float(c['tol']); cid = (re.search(r'HL-61\d\d', s) or [None])[0]
    cl = cells(cid) if cid else []
    if "'s rate as" in s:
        v = float(re.search(r'GBP ([\d.]+) per', s).group(1)); ok = len(cl) >= 1 and any(abs(x - v) < 0.005 for x in nums(cl[0]))
    elif "'s payable as" in s:
        v = float(re.search(r'GBP ([\d,]+\.\d\d)', s).group(1).replace(',', ''))
        last = cl[-1] if cl else ''
        ok = (v == 0 and bool(re.search(r'\b0(\.00)?\b|nil|—|-$', last))) if v == 0 else any(abs(x - v) <= tol + 1e-9 for x in nums(last))
    elif 'total payable' in s: ok = line_has(r'Total payable', X.G_TOTAL, tol)
    elif 'short-pay' in s: ok = line_has(r'Short-pay', X.G_SHORT, tol)
    else: ok = False
    res.append(ok); print('PASS' if ok else 'fail', s[:80])
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
