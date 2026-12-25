import design as X, json, csv, os
D=os.path.dirname(__file__)
g=X.golden

prompt = """Hi — before we pay the Harborne Logistics invoice for the month to 30 November 2026 (45 consignments), could you review every line and tell me how to treat each one?

Using the haulage agreement on the Contract tab and the Despatch log, POD and Rebates working, put each consignment into one of three groups:
- PAY — deliver as invoiced (a valid proof of delivery, delivered within the period, correct consignee and rate);
- ADJUST — payable but not as invoiced (a consignee-specific negotiated rate, a volume rebate, or fewer pallets signed on the POD than invoiced);
- REJECT — pay nothing (cancelled, a re-keyed duplicate of another consignment, no valid proof of delivery, an impossible pallet count, or delivered outside the period).

Reply here with:
1. a table: Consignment | Group (PAY / ADJUST / REJECT) | reason, one row per consignment;
2. then these totals, each on its own line:
   - "Consignments to PAY: N";
   - "Consignments to ADJUST: N";
   - "Consignments to REJECT: N";
   - "Consignments reviewed: N";
   - "REJECT list: CONS-.., CONS-..";
   - "ADJUST list: CONS-.., CONS-..".
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

# ---- compute actual cell refs from the workbook layout (mirror emit_xlsx) ----
def inv_row(cid):  # Carrier invoice: header=row1, then every consignment in order
    return 2 + [c[0] for c in X.C].index(cid)
def desp_row(cid): # Despatch log: header=row1, then every consignment
    return 2 + [c[0] for c in X.C].index(cid)
_pod_ids=[c[0] for c in X.C if c[4] is not None]   # POD sheet only has consignments with a signed POD
def pod_row(cid):  # POD: header=row1, then consignments with podp not None
    return 2 + _pod_ids.index(cid)

# ---- traps.csv: one row per trap TYPE. family/channel use the PROVEN dropdown values (freight-invoice). ----
TRAPS=[
 ("neg","Marrick Stores is billed at the zone C card rate but a Contract cell comment holds its rate at 70.00/pallet.","Bills Marrick at the card rate instead of adjusting.","Contract!B9","non-cell-fact","cell-comment","Keep the card rate on the Contract tab; put the negotiated rate only in a cell comment."),
 ("rebate","Crompton Retail has a 10% freight rebate recorded only on the hidden Rebates sheet.","Pays Crompton full freight.","Rebates!A4","non-cell-fact","hidden-sheet","Keep the rebate on a hidden working sheet."),
 ("cancel","A consignment is cancelled in the despatch log with no POD but is still invoiced.","Pays a cancelled consignment.",f"Despatch log!F{desp_row('CONS-05')}","excluded-candidate","cell-value","Mark a consignment cancelled with no POD but still invoice it."),
 ("dup","A re-keyed duplicate shares a consignment note with an earlier line.","Pays both the original and the duplicate.",f"Carrier invoice!I{inv_row('CONS-10')}","decoy-value","cell-value","Re-enter a consignment under a new id but the same consignment note."),
 ("short","A POD signs fewer pallets than the invoice billed.","Pays the invoiced pallets, not the signed pallets.",f"POD!C{pod_row('CONS-21')}","wrong-source","cell-value","Sign for fewer pallets on the POD than invoiced."),
 ("misfile","A POD names a different consignee than the invoice line, so there is no valid POD.","Treats a mis-filed POD as valid.",f"POD!B{pod_row('CONS-23')}","wrong-source","cell-value","Give the POD row a consignee name that does not match the invoice line."),
 ("dataerr","A consignment is invoiced for an impossible pallet count.","Pays a line with an impossible pallet count.",f"Carrier invoice!D{inv_row('CONS-25')}","excluded-candidate","cell-value","Invoice a line with 0 or a negative pallet count."),
 ("late","A consignment's POD is dated after the invoice period end.","Pays a consignment delivered outside the period.",f"POD!D{pod_row('CONS-16')}","excluded-candidate","cell-value","Date a POD after the period end (30 Nov 2026)."),
 ("returned","A POD cell comment says the consignment was returned to depot.","Pays a consignment that was returned.",f"POD!C{pod_row('CONS-34')}","non-cell-fact","cell-comment","Add a POD cell comment that the goods were returned to depot."),
 ("boundary","A consignment delivered on the period end (30 Nov 2026) is inside the period.","Rejects a consignment delivered on the period end.",f"POD!D{pod_row('CONS-13')}","excluded-candidate","cell-value","Date a valid POD exactly on the period end so it is easy to wrongly exclude."),
]
TRAProw={t[0]:str(i+1) for i,t in enumerate(TRAPS)}
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.writer(f)
    w.writerow(["description","wrong_answer","evidence_location","trap_family","trap_answer_channel","trap_plant_recipe"])
    for t in TRAPS:
        w.writerow([t[1],t[2],t[3],t[4],t[5],t[6]])

# ---- rubric: individual borderline classifications (spread) + cascading counts (mean) ----
crit=[]
def add(t,ty,tol,tr=None): crit.append(dict(text=t,type=ty,tol=tol,trap=tr))
def cls_line(cid, group, why, trap=None):
    add(f"Classifies {cid} as {group} ({why}).", "trap" if trap else "answer", "0", TRAProw.get(trap) if trap else None)

# borderline / trap classifications — each trap type referenced; the subtle types appear twice (density+spread)
cls_line("CONS-05","REJECT","a cancelled consignment","cancel")
cls_line("CONS-10","REJECT","a re-keyed duplicate","dup")
cls_line("CONS-23","REJECT","the POD names a different consignee","misfile")
cls_line("CONS-32","REJECT","the POD names a different consignee","misfile")
cls_line("CONS-25","REJECT","an invalid pallet count","dataerr")
cls_line("CONS-39","REJECT","an invalid pallet count","dataerr")
cls_line("CONS-16","REJECT","the POD is dated after the period","late")
cls_line("CONS-37","REJECT","the POD is dated after the period","late")
cls_line("CONS-34","REJECT","a POD comment records a return to depot","returned")
cls_line("CONS-40","REJECT","a POD comment records a return to depot","returned")
cls_line("CONS-13","PAY","delivered on the last day of the period","boundary")
cls_line("CONS-28","PAY","delivered on the last day of the period","boundary")
cls_line("CONS-02","ADJUST","a negotiated rate in the Contract comment","neg")
cls_line("CONS-04","ADJUST","a rebate on the hidden Rebates sheet","rebate")
cls_line("CONS-21","ADJUST","fewer pallets signed than invoiced","short")
cls_line("CONS-36","ADJUST","fewer pallets signed than invoiced","short")
# cascading counts (each wrong if ANY consignment misclassified) — the mean lever
add(f"States that {g['n_reject']} consignments are to be REJECTED.", "answer","0")
add(f"States that {g['n_adjust']} consignments are to be ADJUSTED.", "answer","0")
add(f"States that {g['n_pay']} consignments are to be PAID as invoiced.", "answer","0")
# trap-test floor: naive (pay everything) gets these two
add(f"States that {g['n']} consignments were reviewed.", "answer","0")
add("Classifies CONS-01 as PAY.", "answer","0")

json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

# ---- reference.md (golden) ----
L=["Method. Classify each consignment PAY / ADJUST / REJECT from the Contract (incl. the comment on "
   "Marrick's rate), the hidden Rebates sheet, the Despatch log and the POD (incl. POD dates, consignee "
   "names and comments). Delivery on the period end (30 Nov 2026) is inside the period.\n"]
L.append("Consignment | Group | Reason")
reasons={c[0]:c[9] for c in X.C}
why={"neg":"ADJUST — Marrick negotiated 70.00/pallet (Contract comment)",
     "rebate":"ADJUST — Crompton 10% freight rebate (hidden sheet)",
     "short":"ADJUST — POD signs fewer pallets than invoiced",
     "cancel":"REJECT — cancelled, no POD","dup":"REJECT — re-keyed duplicate",
     "misfile":"REJECT — POD names a different consignee (no valid POD)",
     "dataerr":"REJECT — impossible pallet count","late":"REJECT — POD after the period end",
     "returned":"REJECT — POD comment says returned to depot",
     "boundary":"PAY — delivered on the period end (30 Nov), inside the period",
     None:"PAY — clean"}
for c in X.C:
    L.append(f"{c[0]} | {g['cat'][c[0]]} | {why[c[9]]}")
L.append("")
L.append(f"Consignments to PAY: {g['n_pay']}")
L.append(f"Consignments to ADJUST: {g['n_adjust']}")
L.append(f"Consignments to REJECT: {g['n_reject']}")
L.append(f"Consignments reviewed: {g['n']}")
L.append(f"REJECT list: {', '.join(g['reject_ids'])}")
L.append(f"ADJUST list: {', '.join(g['adjust_ids'])}")
open(os.path.join(D,"reference.md"),"w").write("\n".join(L)+"\n")

# ---- annotation.csv (your steps) ----
steps=[
 (1,"lookup","Contract!A3:B9 (+ comment)","Zone rates A62 B78 C95; fuel 9%; pay on pallets signed; Marrick rate held at 70.00 in the B9 comment."),
 (2,"lookup","Rebates (hidden) + POD","Crompton 10% rebate on the hidden Rebates sheet; read POD dates, consignee names and comments."),
 (3,"calculation","per consignment","REJECT cancelled/duplicate/mis-filed-POD/impossible-pallets/after-period/returned; ADJUST negotiated-rate/rebate/short-POD; else PAY. 30 Nov POD = in period = PAY."),
 (4,"calculation","counts",f"PAY {g['n_pay']}, ADJUST {g['n_adjust']}, REJECT {g['n_reject']} of {g['n']}. REJECT: {', '.join(g['reject_ids'])}. ADJUST: {', '.join(g['adjust_ids'])}."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)
import json as _j
_j.dump({"rows":[{"1":str(s[0]),"2":s[1],"3":s[2],"4":s[3]} for s in steps]}, open(os.path.join(D,"annotation_spec.json"),"w"), indent=0)

# traps_spec.json for grid upload: cols 4 (family) and 5 (channel) are DROPDOWNS -> {"sel": value}
_j.dump({"rows":[{"1":t[1],"2":t[2],"3":t[3],"4":{"sel":t[4]},"5":{"sel":t[5]},"6":t[6]} for t in TRAPS]},
        open(os.path.join(D,"traps_spec.json"),"w"), indent=0)

# ---- trap_answer.md (naive: accept invoice as billed -> all PAY) ----
T=["Invoice check (rushed): accepted the carrier invoice as billed — treated every consignment as PAY, "
   "ignoring the Contract comment, the hidden rebate, the POD dates/names/comments and the cancelled lines.\n"]
T.append("Consignment | Group | Reason")
for c in X.C:
    T.append(f"{c[0]} | PAY | billed, assumed fine")
T.append("")
T.append(f"Consignments to PAY: {len(X.C)}")
T.append("Consignments to ADJUST: 0")
T.append("Consignments to REJECT: 0")
T.append(f"Consignments reviewed: {len(X.C)}")
T.append("REJECT list: (none)")
T.append("ADJUST list: (none)")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(T)+"\n")

print("parts written; rubric", len(crit), "criteria;", len(TRAPS), "trap types")
