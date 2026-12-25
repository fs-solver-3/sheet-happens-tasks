"""Grade a solver reply against rubric_spec.json by value matching. Usage: grade.py reply.txt"""
import sys, re, json, design as X
t = open(sys.argv[1]).read()
def nums(s): return [float(x.replace(',', '')) for x in re.findall(r'(\d[\d,]*\.?\d*)', s) if re.search(r'\d', x)]
rows = {}; started = False
for ln in t.splitlines():          # first answer table only (later tables are working notes)
    mm = re.search(r'(NS-\d{5})', ln)
    if mm and '|' in ln: rows.setdefault(mm.group(1), ln); started = True
    elif started and '|' not in ln: break
def has(cp, v, tol):
    return any(abs(x - v) <= tol + 1e-9 for x in nums(rows.get(cp, '').replace(cp, '')))
def line_has(pat, v, tol):
    return any(abs(x - v) <= tol + 1e-9 for L in re.findall(pat + r'[^\n]*', t, re.I) for x in nums(L))
res = []
for c in json.load(open('rubric_spec.json')):
    s = c['text']; tol = float(c['tol']); cp = (re.search(r'NS-\d{5}', s) or [None])[0]
    if s.startswith(('Lists exactly six', 'The table has one row', "The table's rows are exactly", "The table's rows are exactly the six")): ok = set(rows) == set(X.SHIPPING)
    elif 'pieces as' in s: ok = has(cp, X.golden[cp]['pieces'], tol)
    elif 'per piece as' in s: ok = has(cp, X.golden[cp]['adj'], tol)
    elif 'adjustment amount as' in s: ok = has(cp, X.golden[cp]['amount'], tol)
    elif s.startswith('Identifies DM-6619'): ok = bool(re.search(r'DM-6619', t))
    elif 'total Q3' in s: ok = line_has(r'Total Q3', X.G_TOTAL, tol)
    elif 'balance to bill' in s: ok = line_has(r'Balance to bill', X.G_BAL, tol)
    elif 'interim memo' in s: ok = line_has(r'interim', X.INTERIM, tol)
    else: ok = False
    res.append(ok); print('PASS' if ok else 'fail', s[:90])
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
