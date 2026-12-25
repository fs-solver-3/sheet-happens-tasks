import design as X, json, csv, os
D=os.path.dirname(__file__); g=X.golden
def gbp(v): return f"{v:,.0f}"

# derived helper figures (from the ledger / meter log)
oandm_total = round(sum(X.line_gbp(r) for r in X.ledger if r[2]=="O&M"),2)      # O&M category, EUR converted
dec_revenue = round(sum(gm*X.STRIKE for d,gm in zip(X.days,X.gen_day) if d.month==12),2)  # omitted-period revenue
TR = len(X.days)+2                       # meter log total row
EURROW = X.eur_row+2                     # ledger euro-line row

prompt = """Hi — could you prepare the DSCR certificate figures for Fellgate Wind Farm for the year to 31 December 2026? Use the facility terms on the Terms tab, the daily generation on the Meter log, the invoices on the Operating costs ledger (with the roll-up on the Operating costs summary) and the Debt service tab.

Reply here with a table headed Item | GBP with these rows, in this order: Total generation (MWh), Total revenue, December revenue, O&M operating costs, Total operating costs, CFADS, Interest, Principal, Total debt service, Cash surplus after debt service. Give whole pounds (generation in MWh). Then add these lines:
- "DSCR: X.XXx" (CFADS divided by total debt service, to two decimals);
- "DSCR covenant: pass" or "DSCR covenant: breach" (against the minimum on the Terms tab);
- "Distribution lock-up: yes" or "Distribution lock-up: no" (triggered if DSCR is below the lock-up level on the Terms tab);
- "DSCR headroom: X.XXx" (DSCR minus the covenant minimum, to two decimals);
- "Headroom in cash: GBP X" (CFADS minus the covenant minimum times total debt service).
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

# ---- traps.csv (buried, UNHINTED; family/channel use PROVEN dropdown values) ----
TRAPS=[
 (f"One operating-cost invoice on the ledger is in euros, shown only by the euro number format on its amount cell; the column header is 'Amount (GBP)' and the summary SUMIFs it as GBP.",
  "Counts the O&M euro invoice as GBP 600,000 instead of converting EUR 600,000 to GBP 510,000.",
  f"Operating costs ledger!D{EURROW}","unit-or-basis","number-format-masked",
  "Give one ledger line a euro number format while the header and SUMIF treat the column as GBP; put the EUR rate on the Terms tab."),
 (f"The Total revenue cell on the Meter log sums only to mid-November: its formula is =SUM(C2:C{X.SHORT_LAST_ROW}), leaving out the last 46 days.",
  "Takes the Total revenue cell (4,657,380) instead of summing all 365 days (5,673,668).",
  f"Meter log!C{TR}","formula-semantics","formula-text",
  "Set the Total revenue cell range one block short so it omits the final weeks while every daily row is present."),
]
TRAProw={"A":"1","B":"2"}
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["description","wrong_answer","evidence_location","trap_family","trap_answer_channel","trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

# ---- rubric: 15 cascade lines; trap A -> lines 4,5 ; trap B -> lines 2,3,12 ----
crit=[]
def add(t,ty,tol,tr=None): crit.append(dict(text=t,type=ty,tol=tol,trap=tr))
add(f"States total generation as {g['total_gen']:,} MWh.", "answer","0")                       # clean
add(f"States total revenue as GBP {gbp(g['total_revenue'])}.", "trap","2000", TRAProw["B"])     # trap B
add(f"States December revenue as GBP {gbp(dec_revenue)}.", "trap","2000", TRAProw["B"])          # trap B (omitted period)
add(f"States O&M operating costs as GBP {gbp(oandm_total)}.", "trap","1000", TRAProw["A"])       # trap A
add(f"States total operating costs as GBP {gbp(g['total_opex'])}.", "trap","1000", TRAProw["A"]) # trap A
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer","2000")                                  # cascade
add(f"States interest as GBP {gbp(g['interest'])}.", "answer","0")                               # clean
add(f"States principal as GBP {gbp(g['principal'])}.", "answer","0")                             # clean
add(f"States total debt service as GBP {gbp(g['debt_service'])}.", "answer","0")                 # clean
add(f"States the cash surplus after debt service as GBP {gbp(g['surplus'])}.", "answer","2000")  # cascade
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer","0.01")                                    # cascade
add(f"States the DSCR covenant result as {g['covenant']}.", "trap","0", TRAProw["B"])            # trap B flips
add(f"States the distribution lock-up as {g['lockup']}.", "answer","0")                          # cascade
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer","0.01")                       # cascade
add(f"States the headroom in cash as GBP {gbp(g['headroom_gbp'])}.", "answer","2000")            # cascade
json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

# ---- reference.md ----
L=["Method. Rebuilt total revenue by summing all 365 daily rows on the Meter log (the Total revenue cell's "
   f"formula stops at row {X.SHORT_LAST_ROW}, omitting the last 46 days). Converted the one euro O&M invoice on "
   "the ledger to GBP at the Terms rate (it is shown only by the cell's euro format; the summary SUMIFs it as "
   "GBP). Then CFADS = total revenue less total operating costs; DSCR = CFADS / total debt service.\n"]
L.append("Item | GBP")
for lab,val in [("Total generation (MWh)",f"{g['total_gen']:,}"),("Total revenue",gbp(g['total_revenue'])),
    ("December revenue",gbp(dec_revenue)),("O&M operating costs",gbp(oandm_total)),
    ("Total operating costs",gbp(g['total_opex'])),("CFADS",gbp(g['cfads'])),("Interest",gbp(g['interest'])),
    ("Principal",gbp(g['principal'])),("Total debt service",gbp(g['debt_service'])),
    ("Cash surplus after debt service",gbp(g['surplus']))]:
    L.append(f"{lab} | {val}")
L.append("")
L.append(f"DSCR: {g['dscr']:.2f}x")
L.append(f"DSCR covenant: {g['covenant']}")
L.append(f"Distribution lock-up: {g['lockup']}")
L.append(f"DSCR headroom: {g['headroom']:.2f}x")
L.append(f"Headroom in cash: GBP {gbp(g['headroom_gbp'])}")
open(os.path.join(D,"reference.md"),"w").write("\n".join(L)+"\n")

# ---- annotation.csv ----
steps=[
 (1,"lookup","Terms!A4:B9","Strike 52 GBP/MWh; EUR->GBP 0.85; DSCR covenant min 1.20x; lock-up below 1.15x."),
 (2,"calculation",f"Meter log!C2:C{len(X.days)+1}",f"Total revenue = sum of all 365 daily revenue rows = GBP {gbp(g['total_revenue'])}; the Total cell C{TR} =SUM(C2:C{X.SHORT_LAST_ROW}) omits the last 46 days (December revenue {gbp(dec_revenue)})."),
 (3,"lookup",f"Operating costs ledger!D{EURROW}",f"One O&M invoice is in euros (euro format): EUR 600,000 -> GBP 510,000; the summary SUMIFs it raw as GBP."),
 (4,"calculation","Operating costs summary",f"Total operating costs = GBP {gbp(g['total_opex'])} after converting the euro invoice (not the {gbp(X.naive['total_opex'])} the summary shows); O&M category {gbp(oandm_total)}."),
 (5,"calculation","Debt service",f"CFADS = {gbp(g['total_revenue'])} - {gbp(g['total_opex'])} = {gbp(g['cfads'])}; debt service {gbp(g['debt_service'])}; DSCR {g['dscr']:.2f}x; covenant {g['covenant']}; lock-up {g['lockup']}; headroom {g['headroom']:.2f}x / GBP {gbp(g['headroom_gbp'])}."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)
import json as _j
_j.dump({"rows":[{"1":str(s[0]),"2":s[1],"3":s[2],"4":s[3]} for s in steps]}, open(os.path.join(D,"annotation_spec.json"),"w"), indent=0)
_j.dump({"rows":[{"1":t[0],"2":t[1],"3":t[2],"4":{"sel":t[3]},"5":{"sel":t[4]},"6":t[5]} for t in TRAPS]},
        open(os.path.join(D,"traps_spec.json"),"w"), indent=0)

# ---- trap_answer.md (both traps missed) ----
n=X.naive
T=["Certificate working (rushed): took the Total revenue cell as it stood and the summary totals as GBP.\n","Item | GBP"]
for lab,val in [("Total generation (MWh)",f"{g['total_gen']:,}"),("Total revenue",gbp(n['total_revenue'])),
    ("O&M operating costs",gbp(round(sum(r[3] for r in X.ledger if r[2]=='O&M'),2))),
    ("Total operating costs",gbp(n['total_opex'])),("CFADS",gbp(n['cfads'])),("Interest",gbp(g['interest'])),
    ("Principal",gbp(g['principal'])),("Total debt service",gbp(g['debt_service']))]:
    T.append(f"{lab} | {val}")
T.append("")
T.append(f"DSCR: {n['dscr']:.2f}x")
T.append(f"DSCR covenant: {n['covenant']}")
T.append(f"Distribution lock-up: {n['lockup']}")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(T)+"\n")
print("parts written; rubric",len(crit),"criteria;",len(TRAPS),"traps; EUR row D"+str(EURROW),"rev cell C"+str(TR))
