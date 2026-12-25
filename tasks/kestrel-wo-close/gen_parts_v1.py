"""Generate every task part except the prompt (the prompt is the user's own writing — see prompt_checklist.md)."""
import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g, n = X.golden, X.naive
m = lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"
NM = [L["id"] for L in X.LOTS if L["forced"] == "NEARMISS"]

# ---------------- traps ----------------
er = R["eur_rows"]; nm = R["nearmiss_rows"]
TRAPS = [
 ("T1", "Three Rheintal Profiltechnik lots (L-5374, L-5462, L-5522) are priced in euros. The euro shows only in the cell number format of the Unit price and Line value cells, deep in a 597-line GRN log where every other price is in dollars. They must be converted at the FX tab rate for the month received (Sep 1.1745, Oct 1.1612).",
  f"Takes EUR 6.05 / 6.45 / 4.60 per metre as dollars: WO-26411 total {m(n['WO-26411']['total'])} and WO-26429 {m(n['WO-26429']['total'])} understated by about $2,088 and $1,781.",
  f"GRN log!L{er[0]}", "unit-or-basis", "number-format-masked",
  "Entered the three Rheintal lots at their EUR prices with a euro number format on Unit price and Line value; every other money cell uses one plain dollar format."),
 ("T2", "Ohio Valley Extrusions' signed letter of 25 Aug 2026 is an uncaptioned picture on the Supplier master tab. It adds an 8% surcharge to all extruded profile shipped on or after 15 Sep 2026, including earlier orders. The GRN log carries only the PO price. Lots despatched 12 and 13 Sep but received 16 Sep are not surcharged.",
  "Values OVE profile at the PO price: WO-26408 total $33,735.80 instead of $35,522.54, and every OVE-fed order understated; or surcharges by received date and overstates WO-26402 by $1,647.78.",
  f"Supplier master!I2, GRN log!G{nm[0]}", "non-cell-fact", "embedded-image",
  "Put the surcharge only in a scanned supplier letter embedded as a picture beside the supplier rows, with nothing pointing to it; set three OVE lots to despatch 12-13 Sep and arrive 16 Sep."),
 ("T3", "Cost per frame is the order's actual cost divided by the frames booked into finished goods (FG receipts), not the order quantity. Saw and assembly losses of 3-7% mean fewer good frames than ordered. Nothing in the file names yield or scrap, and the draft divides by order quantity.",
  f"Divides by order quantity: WO-26411 {m(g['WO-26411']['total']/X.WO['WO-26411']['qty'])} per frame instead of {m(g['WO-26411']['cpu'])}; every order's cost per frame and variance is understated.",
  "Draft costing!G5", "formula-semantics", "formula-text",
  "Booked good frames into the FG receipts log only and built the draft per-frame formula on order quantity."),
 ("T4", "The 'Profile - imported' burden rate of 6.5% expired on 31 Aug 2026 (Valid to). The method note says the base burden of 3.0% applies where no class rate applies. The issues tab's VLOOKUP still returns 6.5% for the Perfiles del Norte and Rheintal lots issued in Sep-Oct.",
  f"Burdens imported profile at 6.5%: WO-26411 overstated by $493.93, WO-26429 by $435.88, WO-26436 by $220.51, WO-26423 by $187.17.",
  "Burden rates!D6", "superseded-content", "cell-value",
  "Left the withdrawn imported-profile row in the rate table with a Valid to date and kept the issues tab's VLOOKUP on the class name only."),
 ("T5", "Issue MI-88454 (120 m of P-3010 from OVE lot L-5430) is booked to WO-26471 on 08-Oct-26, but WO-26471 was released on 20-Oct-26. WO-26417's pick list shows the same lot and quantity still 'Open - short'. The digits were transposed, and the issue belongs to WO-26417.",
  "Leaves the 120 m on WO-26471: WO-26417 total $36,258.83 instead of $37,182.10 and cost per frame $135.29 instead of $138.74.",
  f"Issues to WO!C{R['tx_issue_row']}", "dirty-data", "cell-value",
  "Keyed one issue to WO-26471 instead of WO-26417, dated before WO-26471's release, and left WO-26417's pick line for that lot open and short by the same 120 m."),
 ("T6", "Buckeye Powder Coat invoice BPC-24117 is itemised to WO-26423 ($1,098.00) and WO-26436 ($1,455.00), and re-posted as a single $2,553.00 total line on WO-26423. The AP remittance shows BPC-24117 paid once at $2,553.00, so the total line is a duplicate.",
  "Keeps the total line: WO-26423 total $22,367.40 and $129.29 per frame instead of $19,814.40 and $114.53.",
  f"Outside finishing!E{R['dup_total_row']}", "decoy-value", "cell-value",
  "Posted the invoice total as an extra line on WO-26423 under the same invoice number as its itemised lines, among many genuine multi-line invoices."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
TOT_TRAP = {"WO-26402": None, "WO-26408": "T2", "WO-26411": "T1", "WO-26417": "T5", "WO-26423": "T6", "WO-26429": "T1", "WO-26436": "T4", "WO-26444": None}
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
add("Reports exactly eight works orders closed in October 2026: WO-26402, WO-26408, WO-26411, WO-26417, WO-26423, WO-26429, WO-26436 and WO-26444.", None, "0")
for w in X.CLOSED:
    if TOT_TRAP[w] is None: continue   # free + equals a draft cell: not graded
    add(f"States {w}'s total actual material cost as {m(g[w]['total'])}.", TOT_TRAP[w], "10")
for w in X.CLOSED:
    add(f"States {w}'s actual material cost per good frame as {m(g[w]['cpu'])}.", "T3" if w not in ("WO-26429", "WO-26408") else ("T2" if w == "WO-26408" else "T1"), "0.05")
add(f"States WO-26411's good frames as {g['WO-26411']['good']}.", "T3", "0")
add(f"States WO-26436's good frames as {g['WO-26436']['good']}.", "T3", "0")
add(f"States the total actual material cost of the eight orders as {m(X.G_TOTAL)}.", "T2", "25")
add(f"States the total variance (actual minus standard for the good frames) as {m(X.G_VAR)} adverse.", None, "25")
add("States that WO-26423's variance is adverse (actual above standard).", None, "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference (golden) ----------------
L = ["Method. For each of the eight works orders closed in October 2026, actual material cost = every material issue to the order "
     "at its lot's invoiced US-dollar cost, plus material burden, plus outside finishing charged to the order. Cost per good frame "
     "= total actual material cost / frames booked into finished goods. Variance = total actual - standard $/frame x good frames "
     "(positive = adverse).",
     "",
     "- Euro lots: the three Rheintal Profiltechnik lots L-5374, L-5462 and L-5522 are priced in euros (cell number format). They are "
     "converted at the month-received rate: L-5374 at 1.1745 (Sep), L-5462 and L-5522 at 1.1612 (Oct).",
     "- OVE surcharge: Ohio Valley Extrusions' letter of 25 Aug 2026 (picture on Supplier master) adds 8% to all profile despatched on "
     f"or after 15 Sep 2026, including earlier orders. Lots {NM[0]}, {NM[1]} and {NM[2]} were despatched 12-13 Sep and are not surcharged; "
     "WO-26402 draws only on those lots and Lakeshore stock.",
     "- Burden: the 'Profile - imported' 6.5% rate ended 31 Aug 2026, so Perfiles del Norte and Rheintal lots issued in Sep-Oct take the "
     "3.0% base burden. Domestic profile 4.0%, thermal break & seals 2.5%, hardware 5.0%. Burden is on the dollar cost incl. surcharge.",
     "- Issue MI-88454 (120 m, lot L-5430), booked to WO-26471 on 08-Oct-26 before that order's 20-Oct-26 release, belongs to WO-26417 "
     "(its open short pick line for the same lot and quantity).",
     "- BPC-24117: the $2,553.00 total line on WO-26423 duplicates the itemised lines ($1,098.00 WO-26423, $1,455.00 WO-26436); "
     "AP paid it once. The total line is excluded.",
     "- Good frames are the FG receipts for each order, not the order quantity.",
     "",
     "Works order | Material incl. burden | Outside finishing | Total actual | Good frames | Actual $/good frame | Std $/frame | Variance"]
for w in X.CLOSED:
    G = g[w]
    L.append(f"{w} | {m(G['material'])} | {m(G['finishing'])} | {m(G['total'])} | {G['good']} | {m(G['cpu'])} | {m(G['std'])} | {m(G['variance'])}")
L.append(f"Total | | | {m(X.G_TOTAL)} | {sum(g[w]['good'] for w in X.CLOSED)} | | | {m(X.G_VAR)}")
L.append("")
for w in X.CLOSED:
    G = g[w]
    L.append(f"{w}: total actual material cost {m(G['total'])}; {G['good']} good frames; actual material cost per good frame {m(G['cpu'])}; variance {m(G['variance'])} ({'adverse' if G['variance'] > 0 else 'favourable'}).")
L.append("")
L.append(f"Total actual material cost of the eight orders: {m(X.G_TOTAL)}.")
L.append(f"Total variance against standard: {m(X.G_VAR)} adverse.")
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap-test answer (the draft costing, accepted as is) ----------------
T = ["Took the Draft costing tab as prepared: issues at the GRN unit price, burden from the issues tab, finishing as posted, "
     "divided by order quantity.", "",
     "Works order | Material incl. burden | Outside finishing | Total actual | Frames | Actual $/frame | Std $/frame | Variance"]
for w in X.CLOSED:
    N = n[w]
    T.append(f"{w} | {m(N['material'])} | {m(N['finishing'])} | {m(N['total'])} | {N['good']} | {m(N['cpu'])} | {m(N['std'])} | {m(N['variance'])}")
T.append("")
T.append(f"Total actual material cost of the eight orders: {m(X.N_TOTAL)}.")
T.append(f"Total variance against standard: {m(abs(X.N_VAR))} {'favourable' if X.N_VAR < 0 else 'adverse'}.")
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- annotation (your steps) ----------------
steps = [
 (1, "lookup", "WO register!F9:G16, WO register!H9:H16", "Eight orders closed in October: WO-26402, 26408, 26411, 26417, 26423, 26429, 26436, 26444, with standard $/frame."),
 (2, "lookup", f"GRN log!L{er[0]}, GRN log!L{er[1]}, GRN log!L{er[2]}, FX rates!B6:B7", "Rheintal lots L-5374, L-5462, L-5522 are in euros (cell format only); convert at 1.1745 (Sep) and 1.1612 (Oct)."),
 (3, "lookup", f"Supplier master!I2, GRN log!G{nm[0]}:G{nm[2]}", f"OVE letter (picture): 8% on profile despatched on/after 15 Sep 2026 incl. earlier orders. {NM[0]}, {NM[1]}, {NM[2]} despatched 12-13 Sep, not surcharged."),
 (4, "lookup", "Burden rates!B6:D6, Burden rates!A12", "Imported profile 6.5% ended 31 Aug; Sep-Oct issues of PDN/RPT lots take the 3.0% base."),
 (5, "lookup", f"Issues to WO!B{R['tx_issue_row']}:C{R['tx_issue_row']}, WO register!E{R['wo26471_row']}, Pick lists!F{R['tx_pick_row']}", "MI-88454 (120 m, L-5430) dated 08-Oct on WO-26471, released 20-Oct; WO-26417's pick line for L-5430 is open short 120 m. Move it to WO-26417."),
 (6, "lookup", f"Outside finishing!E{R['dup_item_rows'][0]}:E{R['dup_item_rows'][1]}, Outside finishing!E{R['dup_total_row']}, AP remittances!E{R['rem_row']}", "BPC-24117 itemised $1,098.00 + $1,455.00 and re-posted as a $2,553.00 total; paid once. Drop the total line."),
 (7, "calculation", "Issues to WO!F2:F965", "Per order: sum issue qty x lot USD cost (x1.08 where surcharged) x (1 + burden) + finishing = total actual."),
 (8, "calculation", "FG receipts!E2:E128", "Good frames = FG receipts per order; cost per good frame = total / good; variance = total - std x good."),
 (9, "calculation", "Draft costing!F13, Draft costing!I13", f"Total actual {m(X.G_TOTAL)}; total variance {m(X.G_VAR)} adverse."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)

# ---------------- labels ----------------
json.dump({
 "combos": {"Category": "Review a draft", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
 "multi": {"Where the decisive fact lives": ["An image", "Cell formatting"]},
 "time": 4.2,
 "aiuse": "DRAFT for you to edit: I designed the task, its scenario and the six traps with an AI assistant, which generated the workbook data, the scanned supplier letter image, the golden answer and the rubric from that design. I checked the figures against the workbook."
}, open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts written:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
