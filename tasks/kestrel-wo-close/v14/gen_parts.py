"""Generate every task part except the prompt (the prompt is the user's own writing — see prompt_checklist.md)."""
import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g, n = X.golden, X.naive
m = lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"
NM = [L["id"] for L in X.LOTS if L["forced"] == "NEARMISS"]

# ---------------- traps ----------------
from ablate import line as _line
er = R["eur_rows"]; nm = R["nearmiss_rows"]
A = {T: _line((T,)) for T in ["T1", "T2", "T2x", "T3", "T4", "T5", "T6", "T7"]}
EU = [L["id"] for L in X.LOTS if L["eur"]]
W = next(L for L in X.LOTS if L is X.TX)
TRAPS = [
 ("T1", f"Three Rheintal Profiltechnik lots ({EU[0]}, {EU[1]}, {EU[2]}) are priced in euros per kg. The Supplier master's payment terms say the supplier invoices in euros; the GRN log shows bare numbers. They are converted at the FX tab rate for the month received (Sep 1.1745, Oct 1.1612).",
  f"Takes the euro prices as dollars: WO-26411 total {m(A['T1']['WO-26411'][0])} and WO-26429 {m(A['T1']['WO-26429'][0])} instead of {m(g['WO-26411']['total'])} and {m(g['WO-26429']['total'])}.",
  f"GRN log!L{er[0]}", "unit-or-basis", "cell-value",
  "Entered the three Rheintal lots at their EUR prices without a currency symbol; only the supplier terms give the currency."),
 ("T2", "Ohio Valley Extrusions' signed letter of 25 Aug 2026 is an uncaptioned picture on the Supplier master tab. It adds an 8% surcharge to all extruded profile shipped on or after 15 Sep 2026, including earlier orders. The GRN log carries only the PO price. Lots despatched 12 and 13 Sep but received 16 Sep are not surcharged.",
  f"Values OVE profile at the PO price: WO-26408 total {m(A['T2']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}; or surcharges by received date: WO-26402 {m(A['T2x']['WO-26402'][0])} instead of {m(g['WO-26402']['total'])}.",
  f"Supplier master!I2", "non-cell-fact", "embedded-image",
  "Put the surcharge only in a scanned supplier letter embedded as a picture beside the supplier rows, with nothing pointing to it; set three OVE lots to despatch 12-13 Sep and arrive 16 Sep."),
 ("T3", "Cost per frame is the order's actual cost divided by the frames booked into finished goods (FG receipts), not the order quantity. Saw and assembly losses of 3-7% leave fewer good frames than ordered. Nothing in the file names yield or scrap.",
  f"Divides by order quantity: WO-26411 {m(A['T3']['WO-26411'][1])} per frame instead of {m(g['WO-26411']['cpu'])}; every order's cost per frame is understated.",
  f"FG receipts!E2, WO register!D{R['closed_rows']['WO-26411']}", "unit-or-basis", "cell-value",
  "Booked good frames only in the FG receipts log; the WO register shows the larger order quantity."),
 ("T4", "Profile is priced per kg and issued in metres. The Issues tab converts with the Weight column of the Profile weights table, which its own formulas use. P-3020's weight is entered as 0.613 lb/ft with no unit label. Its bar weight of 5.928 kg over a 6.5 m bar gives 0.912 kg/m, exactly 1.488 times the table entry. For the other three profiles the two columns agree.",
  f"Uses 0.613 kg/m for P-3020: WO-26408 total {m(A['T4']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}; every order with sash profile understated by about $2,500-3,200.",
  f"Profile weights!C{R['p3020_row']}", "unit-or-basis", "cell-value",
  "Entered P-3020's weight from the die drawing in lb/ft without converting or labelling it, beside a bar-weight column in kg that the other rows agree with."),
 ("T5", f"Buckeye Powder Coat invoice BPC-24117 is itemised to WO-26423 ($1,098.00, 180 frames) and WO-26436 ($1,455.00, 300 frames), and re-posted on WO-26423 as one $2,553.00 line for 480 frames under the same invoice number. AP remittances show BPC-24117 paid once at $2,553.00, so that line is a duplicate.",
  f"Keeps the re-posted line: WO-26423 total {m(A['T5']['WO-26423'][0])} instead of {m(g['WO-26423']['total'])}.",
  f"Outside finishing!E{R['dup_total_row']}, AP remittances!E{R['rem_row']}", "decoy-value", "cell-value",
  "Posted the invoice total as an extra coating line on WO-26423 under the same invoice number as its itemised lines, among many genuine multi-line invoices."),
 ("T6", f"Ohio Valley's one-off $2,400.00 charge for a new P-3040 extrusion die (OV-4490) was received as a GRN line ({X.DIE['id']}) and issued to WO-26411, the first KF-600 order after the die was cut. A die is tooling used for every later order, not material consumed by one, so it is capitalised and kept out of the order's material cost. Nothing in the file states this.",
  f"Charges the die to the order: WO-26411 total {m(A['T6']['WO-26411'][0])} instead of {m(g['WO-26411']['total'])}.",
  f"Issues to WO!D{R['die_issue_row']}, GRN log!I{R['die_grn_row']}", "excluded-candidate", "cell-value",
  "Received the die charge through the GRN log and issued it to the first order like material, with the class of the supplier's profile."),
 ("T7", f"Profile is invoiced by scale weight but issued in metres. The Issues tab turns price per kg into a cost per metre with the die-drawing weight, so part of each invoice drops out. The bars in Ohio Valley, Lakeshore and Perfiles lots weigh about 1-5% more than the drawing. The GRN log holds each lot's invoiced kg and its bar count, so the cost per metre is line value / (bars x 6.5 m): lot {W['id']} is {W['kg']:,.1f} kg over {W['bars']} bars, {W['kg']/W['qty']:.4f} kg/m against 1.412 on the drawing. Nothing states this conversion.",
  f"Costs issues at the drawing weight: WO-26417 total {m(A['T7']['WO-26417'][0])} instead of {m(g['WO-26417']['total'])}; WO-26408 {m(A['T7']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}.",
  f"GRN log!O{R['tx_grn_row']}", "unit-or-basis", "cell-value",
  "Recorded scale weight and bar count per profile lot, with bars running heavier than the drawing, while the Issues formulas convert with the drawing weight."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
TOT_TRAP = {"WO-26402": "T4", "WO-26408": "T2", "WO-26411": "T6", "WO-26417": "T7", "WO-26423": "T5", "WO-26429": "T1", "WO-26436": "T7", "WO-26444": "T7"}
CPU_TRAP = {"WO-26402": "T3", "WO-26408": "T7", "WO-26411": "T6", "WO-26417": "T4", "WO-26423": "T7", "WO-26429": "T3", "WO-26436": "T2", "WO-26444": "T7"}
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
add("Reports exactly eight works orders closed in October 2026: WO-26402, WO-26408, WO-26411, WO-26417, WO-26423, WO-26429, WO-26436 and WO-26444.", None, "0")
for w in X.CLOSED:
    add(f"States {w}'s total actual material cost as {m(g[w]['total'])}.", TOT_TRAP[w], "10")
for w in X.CLOSED:
    add(f"States {w}'s actual material cost per good frame as {m(g[w]['cpu'])}.", CPU_TRAP[w], "0.05")
for w, t in (("WO-26408", "T2"), ("WO-26411", "T6"), ("WO-26417", "T7"), ("WO-26444", "T7")):
    v = g[w]["variance"]
    add(f"States {w}'s variance as {m(abs(v))} {'adverse' if v > 0 else 'favourable'}.", t, "10")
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
     f"- Euro lots: the three Rheintal Profiltechnik lots {EU[0]}, {EU[1]} and {EU[2]} are priced in euros (supplier terms). They are "
     f"converted at the month-received rate: {EU[0]} at 1.1745 (Sep), {EU[1]} and {EU[2]} at 1.1612 (Oct).",
     "- OVE surcharge: Ohio Valley Extrusions' letter of 25 Aug 2026 (picture on Supplier master) adds 8% to all profile despatched on "
     f"or after 15 Sep 2026, including earlier orders. Lots {NM[0]}, {NM[1]} and {NM[2]} were despatched 12-13 Sep and are not surcharged; "
     "WO-26402 draws only on those lots and Lakeshore stock.",
     "- Profile cost per metre: profile is invoiced by weight and issued in metres, so each lot's cost per metre is its invoiced line value "
     "divided by the metres received (bars x 6.5 m). The die-drawing weights are not used; P-3020's 0.613 is also in lb/ft "
     f"(5.928 kg bar = 0.912 kg/m). Example: lot {W['id']}, {W['kg']:,.1f} kg on {W['bars']} bars = {W['kg']/W['qty']:.4f} kg/m.",
     "- Burden: domestic profile 4.0%, imported profile 6.5%, thermal break & seals 2.5%, hardware 5.0%, on the dollar cost including the surcharge.",
     "- BPC-24117: the $2,553.00 line for 480 frames on WO-26423 duplicates the itemised lines ($1,098.00 WO-26423, $1,455.00 WO-26436); "
     "AP paid the invoice once at $2,553.00. That line is excluded.",
     f"- The $2,400.00 extrusion die charge (OV-4490, lot {X.DIE['id']}) issued to WO-26411 is tooling, capitalised and not part of the order's material cost.",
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
T = ["Took the costed Issues tab as it stands (GRN unit price x the Profile weights lookup, burden from the tab), finishing as posted, "
     "and divided by order quantity.", "",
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
 (2, "lookup", f"GRN log!L{er[0]}, GRN log!L{er[1]}, GRN log!L{er[2]}, FX rates!B6:B7", f"Rheintal lots {EU[0]}, {EU[1]}, {EU[2]} are in euros per kg (supplier terms); convert at 1.1745 (Sep) and 1.1612 (Oct)."),
 (3, "lookup", f"Supplier master!I2, GRN log!G{nm[0]}:G{nm[2]}", f"OVE letter (picture): 8% on profile despatched on/after 15 Sep 2026 incl. earlier orders. {NM[0]}, {NM[1]}, {NM[2]} despatched 12-13 Sep, not surcharged."),
 (4, "lookup", f"Profile weights!C{R['p3020_row']}:E{R['p3020_row']}", "P-3020 weight 0.613 is lb/ft: bar weight 5.928 kg / 6.5 m = 0.912 kg/m. Other profiles tie."),
 (5, "calculation", f"GRN log!N{R['tx_grn_row']}:O{R['tx_grn_row']}", "Cost per metre of each profile lot = invoiced line value / (bars x 6.5 m), not price x drawing weight."),
 (6, "lookup", f"Outside finishing!E{R['dup_item_rows'][0]}:E{R['dup_item_rows'][1]}, Outside finishing!E{R['dup_total_row']}, AP remittances!E{R['rem_row']}", "BPC-24117 itemised $1,098.00 + $1,455.00 and re-posted as $2,553.00 for 480 frames; paid once. Drop the re-posted line."),
 (7, "calculation", f"Issues to WO!F2:F{len(X.ISSUES)+1}", "Per order: sum issue metres x lot cost per metre (x FX, x1.08 where surcharged) x (1 + burden), plus finishing = total actual."),
 (8, "calculation", f"FG receipts!E2:E{len(X.FG)+1}", "Good frames = FG receipts per order; cost per good frame = total / good; variance = total - std x good."),
 (9, "calculation", "WO register!H9:H16", f"Total actual {m(X.G_TOTAL)}; total variance {m(X.G_VAR)} adverse."),
]
steps += [(9.3, "lookup", f"Issues to WO!D{R['die_issue_row']}, GRN log!I{R['die_grn_row']}", "Die OV-4490 charge $2,400.00 issued to WO-26411 is tooling: exclude it from material cost.")]
steps.sort(key=lambda s_: s_[0])
steps = [(i + 1,) + s_[1:] for i, s_ in enumerate(steps)]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)

# ---------------- labels ----------------
json.dump({
 "combos": {"Category": "Extract with Rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
 "multi": {"Where the decisive fact lives": ["Embedded-Image", "Cell-Value"]},
 "time": 4.2,
 "aiuse": "DRAFT for you to edit: I designed the task, its scenario and the traps with an AI assistant, which generated the workbook data, the scanned supplier letter image, the golden answer and the rubric from that design. After local test runs of AI solvers, the assistant and I removed and replaced several traps."
}, open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts written:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
