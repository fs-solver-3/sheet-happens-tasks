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
closed=[k for k,r in reg.items() if r[5].value=="Closed" and r[6].value and r[6].value.month==10]
iss=list(wb["Issues to WO"].iter_rows(min_row=2,values_only=True)); pk={r[5]:r for r in wb["Pick lists"].iter_rows(min_row=2,values_only=True)}
assert len(iss)==len(pk) and all(pk[x[0]][0]==x[2] and pk[x[0]][2]==x[4] and abs(pk[x[0]][4]-x[5])<.06 for x in iss); print("issues tie to picks")
from collections import Counter,defaultdict
per={}; met={}
for r in g.iter_rows(min_row=2,values_only=True):
    b=r[14]; met[r[1]]=b*6.5 if b else r[9]; per[r[1]]=r[9]*r[11]/met[r[1]]
used=Counter()
for x in iss: used[x[4]]+=x[5]
for k in used:
    if used[k]>met[k]+.06: print("OVERDRAWN",k,used[k],met[k])
fin=[r for r in wb["Outside finishing"].iter_rows(min_row=2,max_col=5,values_only=True) if r[0]]
by=defaultdict(list)
for f in fin: by[f[0]].append(f)
fin=[f for f in fin if not (len(by[f[0]])>1 and abs(sum(o[4] for o in by[f[0]] if o is not f)-f[4])<.005 and 'x 480' in f[3])]
fg=Counter()
for r in wb["FG receipts"].iter_rows(min_row=2,values_only=True):
    assert r[3]==reg[r[2]][1].value; fg[r[2]]+=r[4]
import design as X; out={}
for w in closed:
    t=sum(f[4] for f in fin if f[2]==w)
    for x in iss:
        if x[2]!=w or x[3].startswith("TL-"): continue
        L=lots[x[4]]; u=per[x[4]]*(fx[L["recv"].strftime("%Y-%m")] if L["eur"] else 1)
        if L["sup"].startswith("Ohio") and L["desp"]>=dt.datetime(2026,9,15): u*=1.08
        t+=x[5]*u*(1+rate(L["cls"],x[1]))
    s_=reg[w][7].value; out[w]=(round(t,2),fg[w],round(t/fg[w],2),round(t-s_*fg[w],2)); q=X.golden[w]; print(w,out[w])
    assert (q["total"],q["good"],q["cpu"],q["variance"])==out[w],q
print("MATCHES design golden")
