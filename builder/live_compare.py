#!/usr/bin/env python3
"""live_compare.py <live.json> <mirror scores.txt> [--task NAME --version vN --effort medium --save]
Compare a live model check with the mirror check of the SAME version, line by line, after the live check settles.
live.json: {"run": {...}} as read (read-only) from host.evalStatus. Never store login tokens in it.
--save appends one row to calibration.jsonl (skips a row already there). Reading only; starts nothing."""
import sys, os, json, statistics as st, argparse
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
import mirror_gate as G
a=argparse.ArgumentParser(); a.add_argument("live"); a.add_argument("mirror"); a.add_argument("--task",default="?"); a.add_argument("--version",default="?")
a.add_argument("--effort",default="?"); a.add_argument("--save",action="store_true"); A=a.parse_args()
run=json.load(open(A.live)); run=run.get("run") or run.get("result",{}).get("run")
rows=sorted(G.read(A.mirror)); ns=G.candidates(rows); n=ns[0] if ns else None
ms=[(n-len(f))/n if n else s for _,s,_,f in rows]
sd=lambda x: st.stdev(x) if len(x)>1 else 0.0
print(f"live band: {run['band']} | solvability {run.get('solvability',{}).get('state')} best {run.get('solvability',{}).get('best')}")
tiers=[]; front=[]
for p in run["panels"]:
    for m in p["models"]:
        t=m["tries"]
        if not t: print(f"  {m['label']}: did not finish (does not count)"); continue
        x=[(n-len(k['failed']))/n if n else k['score'] for k in t]
        ok=len(x)>=p.get("triesPerModel",3) and st.mean(x)<p["bar"]["meanBelow"] and sd(x)>p["bar"]["spreadAbove"]
        print(f"  {m['label']}: {[round(v,2) for v in x]} mean {st.mean(x):.2f} spread {sd(x):.2f} {'QUALIFIES' if ok else ''}")
        tiers.append(dict(model=m["label"],tries=[round(v,4) for v in x],mean=round(st.mean(x),4),spread=round(sd(x),4),qualifies=ok))
        if p["label"]=="Frontier": front+=[(v,[q["line"] for q in k["failed"]]) for v,k in zip(x,t)]
print(f"mirror: {[round(v,2) for v in ms]} mean {st.mean(ms):.2f} spread {sd(ms):.2f}")
diff=None
if front:
    fx=[v for v,_ in front]; diff=st.mean(ms)-st.mean(fx)
    print(f"frontier, all tries: mean {st.mean(fx):.2f} spread {sd(fx):.2f} | mirror minus frontier mean {diff:+.2f}")
    if n and all(f is not None for *_,f in rows):
        print("line: missed in mirror / missed in frontier (only lines that differ by 25 points or more)")
        for L in range(1,n+1):
            u=sum(L in f for *_,f in rows)/len(rows); w=sum(L in f for _,f in front)/len(front)
            if abs(u-w)>=.25: print(f"  {L}: {u:.0%} / {w:.0%}  -> {'live misses it more' if w>u else 'live solves it more'}")
if A.save:
    row=dict(task=A.task,version=A.version,effort=A.effort,settled=run.get("settledAt"),band=run["band"],mirror=[round(v,4) for v in ms],mirror_mean=round(st.mean(ms),4),mirror_spread=round(sd(ms),4),live=tiers)
    path=os.path.join(HERE,"calibration.jsonl"); old=[json.loads(l) for l in open(path)] if os.path.exists(path) else []
    if any((o["task"],o["version"],o["settled"],o["mirror"])==(row["task"],row["version"],row["settled"],row["mirror"]) for o in old): print("already saved")
    else: open(path,"a").write(json.dumps(row)+"\n"); print("saved to calibration.jsonl")
