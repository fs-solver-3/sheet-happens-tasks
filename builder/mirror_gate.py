#!/usr/bin/env python3
"""mirror_gate.py <scores.txt> - gate line for the mirror check.
Spread = SAMPLE standard deviation (n-1) of the tries: consistent with all 14 live per-model spreads saved
for Fellgate (2026-12-02); max-min and population SD fit only 4 (mostly the zero-spread rows).
2026-12-03 (Calder: live v10 = too_hard, live v21 = Frontier):
- EXACT scores: a scorer that prints 2 decimals is turned back into lines passed / lines, from the failed list.
  Rounded scores gave three false PASSes at spread 0.0996. Scores that fit no equal-line rubric are used as printed.
- Extra ADVICE lines (they never change the gate): result without the top / bottom try, distinct miss patterns,
  and which lines change from try to try.
- The live odds treat tries as independent. A live model can repeat itself (Calder v10: odds 42-67%, 0 of 3 landed;
  v21: odds 42%, 1 of 2 finished models landed), so read them as rough. FRAGILE is advice: v21 was fragile and landed."""
import sys, re, statistics, itertools, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bars  # the one place the score bars are written down
from collections import Counter

def read(path):
    rows=[]
    for l in open(path):
        p=l.split()
        if len(p)>=3:
            try: s=float(p[2])
            except ValueError: continue
            m=re.search(r'failed \[([^\]]*)\]',l)
            f=tuple(int(x) for x in re.findall(r'\d+',m.group(1))) if m else None
            rows.append((p[0],s,p[2],f))
    return rows

def candidates(rows):
    """Every rubric size (15-50 equal lines) that reproduces all printed scores; [] if it can't be told."""
    if any(f is None for _,_,_,f in rows) or not any(f for _,_,_,f in rows): return []
    hi=max([max(f) for _,_,_,f in rows if f])
    out=[]
    for n in range(max(15,hi),51):
        if all(abs((n-len(f))/n-s)<=.5*10**-len(t.partition('.')[2])+1e-9 for _,s,t,f in rows): out.append(n)
    return out

def verdict(s):
    # The bar lives in builder/bars.py, the one place it is written down.
    return bars.mirror_pass(s)

def odds(s):
    d=list(itertools.product(s,repeat=3))
    F=bars.LIVE["frontier"]
    q=sum(statistics.mean(t)<F["avg_under"] and statistics.stdev(t)>F["spread_over"] for t in d)/len(d)
    e=sum(statistics.mean(t)<bars.MIRROR["mean_under"] for t in d)/len(d)
    return q,e

def main(path):
    rows=sorted(read(path))
    if not rows: sys.exit("no scores")
    if len(rows)==1: sys.exit(f"one try: {rows[0][1]} (one try has no spread)")
    ns=candidates(rows); printed=[s for _,s,_,_ in rows]
    if ns:
        s=[(ns[0]-len(f))/ns[0] for _,_,_,f in rows]
        vs={verdict([(n-len(f))/n for _,_,_,f in rows])[0] for n in ns}
        how=f"exact, from {ns[0]} lines" if len(ns)==1 else f"exact, rubric size {ns[0]}-{ns[-1]}" + ("" if len(vs)==1 else "; VERDICT DEPENDS ON SIZE - check by hand")
    else:
        s=printed; how="as printed"
    ok,mean,sd,ones=verdict(s)
    print(f"tries {[round(x,2) for x in s]} mean {mean:.3f} spread {sd:.4f} (sample SD, as live; {how}) -> GATE {'PASS' if ok else 'FAIL'} ({bars.mirror_text()}; tries at 1.00: {ones} of {len(s)})")
    if ns and verdict(printed)[0]!=ok: print("NOTE: the rounded scores would give the opposite verdict; the exact scores count.")
    if not ns and abs(sd-bars.MIRROR["spread_over"])<.01 and all(len(t.partition('.')[2])<=2 for _,_,t,_ in rows): print("NOTE: spread is within rounding error of 0.1; compute it from exact scores before trusting this verdict.")
    q,e=odds(s)
    print(f"rough live odds (assumes independent tries; optimistic when live models repeat themselves): one model lands the frontier bar {q:.0%}; averages <{bars.MIRROR["mean_under"]} {e:.0%}")
    o=sorted(s)
    if len(s)>=4:
        (a,ma,sa,_),(b,mb,sb,_)=verdict(o[:-1]),verdict(o[1:])
        print(f"advice: without the top try mean {ma:.2f} spread {sa:.2f}; without the bottom try mean {mb:.2f} spread {sb:.2f}" + (" -> FRAGILE: one try decides this result" if ok and not(a and b) else ""))
    if all(f is not None for _,_,_,f in rows):
        pats=Counter(f for _,_,_,f in rows); c=Counter(x for _,_,_,f in rows for x in f); N=len(rows)
        var=sorted(x for x in c if c[x]<N)
        print(f"advice: {len(pats)} different miss patterns in {N} tries")
        print("advice: lines that change between tries (missed/tries): " + (", ".join(f"{x}:{c[x]}/{N}" for x in var) or "none - zero spread"))

if __name__=="__main__": main(sys.argv[1])
