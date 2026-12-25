"""Independent re-derivation of the golden from workbook.xlsx only (+ the letter's facts: 8% on OVE despatch >= 15-Sep-26)."""
import sys, os, datetime as dt, zipfile
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"workbook.xlsx")
wb=openpyxl.load_workbook(p, data_only=True)
z=zipfile.ZipFile(p); print("media:", [n for n in z.namelist() if 'media' in n or 'drawing' in n])
g=wb["GRN log"]; lots={}
for r in g.iter_rows(min_row=2, values_only=False):
    lot=r[1].value; eur=r[3].value.startswith('Rheintal'); cad='C$' in r[11].number_format
    lots[lot]=dict(item=r[7].value, sup=r[3].value, recv=r[2].value, desp=r[6].value, price=r[11].value, cls=r[12].value, eur=eur, cad=cad)
sm_c={r[k].value:r for r in wb["Supplier master"].iter_rows(min_row=2) for k in range(min(3,len(r))) if r[k].value}
fxc={c[0].value.strftime("%Y-%m"):c[3].value for c in wb["FX rates"].iter_rows(min_row=4,max_row=7)}
fx={c[0].value.strftime("%Y-%m"):c[1].value for c in wb["FX rates"].iter_rows(min_row=4,max_row=7)}
for k,v in lots.items():
    if v['cls'].startswith('Profile'):
        row=[c.value for c in sm_c[v['sup']]]; true='Profile - domestic' if 'USA' in row else 'Profile - imported'
        if true!=v['cls']: print('class mismatch',k,v['sup'],v['cls']); v['cls']=true
print('CAD lots:',[k for k,v in lots.items() if v['cad']])
print("EUR lots:", [k for k,v in lots.items() if v['eur']])
br=wb["Burden rates"]; table=[(r[0].value,r[1].value,r[2].value,r[3].value) for r in br.iter_rows(min_row=5,max_row=8)]
import re as _re, datetime as _dt
rev={}
for r in br.iter_rows(min_row=5,max_row=8):
    if r[1].comment:
        t=r[1].comment.text; pc=float(_re.search(r"(\d+\.\d)%",t).group(1))/100
        dd=_re.search(r"from (\d\d)-(\w{3})-(\d\d)",t); fr=_dt.datetime.strptime(dd.group(0)[5:],"%d-%b-%y")
        rev[r[0].value]=(pc,fr); print("burden comment:", r[0].value, pc, fr.date())
def rate(cls,d):
    if cls in rev and d>=rev[cls][1]: return rev[cls][0]
    for c,rt,f,t in table:
        if c==cls and f<=d and (t is None or d<=t): return rt
    return 0.03
reg={r[0].value:r for r in wb["WO register"].iter_rows(min_row=2)}
prodof={k:r[1].value for k,r in reg.items()}
closed=[k for k,r in reg.items() if r[5].value=="Closed" and r[6].value and r[6].value.month==10]
# reconcile every issue to its pick line (by issue ref): owner, quantity, existence
iss=list(wb["Issues to WO"].iter_rows(min_row=2, values_only=True))
pk={r[5]:r for r in wb["Pick lists"].iter_rows(min_row=2, values_only=True)}
own={}; qty={}; plot={}; nopick=set()
for x in iss:
    p_=pk.get(x[0])
    if not p_: nopick.add(x[0]); print("no pick line for", x[:6]); continue
    own[x[0]]=p_[0]; qty[x[0]]=p_[4]; plot[x[0]]=p_[2]
    if p_[2]!=x[4]: print("pick lot", p_[2], "vs posted lot", x[4], "on", x[0])
    if p_[0]!=x[2]: print("pick ref says", x[0], "is for", p_[0], "but posted to", x[2])
    if abs(p_[4]-x[5])>0.05: print("pick qty", p_[4], "vs posted", x[5], "on", x[0])
recv={k:r[9].value for k,r in ((r[1].value,r) for r in g.iter_rows(min_row=2))}
from collections import Counter
used=Counter()
for x in iss: used[x[4]]+=x[5]

pw={r[0]:r[4]/r[3] for r in wb["Profile weights"].iter_rows(min_row=4,max_row=7,values_only=True)}
print("weights from bar weight:", {k:round(v,3) for k,v in pw.items()}, "table:", {r[0]:r[2] for r in wb["Profile weights"].iter_rows(min_row=4,max_row=7,values_only=True)})
for k,v in used.items():
    rq=recv[k]; it=lots[k].get('item')
    if it in pw: rq=rq/pw[it]          # profile received in kg -> metres
    if v>rq*1.013+0.05: print("lot overdrawn by posted issues:", k, round(rq,1), round(v,1))
fin=[]
for r in wb["Outside finishing"].iter_rows(min_row=2):
    if r[0].value is None: continue
    if all(c.font is not None and c.font.strike for c in r[:5]): print("struck (cancelled) finishing line:", [c.value for c in r[:5]]); continue
    fin.append(tuple(c.value for c in r[:5]))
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
for r in wb["Quality log"].iter_rows(min_row=4, values_only=True):
    if r[4] and "sectioned" in (r[6] or ""): fg[r[1]]-=r[4]; print("sectioned:", r)
for r in wb["FG receipts"].iter_rows(min_row=2, values_only=True):
    if r[3]!=prodof[r[2]]: print("FG product mismatch:", r); continue
    fg[r[2]]+=r[4]
out={}
for w in closed:
    tot=0
    for x in iss:
        if x[0] in nopick: continue
        owner=own[x[0]]
        if owner!=w: continue
        if x[3].startswith("TL-"): print("  tooling excluded:", x[:6]); continue
        L=lots[plot[x[0]]]; u=L['price']*pw.get(x[3],1)*(fx[L['recv'].strftime('%Y-%m')] if L['eur'] else fxc[L['recv'].strftime('%Y-%m')] if L['cad'] else 1)
        if L['sup'].startswith("Ohio Valley") and L['desp']>=dt.datetime(2026,9,15): u*=1.08
        tot+=qty[x[0]]*u*(1+rate(L['cls'],x[1]))
    tot+=sum(f[4] for f in fin if f[2]==w and (f[0],f[2],f[4]) not in drop)
    std=reg[w][7].value
    out[w]=(round(tot,2),fg[w],round(tot/fg[w],2),round(tot-std*fg[w],2))
    print(w,out[w])
print("TOTAL",round(sum(v[0] for v in out.values()),2),"VAR",round(sum(v[3] for v in out.values()),2))
import design as X
for w in X.CLOSED:
    g=X.golden[w]; assert (g['total'],g['good'],g['cpu'],g['variance'])==out[w], (w,g,out[w])
print("MATCHES design golden")
