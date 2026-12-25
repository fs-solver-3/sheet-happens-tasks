"""v2 - generate every task part except the prompt (the prompt is the user's own writing; see prompt_checklist.md)."""
import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g = X.golden; n = X.naive
m = lambda v: f"GBP {v:,.2f}"
IV = R["iv_rows"]; CS = R["cs_rows"]; PODR = R["pod_rows"]; AR = R["acct_row"]
REB = [l[0] for l in X.LINES if (l[4] or 0) >= X.REBATE_MIN]
HART = [l[0] for l in X.LINES if l[5] == "T1"]; DEV = [l[0] for l in X.LINES if l[5] == "T2"]
def miss(t): return X.solve(miss=(t,))

TRAPS = [
 ("T1", f"Clause 3.2 on the Contract tab lists the account rates in one sentence. The words giving Hartwell Homeware GBP 66.00 per pallet are struck through inside that live sentence (the cell itself is not struck); Marrick's GBP 70.00 is not. Amendment No. 1 (clause 9.1) applies from 1 October 2026, and the struck words are the only sign that the Hartwell rate was removed. Hartwell is therefore on the zone B rate (GBP 77.40, see trap on Schedule 1). The Sep check tab (September, before the amendment) still applies GBP 66.00.",
  f"Applies GBP 66.00 to Hartwell: HL-6103 payable {m(n['HL-6103'][1])} instead of {m(g['HL-6103'][1])}; total payable {m(miss('T1')[1])} instead of {m(X.G_TOTAL)}.",
  f"Contract!C{AR}", "superseded-content", "cell-value",
  "Struck through only the words giving the withdrawn account rate inside the live clause 3.2 sentence, and kept last quarter's approved check that used it."),
 ("T7", f"Clause 4.2 on the Contract tab reads that freight is payable on pallets signed for, followed by struck-through words giving Caldwell a 5% volume rebate on consignments of 10 or more pallets, deducted at payment. Only that part of the live sentence is struck. Amendment No. 1 (clause 9.1) applies from 1 October 2026, and the struck words are the only sign that the rebate was deleted. The Sep check tab (September, before the amendment) still deducts it with live formulas. No rebate applies to HL-24117; {len(REB)} consignments have 10 or more pallets signed.",
  f"Deducts the deleted 5% rebate: HL-6104 payable {m(miss('T7')[0]['HL-6104'][1])} instead of {m(g['HL-6104'][1])}; total payable {m(miss('T7')[1])} instead of {m(X.G_TOTAL)}.",
  f"Contract!C{R['rebate_row']}", "format-and-other", "cell-value",
  "Struck through only the rebate words at the end of the live clause 4.2 sentence, and kept last quarter's approved check that deducts it with live formulas."),
 ("T8", f"Kilnworth Tiles (account {X.KILN[0]}, Swansea {X.KILN[3]}) is a new account that is not on the consignee master. The checking column on the Invoice tab (H, 'Zone per our master') uses VLOOKUP with approximate match (TRUE) on the code-sorted master, so for HL-6114 it silently returns the zone of the account just before it ({X.lookup_zone('Kilnworth Tiles')}) instead of an error. The POD export gives the delivery postcode {X.KILN[3]}, and every SA account on the master is zone C, so the invoiced zone C (GBP 95.00) is right.",
  f"Trusts the lookup column: HL-6114 at GBP {X.ZONE_RATE[X.lookup_zone('Kilnworth Tiles')]:.2f}, payable {m(miss('T8')[0]['HL-6114'][1])} instead of {m(g['HL-6114'][1])}.",
  f"Invoice!H{IV['HL-6114']}", "formula-semantics", "formula-text",
  "Added a checking column that looks up each consignee's zone with an approximate-match VLOOKUP, and invoiced a new account that is missing from the master."),
 ("T9", "Schedule 1's zone B rate (GBP 78.00) is built from the wrong base. Its formula uses VLOOKUP on the Rate history tab, which returns the first 2025B row (GBP 75.10, from 1 January 2025). The rate in force on 31 December 2025 was GBP 74.60, from 1 July 2025. Clause 8.2 uplifts the rate in force on 31 December by the index change (3.8%), rounds to 10p, and applies where Schedule 1 differs, so zone B is GBP 77.40. Zones A and C are right.",
  f"Uses GBP 78.00 for zone B: HL-6103 payable {m(miss('T9')[0]['HL-6103'][1])} instead of {m(g['HL-6103'][1])}; total payable {m(miss('T9')[1])} instead of {m(X.G_TOTAL)}.",
  "Contract!B7", "unit-or-basis", "formula-text",
  "Built Schedule 1 from the rate history with a lookup that returns the first of two 2025 rows for zone B, with the later mid-year change lower down."),
 ("T2", "Harborne's letter of 19 October 2026 (an uncaptioned picture on the Consignees tab) moves postcode areas EX and TQ from zone C to zone B for consignments collected from 2 November 2026; PL and TR stay in zone C. The invoice and the consignee master still show zone C. Dartmoor Kilns (TQ13) and Exe Valley Tiles (EX2) are zone B at GBP 77.40. Plymouth Build Supplies (PL6) stays in zone C.",
  f"Keeps zone C (GBP 95.00): HL-6104 payable {m(n['HL-6104'][1])} instead of {m(g['HL-6104'][1])}; total payable {m(miss('T2')[1])} instead of {m(X.G_TOTAL)}.",
  f"Consignees!G{CS['Dartmoor Kilns']}", "non-cell-fact", "embedded-image",
  "Put the carrier's zone-change letter as a picture beside the consignee master, with no caption or cell pointing to it. The master's zone column was not updated."),
 ("T3", "Clause 3.2 gives Marrick Stores a live account rate of GBP 70.00 per pallet, which replaces the zone C rate. The invoice bills GBP 95.00.",
  f"Pays Marrick at the invoiced zone rate: HL-6102 payable {m(n['HL-6102'][1])} instead of {m(g['HL-6102'][1])}.",
  f"Contract!C{AR}", "wrong-source", "cell-value",
  "Billed an account-rate consignee at the card zone rate."),
 ("T4", f"HL-6108 (Garrick Trade, 6 pallets) is cancelled in the despatch log and has no proof of delivery, but it is still invoiced. Nothing is payable on it.",
  f"Pays HL-6108: {m(n['HL-6108'][1])} instead of GBP 0.00.",
  f"Despatch log!I{R['cancel_row']}", "excluded-candidate", "cell-value",
  "Cancelled one booking in the week's despatch rows but kept it on the carrier invoice."),
 ("T5", "The POD export shows 13 pallets signed for on HL-6109 (Fenwick Supply), not the 15 invoiced. Clause 4.2 pays on pallets signed for.",
  f"Pays 15 pallets: HL-6109 payable {m(n['HL-6109'][1])} instead of {m(g['HL-6109'][1])}.",
  f"POD returns!E{PODR['HL-6109']}", "decoy-value", "cell-value",
  "Exported the carrier's POD data with fewer pallets signed than were invoiced on one consignment."),
 ("T6", "HL-6105 (Brindle & Co) is invoiced at zone C, but the consignee master puts Brindle (Coventry, CV6) in Harborne zone B. Nothing flags the difference.",
  f"Pays the invoiced zone C rate: HL-6105 payable {m(n['HL-6105'][1])} instead of {m(g['HL-6105'][1])}.",
  f"Consignees!G{CS['Brindle & Co']}", "dirty-data", "cell-value",
  "Keyed one invoice line with the wrong zone letter, with no flag."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
TRAP_OF = {l[0]: l[5] for l in X.LINES}
for l in X.LINES:                                   # rate lines only where a trap decides the rate
    cid = l[0]
    if TRAP_OF[cid] in ("T1", "T2", "T3", "T5", "T6", "T8"):
        add(f"States {cid}'s rate as GBP {g[cid][0]:.2f} per pallet.", "T9" if TRAP_OF[cid] == "T5" else TRAP_OF[cid], "0")
for l in X.LINES:
    cid = l[0]
    add(f"States {cid}'s payable as {m(g[cid][1])}.", TRAP_OF[cid] or ("T7" if cid in REB else None), "0.05")
add(f"States the total payable as {m(X.G_TOTAL)}.", "T1", "0.10")
add(f"States the short-pay (invoice total minus total payable) as {m(X.G_SHORT)}.", None, "0.10")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference (golden) ----------------
L = [f"Method. Pay each consignment on the pallets signed for on the proof of delivery (clause 4.2), at the zone rate under clause 8.2 for the "
     f"consignee's zone, or a live clause 3.2 account rate where there is one, plus the 9% fuel surcharge (clause 4.1). "
     f"Zones follow Harborne's zone map, including the zone change it notified in writing (clause 3.1). Short-pay is the invoice "
     f"total ({m(X.INVOICED)}) minus the total payable.", "",
     "- In clause 3.2 the words giving Hartwell Homeware a GBP 66.00 account rate are struck through. Amendment No. 1 removed it from 1 October 2026, so Hartwell pays the zone B rate of GBP 77.40.",
     "- Harborne's letter of 19 October 2026 (the picture on the Consignees tab) moves postcode areas EX and TQ from zone C to zone B for collections from 2 November 2026. Dartmoor Kilns (TQ13) and Exe Valley Tiles (EX2) pay GBP 77.40. Plymouth Build Supplies (PL6) stays in zone C at GBP 95.00.",
     "- In clause 4.2 the words giving a 5% volume rebate on consignments of 10 or more pallets are struck through. Amendment No. 1 deleted it from 1 October 2026, so no rebate is deducted.",
     f"- Kilnworth Tiles (HL-6114) is a new account, not on the consignee master. The 'Zone per our master' column is an approximate-match VLOOKUP and wrongly shows zone {X.lookup_zone('Kilnworth Tiles')}. Its delivery postcode {X.KILN[3]} is in the SA area, which is zone C, so GBP 95.00 as invoiced.",
     "- Zone B is GBP 77.40, not the GBP 78.00 in Schedule 1. Clause 8.2 uplifts the rate in force on 31 December 2025 (GBP 74.60, from 1 July 2025) by 3.8% and rounds to 10p. Schedule 1 picks up the earlier GBP 75.10 row.",
     "- Marrick Stores pays its clause 3.2 account rate of GBP 70.00, not the invoiced GBP 95.00.",
     "- Brindle & Co (Coventry, CV6) is in zone B on the consignee master (GBP 77.40), not zone C as invoiced.",
     "- HL-6108 (Garrick Trade) was cancelled in the despatch log and has no POD, so nothing is payable.",
     "- HL-6109 (Fenwick Supply): 13 pallets signed for on the POD, not 15.", "",
     "Consignment | Rate (GBP per pallet) | Payable (GBP)"]
for l in X.LINES:
    r_, p_ = g[l[0]]
    L.append(f"{l[0]} | {'-' if r_ is None else f'{r_:.2f}'} | {p_:,.2f}")
L += ["", f"Total payable: {m(X.G_TOTAL)}", f"Short-pay: {m(X.G_SHORT)}", ""]
for l in X.LINES:
    r_, p_ = g[l[0]]
    if r_ is None: L.append(f"{l[0]} is not payable: {m(0)}.")
    else: L.append(f"{l[0]}: {X.PAL[l[0]]} pallets at GBP {r_:.2f} plus 9% fuel = {m(p_)}.")
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap test answer ----------------
T = ["Took the invoice lines as billed, used the Zone per our master column for Kilnworth, applied the clause 3.2 and 4.2 wording as written (Hartwell at 66.00, 5% rebate on 10+ pallets), and kept Marrick at the invoiced zone rate.", "",
     "Consignment | Rate (GBP per pallet) | Payable (GBP)"]
for l in X.LINES:
    T.append(f"{l[0]} | {n[l[0]][0]:.2f} | {n[l[0]][1]:,.2f}")
T += ["", f"Total payable: {m(X.N_TOTAL)}", f"Short-pay: {m(X.N_SHORT)}"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- annotation (your steps) ----------------
steps = [
 (1, "lookup", f"Contract!A6:B8, Contract!C{R['zone_clause_row']}:C{R['amend_row']}", "Schedule 1 shows A 62.00, B 78.00, C 95.00, but clause 8.2 governs; account rates replace zone rates; fuel 9%; pay on pallets signed; written zone changes apply from their date."),
 (8, "lookup", "Rate history!A5:G16, Contract!B7", "Zone B was GBP 74.60 from 1 July 2025; Schedule 1 uses the older 75.10. 74.60 x 1.038 = 77.40 after rounding to 10p (clause 8.2)."),
 (2, "lookup", f"Contract!C{AR}, Contract!C{R['rebate_row']}", "Clause 3.2: Marrick 70.00 is live; the words giving Hartwell 66.00 are struck through. Clause 4.2: the 5% rebate words are struck through. Both were removed by Amendment No. 1 from 1 Oct 2026."),
 (3, "lookup", f"Invoice!A5:F{R['inv_total_row']+2}", f"14 consignments, freight per line, 9% fuel at invoice level, invoice total {m(X.INVOICED)}."),
 (4, "lookup", f"Consignees!A5:H{4+len(X.CONSIGNEES)}", "Zone letter for each consignee: Brindle & Co (CV6) is zone B, not the invoiced C."),
 (5, "lookup", "Consignees (picture)", "Harborne letter 19 Oct 2026: EX and TQ move from zone C to B from 2 Nov 2026; PL stays C. Dartmoor Kilns and Exe Valley Tiles are zone B."),
 (6, "lookup", f"Despatch log!A{R['cancel_row']}:I{R['cancel_row']}, POD returns!A5:G{4+len([v for v in PODR.values() if v])+7}", "HL-6108 cancelled, no POD; HL-6109 13 pallets signed of 15."),
 (7, "calculation", f"Invoice!F{R['inv_total_row']+2}", f"Payable per line = pallets signed x rate x 1.09; total {m(X.G_TOTAL)}; short-pay {m(X.INVOICED)} - {m(X.G_TOTAL)} = {m(X.G_SHORT)}."),
]
steps = [(k,) + tuple(x[1:]) for k, x in enumerate([steps[0]] + steps[1:], 1)]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"title": "Harborne Logistics invoice HL-24117 check (w/c 16 Nov 2026)",
           "domain": "logistics",
           "combos": {"Category": "Review a Draft", "Workbook type": "Workflow-Spreadsheet", "Kind of task": "Structured-Report", "Main ask": "Compute"},
           "multi": {"Where the decisive fact lives": ["Format", "Embedded-Image", "Formula-Text", "Cell-Value"]}, "time": 4.3,
           "aiuse": "DRAFT for you to edit: I designed the scenario and traps with an AI assistant. It generated the workbook data, the carrier's zone-change letter image, the golden answer and the rubric from that design, and I checked the figures against the workbook. After test runs I changed the task: I added a deleted rebate clause, a lookup check column on the invoice and a new consignee account, made the amendment wording less specific, moved the deleted terms inside live clauses, and added a rate history with a wrong lookup."},
          open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts written:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
