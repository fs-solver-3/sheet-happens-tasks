import sys, re, json, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import design as X
t = open(sys.argv[1]).read(); rows = {}
for ln in t.splitlines():
    q = re.search(r"\b(4811\d\d)\b", ln)
    if q and "|" in ln: rows.setdefault(q.group(1), ln.split(q.group(1), 1)[1])
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", s)]
res = []
for c in json.load(open(os.path.join(D, "rubric_spec.json"))):
    q = re.search(r"4811\d\d", c["text"])
    if q: ok = any(abs(x - X.golden[q.group()]) <= .051 for x in num(rows.get(q.group(), "")))
    else: ok = any(abs(x - X.OVER) <= .5 for l in re.findall(r"(?i)overcharge[^\n]*", t) for x in num(l))
    res.append(ok); print("PASS" if ok else "fail", c["text"][:80])
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
