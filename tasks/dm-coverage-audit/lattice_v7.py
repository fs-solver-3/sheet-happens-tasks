import design as X, math, itertools
f=lambda x: math.floor(x*1000+1e-9)/10
G=X.golden
def solve(P,C,H,I1,I2):
    act=[p for p in X.patients if X.patients[p]["status"]=="Active" and X.patients[p]["reg"]<=X.ASOF and not (C and p in X.LEFT_BY_COMMENT)]
    def mon(p):
        v=[dt for (pid,n,dob,dt,res,c,s) in X.hba1c if pid==p and dt<=X.ASOF and isinstance(res,int) and 20<=res<=150
           and (not I1 or (n==X.nm(p) and dob==X.dobf(p))) and (not H or (p,dt) not in X.VOIDED) and (not P or not X.withdrawn(s,dt))]
        return bool(v) and max(v)>=X.WIN_START
    def rev(p):
        return any(pid==p and t=="Annual review" and c=="TRUE" and st=="Completed" and X.WIN_START<=dt<=X.ASOF
                   and (not I2 or (n==X.nm(p) and dob==X.dobf(p))) for (pid,n,dob,dt,t,c,st) in X.reviews)
    M={p for p in act if mon(p)}; R={p for p in act if rev(p)}; A=len(act)
    hc,rc=f(len(M)/A),f(len(R)/A)
    lines=[A==53,len(M)==44,len(R)==48,A-len(R)==5,hc==83.0,rc==90.5,True,True,
           round(rc-hc,1)==7.5, A-len(M)==9, (A-len(M))>(A-len(R)), len(R)-len(M)==4,
           len(M&R)==39,len(M-R)==5,len(R-M)==9, P,P,P, C,H,I1,I2]
    return sum(lines)/len(lines)
names="P C H I1 I2".split()
rows=[]
for combo in itertools.product([0,1],repeat=5):
    rows.append((solve(*combo),combo))
for s,c in sorted(rows):
    print(f"{s:.3f}", " ".join(n if b else "-"*len(n) for n,b in zip(names,c)))
