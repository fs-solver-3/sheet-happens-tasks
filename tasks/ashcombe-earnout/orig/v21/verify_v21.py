import openpyxl,collections
wb=openpyxl.load_workbook("workbook.xlsx")
rate={r[0]:r[1] for r in wb["FX_Rates"].iter_rows(min_row=3,values_only=True) if r[0]};M=list(rate)
fy=[r for r in wb["TB_Export"].iter_rows(min_row=3,values_only=True) if r[0] and r[3] in rate]
d=[r[1] for r in wb["PnL_DE"].iter_rows(min_row=3,max_row=14,values_only=True)]
de=sum((d[i]+sum(r[4] for r in fy if r[0]=="6450" and r[3]==m))/rate[m] for i,m in enumerate(M))
cr={r[0]:r for r in wb["Contract_Register"].iter_rows(min_row=3,values_only=True) if r[0]}
cs=sum(cr["Corvane Sensors s.r.o."][2+i]/rate[m] for i,m in enumerate(M[:5]))*.42
nf=(cr["Norrland Fluidics AB"][9]+sum(r[4] for r in fy if r[0]=="IC-NFAB"))*.48
we=(sum(cr["Weissach Automotive Test GmbH"][2+i]/rate[m] for i,m in enumerate(M[:9]))+sum(r[4]/rate[r[3]] for r in fy if r[0]=="IC-CAG"))*.4
tm=sum(cr["Teesside Micro Ltd"][2:14])*.5
p=wb["PnL_UK"];pnl=sum(p[c].value for c in("B4","B5","B7","B8"))
pl=[r for r in wb["Purchase_Ledger"].iter_rows(min_row=3,values_only=True)]
g=collections.defaultdict(lambda:collections.defaultdict(float))
for r in pl:g[r[5]][r[2]]+=r[7]
orph={k:dict(v) for k,v in g.items() if v.get("ACC",0)+v.get("REV",0)>1 and "INV" in v}
print("orphan accruals that were also invoiced:",orph, "| open at YE:",sum(1 for v in g.values() if v.get("ACC",0)>0 and "INV" not in v and "REV" not in v),"| ledger rows",len(pl),"TB tie",round(sum(r[7] for r in pl)+sum(r[4] for r in fy if r[0]=="5000" and r[1]=="UK cost of sales"),2))
crn=[r for r in pl if r[2]=="CRN"]; bad=[r for r in crn if r[7]>0]; print("credit notes",len(crn),"positive",bad); ac=sum(v["ACC"] for v in orph.values()); cn=2*sum(r[7] for r in bad); fix=ac+cn; pre=pnl+240000+fix
def out(pre,de,ex,perm=322400,raw=False):
    E=(pre+de-ex+perm+1.5e6)/1.5
    pay=min(1e6,max(0,5*(E-3e6)))
    if E>=3.2e6: E=pre-1e5+de-ex+perm
    if E<3e6 and pay==0: E=pre+de-ex+perm
    b=.1*pay
    return {k:round(v/1e3,1) for k,v in dict(uk=pre-b,de=de,unadj=pre-b+de,excl=-ex,E=E,pay=pay,bonus=b).items()}
ex=cs+nf+we+tm
print("pnl",pnl,"TB ties",round(sum(r[4] for r in fy if r[5]=="GBP")-pnl,2),"fix",fix,{k:round(v/1e3,1) for k,v in dict(cs=cs,nf=nf,we=we,tm=tm).items()})
print("GOLD",out(pre,de,ex)); print("miss accrual",out(pre-ac,de,ex)); print("miss credit note",out(pre-cn,de,ex)); print("miss Teesside",out(pre,de,ex-tm)); print("miss both",out(pre-fix,de,ex-tm))
print("E0",round((pre+de-ex+322400),1),"gold E exact",round((pre+de-ex+322400+1.5e6)/1.5,1),"bonus exact",round(.5*((pre+de-ex+322400+1.5e6)/1.5-3e6),1))
print("trap test",out(pre-fix,sum(d[i]/rate[m] for i,m in enumerate(M)),(197046+41800)*.42+(53529+49600)*.48))
