import design as X, json, csv, os
D=os.path.dirname(__file__)
def gbp(v): return f"{v:,.2f}"
g=X.golden; a=g["agg"]

prompt = """Hi — before we pay the Harborne Logistics invoice for the week commencing 12 October 2026, could you check every line? It covers 22 consignments and looks higher than I'd expect.

Using the haulage agreement on the Contract tab, work out what Caldwell Ceramics should actually pay for each consignment: pay the pallets signed for on the proof of delivery, at the contract rate (apply any consignee-specific rate or rebate), times the 9% fuel surcharge; pay nothing for a consignment that was cancelled or that is a re-keyed duplicate of another.

Reply here with two parts:

1. A table headed Consignment | Pallets paid | Payable (GBP), one row per consignment, then a Total row. Amounts to the penny.

2. A reconciliation summary, each figure on its own line to the penny:
   - the payable subtotal for each consignee, as "Consignee: GBP X";
   - "Total fuel surcharge included: GBP X" (the 9% surcharge portion of the total payable);
   - "POD short-pallet adjustment on CONS-21: GBP X" (the pallets invoiced but not signed for);
   - "Crompton rebate deducted: GBP X" (the freight rebate you removed for Crompton Retail);
   - "Cancelled consignments excluded: GBP X" (the invoiced value you dropped for cancelled consignments);
   - "Duplicate consignments excluded: GBP X" (the invoiced value you dropped for re-keyed duplicates);
   - "Total payable: GBP X";
   - "Total invoiced: GBP X";
   - "Short-pay: GBP X" (invoiced minus payable);
   - "Consignments paid nothing: N";
   - "Consignments where payable differs from invoiced: N";
   - "Consignments where payable equals invoiced: N".
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

TRAProw={"neg":"1","rebate":"2","cancelled":"3","dup":"4","short":"5"}

# ---------- Golden (reference.md): full table + reconciliation summary ----------
L=[]
L.append("Method. For each consignment pay the pallets signed for on the POD at the contract rate x 1.09 fuel: apply Marrick Stores' negotiated 70.00/pallet (Contract cell comment), Crompton Retail's 10% freight rebate (hidden Rebates sheet), pay the POD pallets where they differ from the despatch pallets, and pay nothing for cancelled consignments or re-keyed duplicates.\n")
L.append("Consignment | Pallets paid | Payable (GBP)")
for cid,pp,pay in g["rows"]: L.append(f"{cid} | {pp} | {gbp(pay)}")
L.append(f"Total | {sum(r[1] for r in g['rows'])} | {gbp(g['total_payable'])}")
L.append("")
L.append("Reconciliation summary")
L.append(f"Oakleigh Tiles: GBP {gbp(a['oakleigh'])}")
L.append(f"Marrick Stores: GBP {gbp(a['marrick'])}")
L.append(f"Pemberton DIY: GBP {gbp(a['pemberton'])}")
L.append(f"Hartwell Homeware: GBP {gbp(a['hartwell'])}")
L.append(f"Crompton Retail: GBP {gbp(a['crompton'])}")
L.append(f"Aldergate Trade: GBP {gbp(a['aldergate'])}")
L.append(f"Brindle & Co: GBP {gbp(a['brindle'])}")
L.append(f"Beckford Supplies: GBP 0.00")
L.append(f"Total fuel surcharge included: GBP {gbp(a['total_fuel'])}")
L.append(f"POD short-pallet adjustment on CONS-21: GBP {gbp(a['short_adj'])}")
L.append(f"Crompton rebate deducted: GBP {gbp(a['crompton_rebate'])}")
L.append(f"Cancelled consignments excluded: GBP {gbp(a['cancelled_excl'])}")
L.append(f"Duplicate consignments excluded: GBP {gbp(a['dup_excl'])}")
L.append(f"Total payable: GBP {gbp(g['total_payable'])}")
L.append(f"Total invoiced: GBP {gbp(g['total_invoiced'])}")
L.append(f"Short-pay: GBP {gbp(g['shortpay'])}")
L.append(f"Consignments paid nothing: {a['n_nil']}")
L.append(f"Consignments where payable differs from invoiced: {g['n_wrong']}")
L.append(f"Consignments where payable equals invoiced: {a['n_correct']}")
open(os.path.join(D,"reference.md"),"w").write("\n".join(L)+"\n")

# ---------- Rubric: grade ONLY derived aggregates; each trap referenced by an aggregate ----------
crit=[]
def add(t,ty,tol,tr=None): crit.append(dict(text=t,type=ty,tol=tol,trap=tr))
# trap-referencing aggregate lines (cover all 5 traps)
add(f"States the Marrick Stores payable subtotal as GBP {gbp(a['marrick'])}.", "trap","1", TRAProw["neg"])
add(f"States the Crompton Retail payable subtotal as GBP {gbp(a['crompton'])}.", "trap","1", TRAProw["rebate"])
add(f"States the invoiced value excluded for cancelled consignments as GBP {gbp(a['cancelled_excl'])}.", "trap","1", TRAProw["cancelled"])
add(f"States the invoiced value excluded for re-keyed duplicate consignments as GBP {gbp(a['dup_excl'])}.", "trap","1", TRAProw["dup"])
add(f"States the Brindle & Co payable subtotal as GBP {gbp(a['brindle'])}.", "trap","1", TRAProw["short"])
# derived answer aggregates (multi-consignment subtotals + effect totals; none equals a single cell).
# Pemberton & Aldergate are single-consignment -> their subtotal collapses to one invoice cell (leak) -> NOT graded.
add(f"States the Oakleigh Tiles payable subtotal as GBP {gbp(a['oakleigh'])}.", "answer","1")
add(f"States the Hartwell Homeware payable subtotal as GBP {gbp(a['hartwell'])}.", "answer","1")
add(f"States the POD short-pallet adjustment on CONS-21 as GBP {gbp(a['short_adj'])}.", "answer","1")
add(f"States the total fuel surcharge included in the payable as GBP {gbp(a['total_fuel'])}.", "answer","2")
add(f"States the Crompton freight rebate deducted as GBP {gbp(a['crompton_rebate'])}.", "answer","1")
add(f"States the total payable as GBP {gbp(g['total_payable'])}.", "answer","1")
add(f"States the total invoiced as GBP {gbp(g['total_invoiced'])}.", "answer","1")
add(f"States the short-pay as GBP {gbp(g['shortpay'])}.", "answer","1")
add(f"States that {a['n_nil']} consignments are paid nothing.", "answer","0")
add(f"States that the payable differs from the invoiced amount for {g['n_wrong']} of the {g['n']} consignments.", "answer","0")
add(f"States that the payable equals the invoiced amount for {a['n_correct']} of the {g['n']} consignments.", "answer","0")
json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

traps=[
 dict(description="Marrick Stores is billed at the zone C card rate (95.00), but a cell comment on the Contract tab holds its rate at 70.00 per pallet.",
      wrong_answer="Bills Marrick consignments at 95.00 per pallet.", evidence_location="Contract!B9",
      trap_family="non-cell-fact", trap_answer_channel="cell-comment",
      trap_plant_recipe="Keep the zone card on the Contract tab; record the negotiated rate only in a cell comment; give the consignee several consignments."),
 dict(description="Crompton Retail has a 10% freight rebate recorded only on the hidden Rebates sheet; the invoice bills full freight.",
      wrong_answer="Bills Crompton consignments at full freight.", evidence_location="Rebates!A4",
      trap_family="non-cell-fact", trap_answer_channel="hidden-sheet",
      trap_plant_recipe="Keep the rebate on a hidden working sheet; give the consignee several consignments."),
 dict(description="Some consignments are cancelled in the despatch log with no proof of delivery, but are still invoiced.",
      wrong_answer="Pays cancelled consignments that were invoiced.", evidence_location="Despatch log!F6",
      trap_family="excluded-candidate", trap_answer_channel="cell-value",
      trap_plant_recipe="Mark consignments cancelled in the despatch log and omit them from the POD, but still invoice them."),
 dict(description="A few consignments are re-keyed duplicates that share a consignment note with an earlier line; pay once.",
      wrong_answer="Pays both the original and the re-keyed duplicate.", evidence_location="Carrier invoice!I11",
      trap_family="decoy-value", trap_answer_channel="cell-value",
      trap_plant_recipe="Re-enter consignments under new ids but the same consignment note."),
 dict(description="For one consignment the POD shows fewer pallets signed than the invoice billed; pay on the pallets signed, not the pallets invoiced.",
      wrong_answer="Pays the invoiced pallets, not the fewer pallets on the POD.", evidence_location="POD!C19",
      trap_family="wrong-source", trap_answer_channel="cell-value",
      trap_plant_recipe="Sign for fewer pallets on the POD than the despatch/invoice shows; freight is payable on pallets signed."),
]
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(traps[0].keys())); w.writeheader(); w.writerows(traps)

steps=[
 (1,"lookup","Contract!A3:B9","Zone rates A 62 B 78 C 95; fuel 9%; pay on pallets signed; read the comment on Marrick's rate (70.00)."),
 (2,"lookup","Contract!B9 (comment) + hidden Rebates","Marrick 70.00/pallet (comment); Crompton 10% freight rebate (hidden Rebates sheet)."),
 (3,"lookup","Despatch log + POD + Carrier invoice","Cancelled consignments have no POD; two re-keyed duplicates share a consignment note with an earlier line; CONS-21 POD signs 13 of 16 pallets."),
 (4,"calculation","per consignment","Payable = pallets signed x rate x 1.09; Marrick 70.00, Crompton freight x 0.90; cancelled and duplicates = 0."),
 (5,"calculation","subtotals + reconciliation",
    f"Consignee subtotals Marrick {gbp(a['marrick'])}, Crompton {gbp(a['crompton'])}, Brindle {gbp(a['brindle'])}; fuel in payable {gbp(a['total_fuel'])}; cancelled excluded {gbp(a['cancelled_excl'])}; duplicates excluded {gbp(a['dup_excl'])}; total payable {gbp(g['total_payable'])}; invoiced {gbp(g['total_invoiced'])}; short-pay {gbp(g['shortpay'])}; {a['n_nil']} paid nothing; {g['n_wrong']} of {g['n']} billed incorrectly."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)

# ---------- Trap test (naive): accept the invoice as billed ----------
n=X.naive
T=[]
T.append("Invoice check (rushed): accepted the carrier invoice as billed — every consignment at the zone card rate on the despatch pallets, including cancelled ones and duplicates, ignoring the cell comment and hidden sheet.\n")
T.append("Consignment | Pallets paid | Payable (GBP)")
for cid,pp,pay in n["rows"]: T.append(f"{cid} | {pp} | {gbp(pay)}")
T.append(f"Total | {sum(r[1] for r in n['rows'])} | {gbp(n['total_payable'])}")
T.append("")
T.append("Reconciliation summary")
T.append(f"Oakleigh Tiles: GBP {gbp(a['oakleigh'])}")
T.append(f"Hartwell Homeware: GBP {gbp(a['hartwell'])}")
T.append(f"Total invoiced: GBP {gbp(g['total_invoiced'])}")
T.append(f"Total payable: GBP {gbp(n['total_payable'])}")
T.append(f"Short-pay: GBP 0.00")
T.append(f"Consignments paid nothing: 0")
T.append(f"Consignments where payable differs from invoiced: 0")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(T)+"\n")
print("parts written; rubric", len(crit), "criteria (derived-dominant)")
