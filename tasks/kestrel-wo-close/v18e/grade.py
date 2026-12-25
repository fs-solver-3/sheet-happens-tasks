"""Grade a solver reply (text file) against the rubric by value matching. Usage: grade.py reply.txt"""
import sys, re, json, design as X
t=open(sys.argv[1]).read()
def nums(s): return [float(x.replace(',','')) for x in re.findall(r'-?\$?\s?(\d[\d,]*\.\d\d)', s)]
rows={}
for line in t.splitlines():
    m=re.search(r'(WO-\d{5})', line)
    if m and '|' in line: rows.setdefault(m.group(1), line)
def row_has(w, v, tol):
    r=rows.get(w,'')
    return any(abs(x-v)<=tol+1e-9 for x in nums(r))
def row_int(w, v):
    r=rows.get(w,''); return re.search(r'(?<![\d.,])%d(?![\d.,])'%v, r) is not None
res=[]
spec=json.load(open('rubric_spec.json'))
for c in spec:
    s=c['text']; tol=float(c['tol']); ok=False
    if s.startswith('Reports results for exactly eight') or s.startswith('Reports exactly eight'):
        ok=all(w in rows for w in X.CLOSED) and len(rows)==8
    elif 'standard material cost per frame as' in s:
        w=re.search(r'WO-\d{5}',s).group(0); ok=row_has(w, X.PRODUCTS[X.WO[w]['prod']]['std'], 0.005)
    elif 'total actual material cost as' in s and 'eight' not in s:
        w=re.search(r'WO-\d{5}',s).group(0); ok=row_has(w, X.golden[w]['total'], tol)
    elif "'s variance as" in s:
        w=re.search(r'WO-\d{5}',s).group(0); r=rows.get(w,'').lower()
        ok=row_has(w, abs(X.golden[w]['variance']), tol) and not re.search(r'favou?rable', r) and not re.search(r'-\$?[\d,]+\.\d\d\s*(\||$)', r.rstrip(' |')+' |') and not r.rstrip(' |').endswith(' f')
    elif 'per good frame' in s:
        w=re.search(r'WO-\d{5}',s).group(0); ok=row_has(w, X.golden[w]['cpu'], tol)
    elif 'good frames as' in s:
        w=re.search(r'WO-\d{5}',s).group(0); ok=row_int(w, X.golden[w]['good'])
    elif 'eight orders as' in s:
        ok=any(abs(x-X.G_TOTAL)<=tol for L in re.findall(r'Total actual material cost[^\n]*', t, re.I) for x in nums(L))
    elif 'total variance' in s:
        ok=any(abs(x-X.G_VAR)<=tol and 'adverse' in L.lower() for L in re.findall(r'Total variance[^\n]*', t, re.I) for x in nums(L))
    elif 'WO-26423\'s variance is adverse' in s:
        ok='adverse' in rows.get('WO-26423','').lower() or (rows.get('WO-26423') and not '-' in rows['WO-26423'].split('|')[-2] and not re.search(r'favou?rable', rows['WO-26423'].lower()))
    res.append(ok); print('PASS' if ok else 'fail', s[:80])
print("SCORE %.2f (%d/%d)"%(sum(res)/len(res), sum(res), len(res)))
