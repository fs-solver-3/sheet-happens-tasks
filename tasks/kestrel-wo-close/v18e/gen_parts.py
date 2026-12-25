"""Generate every task part except the prompt (the prompt is the user's own writing — see prompt_checklist.md)."""
import datetime as dt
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
A = {T: _line((T,)) for T in ["T1", "T2", "T2x", "T3", "T4", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12", "T13", "T14", "T15", "T16", "T17", "T20", "T21"]}
MIS = [f for f in X.FIN if f.get("misposted")][0]
MFG = [r for r in X.FG if r.get("misfiled")][0]
EU = [L["id"] for L in X.LOTS if L["eur"]]
TXI = X.TX_ISSUE["no"]; TXL = X.TX["id"]
TRAPS = [
 ("T1", f"Three Rheintal Profiltechnik lots ({EU[0]}, {EU[1]}, {EU[2]}) are priced in euros per kg. The euro shows only in the cell number format of the Unit price and Line value cells, deep in a {len(X.LOTS)}-line GRN log where every other price is in dollars. They are converted at the FX tab rate for the month received (Sep 1.1745, Oct 1.1612).",
  f"Takes the euro prices as dollars: WO-26411 total {m(A['T1']['WO-26411'][0])} and WO-26429 {m(A['T1']['WO-26429'][0])} instead of {m(g['WO-26411']['total'])} and {m(g['WO-26429']['total'])}.",
  f"GRN log!L{er[0]}", "unit-or-basis", "number-format-masked",
  "Entered the three Rheintal lots at their EUR prices with a euro number format on Unit price and Line value; every other money cell uses one plain dollar format."),
 ("T2", "Ohio Valley Extrusions' signed letter of 25 Aug 2026 is an uncaptioned picture on the Supplier master tab. It adds an 8% surcharge to all extruded profile shipped on or after 15 Sep 2026, including earlier orders. The GRN log carries only the PO price. Lots despatched 12 and 13 Sep but received 16 Sep are not surcharged.",
  f"Values OVE profile at the PO price: WO-26408 total {m(A['T2']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}; or surcharges by received date: WO-26402 {m(A['T2x']['WO-26402'][0])} instead of {m(g['WO-26402']['total'])}.",
  "Supplier master!I2", "non-cell-fact", "embedded-image",
  "Put the surcharge only in a scanned supplier letter embedded as a picture beside the supplier rows, with nothing pointing to it; set three OVE lots to despatch 12-13 Sep and arrive 16 Sep."),
 ("T3", "Cost per frame is the order's actual cost divided by the frames booked into finished goods (FG receipts), not the order quantity. Saw and assembly losses of 3-7% leave fewer good frames than ordered. Nothing in the file names yield or scrap.",
  f"Divides by order quantity: WO-26411 {m(A['T3']['WO-26411'][1])} per frame instead of {m(g['WO-26411']['cpu'])}; every order's cost per frame is understated.",
  f"FG receipts!E2, WO register!D{R['closed_rows']['WO-26411']}", "unit-or-basis", "cell-value",
  "Booked good frames only in the FG receipts log; the WO register shows the larger order quantity."),
 ("T4", "Profile is priced per kg and issued in metres. The Issues tab converts with the Weight column of the Profile weights table, which its own formulas use. P-3020's weight is entered as 0.613 lb/ft with no unit label. Its bar weight of 5.928 kg over a 6.5 m bar gives 0.912 kg/m, exactly 1.488 times the table entry. For the other three profiles the two columns agree.",
  f"Uses 0.613 kg/m for P-3020: WO-26408 total {m(A['T4']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}; every order with sash profile understated by about $2,500-3,200.",
  f"Profile weights!C{R['p3020_row']}", "unit-or-basis", "cell-value",
  "Entered P-3020's weight from the die drawing in lb/ft without converting or labelling it, beside a bar-weight column in kg that the other rows agree with."),
 ("T5", f"Issue {TXI} (120 m of P-3010 from OVE lot {TXL}) is booked to WO-26471 on 08-Oct-26. Nothing on the Issues tab looks wrong: WO-26471 is a released KF-450 order that uses P-3010. Only the pick list shows it: WO-26417's pick line for lot {TXL} and 120 m carries issue ref {TXI}, and WO-26471 has no pick line for it. Without it, WO-26417's P-3010 usage is about 8% below its bill of materials; with it, usage is in line with the other KF-300 orders. The digits were transposed, so the issue belongs to WO-26417.",
  f"Leaves the 120 m on WO-26471: WO-26417 total {m(A['T5']['WO-26417'][0])} instead of {m(g['WO-26417']['total'])}.",
  f"Issues to WO!C{R['tx_issue_row']}, Pick lists!F{R['tx_pick_row']}", "dirty-data", "cell-value",
  "Keyed one issue to WO-26471 instead of WO-26417 (transposed digits) after WO-26471 was released, so the row looks normal; WO-26417's pick line keeps the issue reference."),
 ("T6", f"Buckeye Powder Coat invoice BPC-24117 is itemised to WO-26423 ($1,098.00, 180 frames) and WO-26436 ($1,455.00, 300 frames), and re-posted on WO-26423 as one $2,553.00 line for 480 frames under the same invoice number. AP remittances show BPC-24117 paid once at $2,553.00, so that line is a duplicate.",
  f"Keeps the re-posted line: WO-26423 total {m(A['T6']['WO-26423'][0])} instead of {m(g['WO-26423']['total'])}.",
  f"Outside finishing!E{R['dup_total_row']}, AP remittances!E{R['rem_row']}", "decoy-value", "cell-value",
  "Posted the invoice total as an extra coating line on WO-26423 under the same invoice number as its itemised lines, among many genuine multi-line invoices."),
 ("T7", "The shop-floor Quality log, kept by QA outside the ERP, records on 27-Oct-26 that 12 WO-26436 frames failed final audit after being booked into finished goods. They were scrapped, and the FG reversal had not yet been raised in the ERP. WO-26436 has 276 good frames, not the 288 in FG receipts. It is one entry among about 90 routine inspection lines.",
  f"Counts the 288 FG receipts: WO-26436 {m(A['T7']['WO-26436'][1])} per good frame instead of {m(g['WO-26436']['cpu'])}.",
  f"Quality log!D{R['qa_row']}", "wrong-source", "cell-value",
  "Recorded the post-booking scrap only in the QA team's own inspection log, among routine pass and rework entries, with the ERP reversal still pending."),
 ("T8", f"Buckeye invoice {MIS['inv']} has a coating line for KF-720 x {MIS['desc'].split(' x ')[1].split()[0]} frames (${MIS['amount']:,.2f}) coded to WO-26411, which is a KF-600 order and already carries its own KF-600 coating line. The KF-720 order WO-26432 has no coating charge at all. The line belongs to WO-26432 and is not part of WO-26411's cost.",
  f"Keeps the line on WO-26411: total {m(A['T8']['WO-26411'][0])} instead of {m(g['WO-26411']['total'])}.",
  f"Outside finishing!D{R['mis_fin_row']}", "wrong-source", "cell-value",
  "Coded one KF-720 coating line to a KF-600 order (WO-26411 instead of WO-26432), leaving the KF-720 order with no coating charge."),
 ("T9", f"FG receipt {MFG['no']} books 24 KF-300 frames under WO-26408, a KF-450 order. The receipt's product does not match the order, and with it WO-26408's receipts (329) would exceed its order quantity of 320. The frames belong to a KF-300 order, so WO-26408 has 305 good frames.",
  f"Counts the receipt: WO-26408 {m(A['T9']['WO-26408'][1])} per good frame instead of {m(g['WO-26408']['cpu'])}.",
  f"FG receipts!D{R['mis_fg_row']}", "wrong-source", "cell-value",
  "Keyed one KF-300 FG receipt under the KF-450 order WO-26408, so that order's receipts exceed its order quantity."),
 ("T10", f"Ohio Valley's one-off $2,400.00 charge for a new P-3040 extrusion die (OV-4490) was received as a GRN line ({X.DIE['id']}) and issued to WO-26411, the first KF-600 order after the die was cut. A die is tooling used for every later order, not material consumed by one, so it is kept out of the order's material cost. The Item master types TL-4490 as 'Tooling'; every item issued to orders as material is typed 'Direct material'.",
  f"Charges the die to the order: WO-26411 total {m(A['T10']['WO-26411'][0])} instead of {m(g['WO-26411']['total'])}.",
  f"Issues to WO!D{R['die_issue_row']}, GRN log!I{R['die_grn_row']}", "excluded-candidate", "cell-value",
  "Received the die charge through the GRN log and issued it to the first order like material, with the class of the supplier's profile."),
 ("T11", f"On 22-Oct the Quality log records 6 WO-26429 frames pulled back from the FG store for a bead gap, re-beaded and re-booked. FG receipts show those 6 frames received again on 23-Oct with no reversal of the first booking. A re-booked frame is not new output, so WO-26429 has 152 good frames, not 158. Nothing in the file states this, and the routine rework entries on other orders do not affect the count.",
  f"Counts the re-booked frames: WO-26429 {m(A['T11']['WO-26429'][1])} per good frame instead of {m(g['WO-26429']['cpu'])}.",
  f"FG receipts!E{R['rerec_fg_row']}, Quality log!G{R['rework_qa_row']}", "aggregation", "cell-value",
  "Re-booked six reworked frames as a fresh FG receipt without reversing the original booking, and logged the pull-back only as a routine rework line in the QA log."),
]

T12I = X.T12_ISSUE; T13I = X.T13_ISSUE
def _lotsum(L, posted=True): return round(sum((x['qty'] if posted else x.get('true_qty', x['qty'])) for x in X.ISSUES if x['lot'] is L and (posted or not x.get('dup'))), 1)
def _lotn(L): return sum(1 for x in X.ISSUES if x['lot'] is L)
OD12 = f"the {_lotn(T12I['lot'])} issues posted against lot {T12I['lot']['id']} add up to {_lotsum(T12I['lot']):,.1f} m, more than the {T12I['lot']['kg']:,.1f} kg received (GRN log!J{R['t12_grn_row']}), which is about {T12I['lot']['kg'] / X.WEIGHT[T12I['item']]:,.0f} m at {X.WEIGHT[T12I['item']]:.3f} kg/m; with {T12I['true_qty']:.1f} m they add up to {_lotsum(T12I['lot'], False):,.1f} m, in line with the receipt"
OD13 = f"the {_lotn(T13I['lot'])} issues posted against lot {T13I['lot']['id']} add up to {_lotsum(T13I['lot']):,.1f} m, more than the {T13I['lot']['qty']:,.1f} m received (GRN log!J{R['t13_grn_row']}); without the repeat they add up to exactly {_lotsum(T13I['lot'], False):,.1f} m"
TRAPS += [
 ("T12", f"Issue {T12I['no']} (P-3060 from Lakeshore lot {T12I['lot']['id']}, WO-26444) is posted as {T12I['qty']:.1f} m. The pick line with that issue ref shows {T12I['true_qty']:.1f} m issued: the tens and units were transposed when it was keyed. The lot was used up, and with the posted figure the issues from it exceed the metres received. Nothing on the Issues tab looks wrong; it only shows when the issues are checked against the pick lists or the lot balance.",
  f"Uses the posted {T12I['qty']:.1f} m: WO-26444 total {m(A['T12']['WO-26444'][0])} instead of {m(g['WO-26444']['total'])}.",
  f"Pick lists!E{R['t12_pick_row']}", "dirty-data", "cell-value",
  "Keyed one WO-26444 issue quantity with two digits swapped, kept the true quantity on its pick line, and sized the lot so the posted figure overdraws it."),
 ("T13", f"Issue {T13I['no']} ({T13I['qty']:.1f} m of GB-12 from lot {T13I['lot']['id']}, WO-26402, {T13I['date']:%d-%b-%y}) repeats the issue of the day before: same order, item, lot and quantity under a new issue number. No pick line carries {T13I['no']}, and with it the issues from the lot exceed what was received. It was keyed twice, so it is left out.",
  f"Keeps both postings: WO-26402 total {m(A['T13']['WO-26402'][0])} instead of {m(g['WO-26402']['total'])}.",
  f"Issues to WO!A{R['t13_issue_row']}", "dirty-data", "cell-value",
  "Re-keyed one WO-26402 seal issue the next day under a new issue number, with no pick line, and sized the lot so the double posting overdraws it."),
]
T14I = X.T14_ISSUE; T15I = X.T15_ISSUE
TRAPS += [
 ("T14", f"Issue {T14I['no']} ({T14I['qty']:.1f} m of {T14I['item']} from lot {T14I['lot']['id']}, {T14I['date']:%d-%b-%y}) is posted to WO-26432. Its pick line, with the same issue ref, is on WO-26423's pick list. Both are KF-720 orders and WO-26432 was already released, so the row looks normal. The order number's digits were transposed, so the issue belongs to WO-26423.",
  f"Leaves it on WO-26432: WO-26423 total {m(A['T14']['WO-26423'][0])} instead of {m(g['WO-26423']['total'])}.",
  f"Pick lists!A{R['t14_pick_row']}", "dirty-data", "cell-value",
  "Keyed one WO-26423 bead issue to WO-26432 (transposed digits, same product), leaving the pick line on WO-26423."),
 ("T15", f"Issue {T15I['no']} ({T15I['qty']:.1f} m of {T15I['item']}, WO-26408) is posted against {T15I['lot']['sup']} lot {T15I['lot']['id']}. Its pick line shows lot {T15I['true_lot']['id']} (Ohio Valley, despatched after 15 Sep, so surcharged), which is the lot actually picked. Both lots had enough stock, so neither balance looks wrong. Costed at the posted lot, the issue misses the surcharge and the price difference.",
  f"Costs it at the posted lot: WO-26408 total {m(A['T15']['WO-26408'][0])} instead of {m(g['WO-26408']['total'])}.",
  f"Pick lists!C{R['t15_pick_row']}", "wrong-source", "cell-value",
  "Posted one WO-26408 profile issue against a cheaper lot of the same item that was sitting in stores; the pick line keeps the lot actually picked."),
]
T16I = X.T16_ISSUE
TRAPS += [
 ("T16", f"Issue {T16I['no']} ({T16I['qty']:.1f} m of P-3010 from Rheintal lot {T16I['lot']['id']}, {T16I['date']:%d-%b-%y}) is posted to WO-26441. Its pick line, with the same issue ref, is on WO-26411's pick list. Both are KF-600 orders and WO-26441 was already released, so the row looks normal. The order number was mis-keyed (1 as 4). Without it, WO-26411's P-3010 usage is about 4% below its bill of materials; with it, usage is in line. The issue belongs to WO-26411 and is in euros like the rest of the lot.",
  f"Leaves it on WO-26441: WO-26411 total {m(A['T16']['WO-26411'][0])} instead of {m(g['WO-26411']['total'])}.",
  f"Pick lists!A{R['t16_pick_row']}", "dirty-data", "cell-value",
  "Split 60 m off a WO-26411 profile issue as its own posting and keyed it to WO-26441 (same product), leaving the pick line on WO-26411."),
]
TRAPS += [
 ("T17", "The Burden rates table shows domestic profile at 4.0%, and the Issues tab's VLOOKUP uses it. A cell comment on that rate (M. Torres, 21-Oct-26) records that the controller approved 4.6% for domestic profile issued from 01-Sep-26 (memo FM-26-114) and that the table has not been updated yet. Every domestic profile issue in the eight orders is dated after 1 September, so all of them carry 4.6%.",
  f"Uses the 4.0% in the table: WO-26444 {m(A['T17']['WO-26444'][1])} per good frame instead of {m(g['WO-26444']['cpu'])}; WO-26402 total {m(A['T17']['WO-26402'][0])} instead of {m(g['WO-26402']['total'])}.",
  f"Burden rates!B{R['brev_row']}", "superseded-content", "cell-comment",
  "Left the old 4.0% in the burden table and the Issues formulas, with the approved 4.6% only in a reviewer's cell comment on the rate."),
]
SW = [L for L in X.LOTS if L.get("swap")]
assert R["swap_asn"][0]["prev"]["date"] == "2026-10-08" and R["swap_asn"][1]["next"]["date"] == "2026-10-09", "ASN neighbour dates changed: update T20 text"
TRAPS += [
 ("T20", f"Two Ohio Valley lots ({', '.join(L['id'] for L in SW)}) have shipping notices ({', '.join(a['asn'] for a in R['swap_asn'])}) dated 10-Sep-26, before the 15-Sep surcharge date. "
  f"The dates cannot be right: each lot's PO is dated after the notice date ({'; '.join(a['lot'] + ' PO ' + format(dt.date.fromisoformat(a['po_date']), '%d-%b-%y') for a in R['swap_asn'])}); "
  f"Ohio Valley numbers its notices in despatch order, and {R['swap_asn'][0]['asn']} and {R['swap_asn'][1]['asn']} fall between {R['swap_asn'][0]['prev']['asn']} (08-Oct-26) and {R['swap_asn'][1]['next']['asn']} (09-Oct-26). "
  "The month between notice and receipt does not give it away: both notices are shipped to the Miamisburg overflow warehouse, and overflow lots are booked in weeks after despatch. "
  "Day and month were swapped when the notice dates were loaded. The lots were despatched 09-Oct-26 and carry the 8% surcharge.",
  "Takes the notice dates as shown and leaves the lots unsurcharged: " + "; ".join(f"{w} total {m(A['T20'][w][0])} instead of {m(g[w]['total'])}" for w in X.CLOSED if w in A['T20'] and abs(A['T20'][w][0] - g[w]['total']) >= 0.005) + ".",
  f"Shipping notices!C{R['swap_asn'][0]['row']}, Shipping notices!C{R['swap_asn'][1]['row']}", "dirty-data", "cell-value",
  "Moved despatch dates off the GRN log onto a separate shipping-notice tab keyed by ASN number, and loaded two Ohio Valley notice dates with day and month swapped (09-Oct read as 10-Sep), on lots that feed five closed orders. Both lots are routed via the overflow warehouse, where weeks between despatch and receipt are normal, so the only proof is the PO dates on the GRN log and the ASN number order."),
]
IP = sorted(X.IPV, key=lambda L: L["recv"])
TRAPS += [
 ("T21", f"Polytherm's invoice {X.IPV_INV} billed the TB-24 thermal break on {', '.join(L['grn'] for L in IP)} (lots {', '.join(L['id'] for L in IP)}) at its contract price of ${X.IPV_PRICE:.2f}/m, and AP paid it as invoiced ({m(X.IPV_AMT)}). "
  f"The POs were raised at the ${IP[0]['price']:.2f} list price, so the GRN log and the Issues tab cost these lots at $1.12. The AP remittances line for {X.IPV_INV} names the three GRNs and says they were invoiced at contract price and paid as invoiced; {m(X.IPV_AMT)} over the {sum(L['qty'] for L in IP):,.0f} m received is ${X.IPV_PRICE:.2f}/m. "
  "The actual cost is the invoiced price; one lot feeds each of WO-26402, WO-26408 and WO-26444.",
  "Costs the lots at the GRN price: " + "; ".join(f"{w} total {m(A['T21'][w][0])} instead of {m(g[w]['total'])}" for w in X.CLOSED if w in A['T21']) + ".",
  f"AP remittances!F{R['ipv_rem_row']}", "wrong-source", "cell-value",
  "Billed three TB-24 receipts at a contract price below the PO price; the GRN log keeps the PO price and the AP remittance line gives only the amount paid, so the price must be worked out from it."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
PRODUCTS_STD = {w: X.PRODUCTS[X.WO[w]['prod']]['std'] for w in X.CLOSED}
TOT_TRAP = {"WO-26402": "T13", "WO-26408": "T15", "WO-26411": "T16", "WO-26417": "T5", "WO-26423": "T14", "WO-26429": "T1", "WO-26436": "T4", "WO-26444": "T12"}
CPU_TRAP = {"WO-26402": "T3", "WO-26408": "T9", "WO-26411": "T10", "WO-26417": "T2", "WO-26423": "T6", "WO-26429": "T11", "WO-26436": "T7", "WO-26444": "T17"}
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
add("Reports results for exactly eight works orders closed in October 2026.", None, "0")
add(f"States WO-26402's standard material cost per frame as {m(PRODUCTS_STD['WO-26402'])}.", None, "0")
for w in X.CLOSED:
    if TOT_TRAP[w] is None: continue   # free line: not graded
    add(f"States {w}'s total actual material cost as {m(g[w]['total'])}.", TOT_TRAP[w], "10")
for w in X.CLOSED:
    add(f"States {w}'s actual material cost per good frame as {m(g[w]['cpu'])}.", CPU_TRAP[w], "0.05")
add(f"States WO-26411's variance as {m(g['WO-26411']['variance'])} adverse.", "T8", "10")
add(f"States WO-26429's variance as {m(g['WO-26429']['variance'])} adverse.", "T20", "10")
add(f"States WO-26436's good frames as {g['WO-26436']['good']}.", "T7", "0")
add(f"States WO-26436's variance as {m(g['WO-26436']['variance'])} adverse.", "T20", "10")
add(f"States WO-26417's variance as {m(g['WO-26417']['variance'])} adverse.", "T20", "10")
add(f"States WO-26429's good frames as {g['WO-26429']['good']}.", "T11", "0")
add(f"States the total actual material cost of the eight orders as {m(X.G_TOTAL)}.", "T2", "25")
add(f"States the total variance (actual minus standard for the good frames) as {m(X.G_VAR)} adverse.", "T21", "25")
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
     f"- Euro lots: the three Rheintal Profiltechnik lots {EU[0]}, {EU[1]} and {EU[2]} are priced in euros (cell number format). They are "
     f"converted at the month-received rate: {EU[0]} at 1.1745 (Sep), {EU[1]} and {EU[2]} at 1.1612 (Oct).",
     "- OVE surcharge: Ohio Valley Extrusions' letter of 25 Aug 2026 (picture on Supplier master) adds 8% to all profile despatched on "
     f"or after 15 Sep 2026, including earlier orders. Lots {NM[0]}, {NM[1]} and {NM[2]} were despatched 12-13 Sep and are not surcharged; "
     "WO-26402 draws its profile only from those three lots.",
     "- Profile weights: profile is priced per kg and issued in metres. P-3020's Weight entry 0.613 is in lb/ft; its bar weight "
     "5.928 kg / 6.5 m = 0.912 kg/m, which is used. P-3010 1.412, P-3040 1.538 and P-3060 0.744 kg/m tie to their bar weights.",
     f"- Lots {', '.join(L['id'] for L in SW)}: their shipping notices {', '.join(a['asn'] for a in R['swap_asn'])} show despatch 10-Sep-26, but each PO is dated after that, and the notice numbers sit between Ohio Valley's 08-Oct and 09-Oct notices (the month to receipt is normal for overflow-warehouse lots); day and month were swapped when the notice date was loaded. They were despatched 09-Oct-26 and are surcharged.",
     f"- Polytherm invoice {X.IPV_INV} (AP remittances, paid {m(X.IPV_AMT)}) billed TB-24 on {', '.join(L['grn'] for L in IP)} (lots {', '.join(L['id'] for L in IP)}) at contract price: {m(X.IPV_AMT)} paid for {sum(L['qty'] for L in IP):,.0f} m is ${X.IPV_PRICE:.2f}/m, against the $1.12 PO price in the GRN log. These lots are costed at $1.04/m.",
     "- Pick lists run to 22-Oct-26; later issues have no pick line and are taken as posted.",
     "- Burden (table rates): domestic profile 4.0% (4.6% from 01-Sep-26, see below), imported profile 6.5%, thermal break & seals 2.5%, hardware 5.0%, on the dollar cost including the surcharge.",
     f"- Issue {TXI} (120 m, lot {TXL}), booked to WO-26471 on 08-Oct-26, belongs to WO-26417: WO-26417's pick line for the same lot "
     "and quantity carries that issue reference, and WO-26471 has none.",
     f"- Issue {T12I['no']} on WO-26444 is posted as {T12I['qty']:.1f} m but its pick line shows {T12I['true_qty']:.1f} m (digits transposed; "
     f"{OD12}). {T12I['true_qty']:.1f} m is used.",
     f"- Issue {T13I['no']} on WO-26402 repeats the previous day's GB-12 issue from lot {T13I['lot']['id']} ({T13I['qty']:.1f} m); it has no pick line "
     f"and {OD13}, so it is excluded.",
     f"- Issue {T14I['no']} ({T14I['item']}, {T14I['qty']:.1f} m) is posted to WO-26432 but picked for WO-26423 (transposed order number); it is charged to WO-26423.",
     f"- Issue {T16I['no']} (P-3010, {T16I['qty']:.1f} m, euro lot {T16I['lot']['id']}) is posted to WO-26441 but picked for WO-26411; it is charged to WO-26411.",
     f"- Issue {T15I['no']} on WO-26408 is posted against lot {T15I['lot']['id']} but its pick line shows lot {T15I['true_lot']['id']}; it is costed at {T15I['true_lot']['id']} (surcharged).",
     "- BPC-24117: the $2,553.00 line for 480 frames on WO-26423 duplicates the itemised lines ($1,098.00 WO-26423, $1,455.00 WO-26436); "
     "AP paid the invoice once at $2,553.00. That line is excluded.",
     f"- Finishing line {MIS['inv']} ({MIS['desc']}, ${MIS['amount']:,.2f}) is coded to WO-26411, a KF-600 order; it is WO-26432's KF-720 coating and is excluded from WO-26411.",
     f"- FG receipt {MFG['no']} (24 KF-300 frames) is keyed under the KF-450 order WO-26408 and is excluded: WO-26408 has 305 good frames.",
     f"- The $2,400.00 extrusion die charge (OV-4490, lot {X.DIE['id']}) issued to WO-26411 is tooling (Item master type 'Tooling'), not part of the order's material cost.",
     "- Domestic profile burden is 4.6% for issues from 01-Sep-26 (controller approval in the cell comment on 'Burden rates'!B5, memo FM-26-114); the table's 4.0% is out of date.",
     "- WO-26429: the 6 frames pulled back from FG for rework on 22-Oct and re-booked on 23-Oct are counted once, so WO-26429 has 152 good frames.",
     "- Good frames are the FG receipts for each order, not the order quantity, less frames scrapped after booking: the Quality log "
     "records 12 WO-26436 frames rejected and scrapped on 27-Oct-26 with the ERP reversal pending, so WO-26436 has 276 good frames.",
     "",
     "Works order | Total actual material cost | Good frames | Actual material cost per good frame | Std $/frame | Variance"]
for w in X.CLOSED:
    G = g[w]
    L.append(f"{w} | {m(G['total'])} | {G['good']} | {m(G['cpu'])} | {m(G['std'])} | {m(abs(G['variance']))} {'adverse' if G['variance'] > 0 else 'favourable'}")
L.append("")
for w in X.CLOSED:
    G = g[w]
    L.append(f"{w}: total actual material cost {m(G['total'])}; {G['good']} good frames; actual material cost per good frame {m(G['cpu'])}; variance {m(abs(G['variance']))} {'adverse' if G['variance'] > 0 else 'favourable'}.")
L.append("")
L.append(f"Total actual material cost: {m(X.G_TOTAL)}")
L.append(f"Total variance: {m(X.G_VAR)} adverse")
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
 (2, "lookup", f"GRN log!L{er[0]}, GRN log!L{er[1]}, GRN log!L{er[2]}, FX rates!B6:B7", f"Rheintal lots {EU[0]}, {EU[1]}, {EU[2]} are in euros per kg (cell format only); convert at 1.1745 (Sep) and 1.1612 (Oct)."),
 (3, "lookup", f"Supplier master!I2, " + ", ".join(f"Shipping notices!C{r}" for r in R["nearmiss_asn_rows"]), f"OVE letter (picture): 8% on profile despatched on/after 15 Sep 2026 incl. earlier orders. {NM[0]}, {NM[1]}, {NM[2]} despatched 12-13 Sep, not surcharged."),
 (3.5, "lookup", ", ".join(f"Shipping notices!A{a['row']}, Shipping notices!C{a['row']}" for a in R['swap_asn']) + ", " + ", ".join(f"GRN log!C{a['grn_row']}, GRN log!F{a['grn_row']}, GRN log!G{a['grn_row']}" for a in R['swap_asn']), f"Notices {', '.join(a['asn'] for a in R['swap_asn'])} (lots {', '.join(L['id'] for L in SW)}) show OVE despatch 10-Sep, but the POs are dated later and the ASN numbers sit between the 08-Oct and 09-Oct notices (both are overflow-warehouse lots, so the month to receipt is normal): day and month swapped when the notices were loaded. True despatch 09-Oct, so surcharged."),
 (4, "lookup", f"Profile weights!C{R['p3020_row']}:E{R['p3020_row']}", "P-3020 weight 0.613 is lb/ft: bar weight 5.928 kg / 6.5 m = 0.912 kg/m. Other profiles tie."),
 (5, "lookup", f"Issues to WO!A2:F{len(X.ISSUES)+1}, Pick lists!A2:F{len(X.PICKS)+1}", f"Reconcile every issue to its pick line by issue ref: {TXI} (120 m, {TXL}) is posted to WO-26471 but picked for WO-26417 - move it."),
 (6, "lookup", f"Outside finishing!E{R['dup_item_rows'][0]}:E{R['dup_item_rows'][1]}, Outside finishing!E{R['dup_total_row']}, AP remittances!E{R['rem_row']}", "BPC-24117 itemised $1,098.00 + $1,455.00 and re-posted as $2,553.00 for 480 frames; paid once. Drop the re-posted line."),
 (7, "calculation", f"Issues to WO!F2:F{len(X.ISSUES)+1}", "Per order: sum issue metres x price/kg x kg/m (x FX, x1.08 where surcharged) x (1 + burden), plus finishing = total actual."),
 (8, "calculation", f"FG receipts!E2:E{len(X.FG)+1}", "Good frames = FG receipts per order; cost per good frame = total / good; variance = total - std x good."),
 (8.5, "lookup", f"Quality log!D{R['qa_row']}:G{R['qa_row']}", "12 WO-26436 frames scrapped after FG booking (reversal pending): 288 - 12 = 276 good frames."),
 (9, "calculation", f"Issues to WO!F2:F{len(X.ISSUES)+1}, Outside finishing!E2:E{len(X.FIN)+1}, FG receipts!E2:E{len(X.FG)+1}, WO register!H9:H16", f"Add up the eight order totals from the issue cost and finishing steps: total actual {m(X.G_TOTAL)}. Add up the eight variances (total minus std $/frame x good frames): total variance {m(X.G_VAR)} adverse."),
]
steps += [(9.1, "lookup", f"Outside finishing!C{R['mis_fin_row']}:E{R['mis_fin_row']}", f"{MIS['inv']} KF-720 coating line coded to WO-26411 (KF-600); WO-26432 has none. Exclude ${MIS['amount']:,.2f} from WO-26411."),
          (9.3, "lookup", f"Issues to WO!D{R['die_issue_row']}, GRN log!I{R['die_grn_row']}, Item master!G{R['die_item_row']}", "Die OV-4490 charge $2,400.00 issued to WO-26411 is typed Tooling on the Item master: exclude it from material cost."),
          (9.4, "lookup", f"Quality log!G{R['rework_qa_row']}, FG receipts!E{R['rerec_fg_row']}", "6 WO-26429 frames re-booked after rework with no reversal: count once, 152 good frames."),
          (5.1, "lookup", f"Issues to WO!F{R['t12_issue_row']}, Pick lists!E{R['t12_pick_row']}", f"{T12I['no']} posted {T12I['qty']:.1f} m, picked {T12I['true_qty']:.1f} m (transposed; {OD12}). Use {T12I['true_qty']:.1f}."),
          (5.2, "lookup", f"Issues to WO!A{R['t13_orig_row']}:F{R['t13_issue_row']}, GRN log!J{R['t13_grn_row']}", f"{T13I['no']} repeats the previous day's {T13I['qty']:.1f} m GB-12 issue to WO-26402; no pick line, and {OD13}. Exclude."),
          (5.3, "lookup", f"Issues to WO!C{R['t14_issue_row']}, Pick lists!A{R['t14_pick_row']}", f"{T14I['no']} posted to WO-26432, picked for WO-26423 (transposed). Move it to WO-26423."),
          (5.4, "lookup", f"Issues to WO!E{R['t15_issue_row']}, Pick lists!C{R['t15_pick_row']}", f"{T15I['no']} posted against lot {T15I['lot']['id']}, picked from {T15I['true_lot']['id']}. Cost it at the picked lot (surcharged)."),
          (5.5, "lookup", f"Issues to WO!C{R['t16_issue_row']}, Pick lists!A{R['t16_pick_row']}", f"{T16I['no']} posted to WO-26441, picked for WO-26411. Move it to WO-26411 (euro lot)."),
          (5.6, "lookup", f"AP remittances!F{R['ipv_rem_row']}, " + ", ".join(f"GRN log!L{r}" for r in R['ipv_grn_rows']), f"Polytherm {X.IPV_INV} billed TB-24 lots {', '.join(L['id'] for L in IP)} at $1.04/m contract price (GRN at $1.12): cost them at $1.04."),
          (9.2, "lookup", f"FG receipts!C{R['mis_fg_row']}:E{R['mis_fg_row']}", f"{MFG['no']} is 24 KF-300 frames on KF-450 order WO-26408 (receipts would reach 329 of 320). Exclude: 305 good frames.")]
steps.sort(key=lambda s_: s_[0])
steps = [(i + 1,) + s_[1:] for i, s_ in enumerate(steps)]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)

# ---------------- labels ----------------
json.dump({
 "combos": {"Category": "Extract with rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
 "multi": {"Where the decisive fact lives": ["A picture in the sheet", "A cell comment", "A number format that hides or rescales", "A cell value"]},
 "time": 3.4,
 "aiuse": "This task was created by me with the help of Claude. I selected the manufacturing cost-close scenario and supervised the entire process. I proposed the traps, the rubric and the procedure. The workbook, the supplier's letter image, the perfect solution and the test solves were produced by the AI. I evaluated each iteration, eliminated one trap and provided actual sources for the date-swap trap."
}, open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts written:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
