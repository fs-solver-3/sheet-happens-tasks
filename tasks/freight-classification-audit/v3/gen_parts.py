import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(D, "refs.json"))); g = X.golden; n = X.naive
m = lambda v: f"GBP {v:,.2f}"
def P(f): return open(os.path.join(D, f), "w", newline="")
ms = lambda t: X.solve((t,))
SH = X.REPOST
TR = [
 ("A", "Two loads are on the invoice twice: once as a total line and again as two smaller lines with the same load number. Fenwick Supply: HL-6105 (18) is the same freight as HL-6110 (11) and HL-6111 (7). Trent Vale Tiles: HL-6114 (14) is HL-6118 (6) and HL-6119 (8). The pallet labels on the POD export are the same physical pallets. Clause 4.2 pays once for each pallet.",
  f"Adds all the lines: Fenwick {ms('A')[0]['Fenwick Supply'][1]} pallets instead of 18, Trent Vale {ms('A')[0]['Trent Vale Tiles'][1]} instead of 14.", f"POD returns!E{R['pod']['HL-6105']}", "aggregation", "cell-value", "Re-posted two loads as a total line and its pieces among other multi-line loads."),
 ("B", "Two returns are logged under a consignment number with two digits swapped. The 4 pallets logged to HL-6121 belong to HL-6112 (Severn Bathrooms) and the 5 logged to HL-6131 belong to HL-6113 (Thames Interiors). They came back on 18 Nov 2026, before HL-6121 and HL-6131 were collected, and the pallet labels are those signed for on HL-6112 and HL-6113.",
  f"Takes the returns off the wrong consignees: Pennine Floors {ms('B')[0]['Pennine Floors'][1]} pallets instead of 20, Ouse Home Centre {ms('B')[0]['Ouse Home Centre'][1]} instead of 20.", f"Returns log!B{R['ret']['HL-6121']}", "dirty-data", "cell-value", "Swapped two digits in two return records; date and pallet labels prove the right consignment."),
 ("D", "The CV row on the Zone map is struck through in full, so CV has no entry in force. The consignee master's lookup still reads it as zone B. Under clause 3.1 CV takes its region's zone: Midlands, zone A (GBP 62.00).",
  f"Uses zone B for CV postcodes: Hartwell Homeware {m(ms('D')[0]['Hartwell Homeware'][2])} instead of {m(g['Hartwell Homeware'][2])}.", f"Zone map!C{R['strike']}", "superseded-content", "cell-value", "Struck the whole CV row on the small lookup table that live formulas still use."),
 ("E", "Harborne's letter of 19 October 2026, a picture on the Consignees tab, moves EX and TQ from zone C to zone B for collections from 2 November 2026. The Zone map still shows zone C.",
  f"Keeps zone C: Dartmoor Kilns {m(ms('E')[0]['Dartmoor Kilns'][2])} instead of {m(g['Dartmoor Kilns'][2])}.", f"Consignees!G{R['cons']['Dartmoor Kilns']}", "non-cell-fact", "embedded-image", "Pasted the carrier's letter as a picture beside the consignee list."),
 ("M", "Marrick Stores has an account rate of GBP 70.00 (clause 3.2), not the zone C rate invoiced.", f"Pays {m(ms('M')[0]['Marrick Stores'][2])} instead of {m(g['Marrick Stores'][2])}.", "Contract!B10", "wrong-source", "cell-value", "Billed an account-rate consignee at the zone rate."),
 ("X", "HL-6115 (Garrick Trade) is cancelled in the Despatch log and has no POD.", f"Pays {m(ms('X')[0]['Garrick Trade'][2])} for it.", f"Despatch log!I{R['desp']['HL-6115']}", "excluded-candidate", "cell-value", "Invoiced a cancelled booking."),
]
F = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with P("traps.csv") as f: w = csv.writer(f); w.writerow(F); w.writerows(t[1:] for t in TR)
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TR]}, P("traps_spec.json"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TR)}; C = []
def add(x, t, tol): C.append(dict(text=x, type="trap" if t else "answer", tol=tol, **({"trap": TN[t]} if t else {})))
def pal(c, t): add(f"States {c}'s pallets payable as {g[c][1]}, and no other figure for it.", t, "0")
def pay(c, t): add(f"States {c}'s payable as {m(g[c][2])}.", t, "0.05")
for c in ("Fenwick Supply", "Trent Vale Tiles"): pal(c, "A"); pay(c, "A")
for c in ("Severn Bathrooms", "Pennine Floors", "Thames Interiors", "Ouse Home Centre"): pal(c, "B"); pay(c, "B")
for c in ("Hartwell Homeware", "Brindle & Co", "Arden Floors", "Avon Tile Depot"): add(f"States {c}'s zone as A.", "D", "0"); pay(c, "D")
for c in ("Dartmoor Kilns", "Exe Valley Tiles"): pay(c, "E")
pay("Marrick Stores", "M"); add("Gives a table that shows Garrick Trade's payable as GBP 0.00 or has no row for it.", "X", "0")
pay("Oakleigh Tiles", None); pay("Soar Supplies", None)
add(f"States the short-pay (invoice total minus total payable) as {m(X.G_SHORT)}.", None, "0.50")
json.dump({"criteria": [c["text"] for c in C]}, P("rubric.json"), indent=2); json.dump(C, P("rubric_spec.json"), indent=0)
T = ["Consignee | Zone | Pallets payable | Payable (GBP)"]
L = ["Method. Pay once for each pallet signed for on the POD, less pallets returned to Longton, at the zone rate or account rate, plus 9% fuel.", ""] + ["- " + t[1] for t in TR] + ["", *T]
for c, v in g.items(): L.append(f"{c} | {v[0]} | {v[1]} | {v[2]:,.2f}")
L += ["", f"Total payable: {m(X.G_TOTAL)}", f"Short-pay: {m(X.G_SHORT)} (invoice total {m(X.INVOICED)})", ""] + [f"{c}: zone {v[0]}, {v[1]} pallets, payable {m(v[2])}." for c, v in g.items()]
P("reference.md").write("\n".join(L) + "\n")
A = ["Took the invoice lines as billed and the returns as logged.", "", *T] + [f"{c} | {v[0]} | {v[1]} | {v[2]:,.2f}" for c, v in n.items()] + ["", f"Total payable: {m(X.N_TOTAL)}", f"Short-pay: {m(X.N_SHORT)}"]
P("trap_answer.md").write("\n".join(A) + "\n")
S = [("lookup", "Contract!A5:C20", "Rates, account rate, fuel 9%, pay once per pallet signed, none on returns, region zone where no area entry is in force."),
 ("lookup", f"Zone map!A{R['strike']}:C{R['strike']}, Zone map!E5:F12", "CV row is struck out, so CV takes the Midlands zone, A."),
 ("lookup", "Consignees (picture)", "Letter moves EX and TQ to zone B from 2 Nov 2026."),
 ("lookup", f"POD returns!A{R['pod']['HL-6105']}:G{R['pod']['HL-6134']}", "Pallet labels show HL-6110 + HL-6111 repeat HL-6105, and HL-6118 + HL-6119 repeat HL-6114."),
 ("lookup", "Returns log!A5:D10", "HL-6121 and HL-6131 returns belong to HL-6112 and HL-6113 (date and labels)."),
 ("lookup", f"Despatch log!I{R['desp']['HL-6115']}", "HL-6115 cancelled."),
 ("calculation", f"Invoice!G{R['tot']}", f"Payable = pallets x rate x 1.09. Total {m(X.G_TOTAL)}; short-pay {m(X.INVOICED)} - {m(X.G_TOTAL)} = {m(X.G_SHORT)}.")]
with P("annotation.csv") as f: w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows((i, *s) for i, s in enumerate(S, 1))
json.dump({"rows": [{"1": str(i), "2": s[0], "3": s[1], "4": s[2]} for i, s in enumerate(S, 1)]}, P("annotation_spec.json"), indent=0)
json.dump({"title": "Harborne Logistics invoice HL-24117 check (w/c 16 Nov 2026)", "domain": "logistics", "combos": {"Category": "Review a Draft", "Workbook type": "Workflow-Spreadsheet", "Kind of task": "Structured-Report", "Main ask": "Compute"},
 "multi": {"Where the decisive fact lives": ["Cell-Value", "Format", "Embedded-Image"]}, "time": 4.3,
 "aiuse": "DRAFT for you to edit: I used an AI assistant to research the idea, design the traps, and generate the workbook, the letter image, the golden answer and the rubric. The task was rebuilt several times after AI test runs."}, P("labels_spec.json"), indent=1)
print("rubric", len(C), "traps", len(TR))
