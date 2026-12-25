import sys, re, json, os
D = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, D)
import design as X
t = open(sys.argv[1]).read(); rows = {}
for ln in t.splitlines():
    if ln.count("|") < 3: continue
    cl = [re.sub(r"[*`]", "", c).strip() for c in ln.strip().strip("|").split("|")]
    for n in X.CUST:
        if cl[0].lower().replace("and", "&").startswith(n.lower().replace("and", "&")): rows[n] = cl[1:]
num = lambda s: [float(x.replace(",", "")) for x in re.findall(r"\d[\d,]*\.?\d*", s)]
res = []
for c in json.load(open(os.path.join(D, "rubric_spec.json"))):
    s = c["text"]; n = next((k for k in X.CUST if k in s), None); r = rows.get(n, ["", "", ""]) + ["", "", ""]; ok = False
    if "zone as" in s: ok = re.sub(r"(?i)zone", "", r[0]).strip()[:1] == X.golden[n][0]
    elif "pallets payable" in s: ok = X.golden[n][1] in num(r[1])
    elif "Garrick" in s: ok = bool(rows) and (n not in rows or num(r[2])[:1] in ([], [0.0]))
    elif "payable as" in s and n: ok = any(abs(x - X.golden[n][2]) <= .051 for x in num(r[2]))
    else: ok = any(abs(x - X.G_SHORT) <= .5 for l in re.findall(r"(?i)short-?pay[^\n]*", t) for x in num(l))
    res.append(ok); print("PASS" if ok else "fail", s[:90])
print("SCORE %.2f (%d/%d)" % (sum(res) / len(res), sum(res), len(res)))
