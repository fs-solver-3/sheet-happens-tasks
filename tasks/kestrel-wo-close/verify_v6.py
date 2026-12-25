"""Independent re-derivation of the golden from workbook.xlsx only (+ the letter's facts: 8% on OVE despatch >= 15-Sep-26)."""
import sys, os, datetime as dt, zipfile
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"workbook.xlsx")
wb=openpyxl.load_workbook(p, data_only=True)
z=zipfile.ZipFile(p); print("media:", [n for n in z.namelist() if 'media' in n or 'drawing' in n])
g=wb["GRN log"]; lots={}
for r in g.iter_rows(min_row=2, values_only=False):
    lot=r[1].value; eur='€' in r[11].number_format
    lots[lot]=dict(sup=r[3].value, recv=r[2].value, desp=r[6].value, price=r[11].value, cls=r[12].value, eur=eur)
fx={c[0].value.strftime("%Y-%m"):c[1].value for c in wb["FX rates"].iter_rows(min_row=4,max_row=7)}
print("EUR lots:", [k for k,v in lots.items() if v['eur']])
br=wb["Burden rates"]; table=[(r[0].value,r[1].value,r[2].value,r[3].value) for r in br.iter_rows(min_row=5,max_row=8)]
def rate(cls,d):
    for c,rt,f,t in table:
        if c==cls and f<=d and (t is None or d<=t): return rt
    return 0.03
reg={r[0].value:r for r in wb["WO register"].iter_rows(min_row=2)}
prodof={k:r[1].value for k,r in reg.items()}
closed=[k for k,r in reg.items() if r[5].value=="Closed" and r[6].value and r[6].value.month==10]
# transposed issue detection: issue dated before its WO's release
iss=list(wb["Issues to WO"].iter_rows(min_row=2, values_only=True))
moved=[]
for x in iss:
    rel=reg[x[2]][4].value
    if x[1]<rel: moved.append(x); print("issue before release:", x[:6], "released", rel.date())
pk={r[5]:r[0] for r in wb["Pick lists"].iter_rows(min_row=2, values_only=True)}
for x in iss:
    if pk.get(x[0]) and pk[x[0]]!=x[2]: print("pick ref says", x[0], "is for", pk[x[0]], "but posted to", x[2])
pw={r[0]:r[4]/r[3] for r in wb["Profile weights"].iter_rows(min_row=4,max_row=7,values_only=True)}
print("weights from bar weight:", {k:round(v,3) for k,v in pw.items()}, "table:", {r[0]:r[2] for r in wb["Profile weights"].iter_rows(min_row=4,max_row=7,values_only=True)})
fin=list(wb["Outside finishing"].iter_rows(min_row=2, values_only=True))
from collections import defaultdict
inv_lines=defaultdict(list)
for f in fin: inv_lines[f[0]].append(f)
drop=set()
for inv,ls in inv_lines.items():
    for f in ls:
        others=[o for o in ls if o is not f]
        if others and abs(sum(o[4] for o in others)-f[4])<0.005: drop.add((inv,f[2],f[4])); print("re-posted total:", f)
for f in fin:
    import re as _re
    m_=_re.search(r"(KF-\d+) x", f[3] or "")
    if m_ and f[2] in prodof and m_.group(1)!=prodof[f[2]] and (f[0],f[2],f[4]) not in drop: drop.add((f[0],f[2],f[4])); print("finishing product mismatch:", f)
fg=defaultdict(int)
for r in wb["Quality log"].iter_rows(min_row=4, values_only=True):
    if r[3]=="Reject": fg[r[1]]-=r[4]; print("QA reject:", r)
    if r[3]=="Rework" and "pulled back from FG" in (r[6] or ""): fg[r[1]]-=r[4]; print("re-booked after rework:", r)
for r in wb["FG receipts"].iter_rows(min_row=2, values_only=True):
    if r[3]!=prodof[r[2]]: print("FG product mismatch:", r); continue
    fg[r[2]]+=r[4]
out={}
for w in closed:
    tot=0
    for x in iss:
        owner=x[2]
        if x in moved: owner="WO-26417"   # matched to the open pick line
        if owner!=w: continue
        if x[3].startswith("TL-"): print("  tooling excluded:", x[:6]); continue
        L=lots[x[4]]; u=L['price']*pw.get(x[3],1)*(fx[L['recv'].strftime('%Y-%m')] if L['eur'] else 1)
        if L['sup'].startswith("Ohio Valley") and L['desp']>=dt.datetime(2026,9,15): u*=1.08
        tot+=x[5]*u*(1+rate(L['cls'],x[1]))
    tot+=sum(f[4] for f in fin if f[2]==w and (f[0],f[2],f[4]) not in drop)
    std=reg[w][7].value
    out[w]=(round(tot,2),fg[w],round(tot/fg[w],2),round(tot-std*fg[w],2))
    print(w,out[w])
print("TOTAL",round(sum(v[0] for v in out.values()),2),"VAR",round(sum(v[3] for v in out.values()),2))
import design as X
for w in X.CLOSED:
    g=X.golden[w]; assert (g['total'],g['good'],g['cpu'],g['variance'])==out[w], (w,g,out[w])
print("MATCHES design golden")
