"""Generate every task part except the prompt (the prompt is the user's own writing - see prompt_checklist.md)."""
import json, csv, os
import design as X
from ablate import line as _line
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g = X.golden; n = X.naive
m = lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"
m4 = lambda v: f"${v:,.4f}"
A = {T: _line((T,)) for T in ["T1", "T2", "T3", "T4", "T4b", "T5", "T6", "T7", "T8", "T9", "T10", "T11", "T12", "T13"]}
r1, r2, r3 = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r["cpart"] in ("NS-45310", "NS-46602", "NS-44121")][:3]
RQ3 = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r.get("q3")]
RJUN = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r.get("q3") is False and r["date"].month == 7][0]
CI, CO = X.CUT_IN, X.CUT_OUT
capped = [cp for cp in X.SHIPPING if g[cp]["capped"] < g[cp]["adj"]]

TRAPS = [
 ("T1", f"Clause 7.4 on the Contract terms tab limits the adjustment to 6% of the piece price, but the whole row is struck through: Amendment No. 2 (14 Aug 2026, clause 9.2) deleted it for shipments from 1 July 2026. A small note under the table says deleted wording is kept in its place, crossed out, but only the strikethrough shows which wording, and it is a struck text run inside the cell rather than a cell-level font, so the text still reads as a live clause, and the Q2 claim tab (filed before the amendment) applies the 6% limit with live formulas. Five of the six parts would be cut back by the limit.",
  f"Applies the 6% limit: NS-44120 {m4(A['T1'][0]['NS-44120'][1])} per piece instead of {m4(g['NS-44120']['adj'])}; total adjustment {m(A['T1'][1])} instead of {m(X.G_TOTAL)}.",
  f"Contract terms!C{R['strike_row']}", "superseded-content", "cell-value",
  "Kept the deleted 6% limit clause in the terms table with its text struck through as a rich-text run, and left the prior quarter's claim with a live 6% limit column."),
 ("T2", f"MetalsWire's correction notice (an uncaptioned picture on the Index tab) corrects the HRC Midwest assessments for weeks ending 15 May 2026 (1,112 to 1,058) and 22 May 2026 (1,107 to 1,053). The Index tab and its quarter-average block still hold the published figures. Clause 7.6 says corrected values are used, so the Q2 2026 quarter index is {X.Q2_AVG:,.4f}, not {X.Q2_PUB:,.4f}.",
  f"Uses the published index: NS-48230 {m4(A['T2'][0]['NS-48230'][1])} per piece instead of {m4(g['NS-48230']['adj'])}; balance to bill {m(A['T2'][2])} instead of {m(X.G_BAL)}.",
  f"Index!B{R['corr_rows'][0]}", "non-cell-fact", "embedded-image",
  "Left the two May weeks at their published values in the feed and its AVERAGEIFS block, with the publisher's correction only in a pasted e-mail picture placed below the averages."),
 ("T3", f"Clause 7.5 counts pieces by ASN ship date. {CI['asn']} (1,050 NS-45310) shipped 30 Sep 2026 but was invoiced 2 Oct 2026, so it is in Q3; {CO['asn']} (600 NS-44120) shipped 30 Jun 2026 and was invoiced 1 Jul 2026, so it is not.",
  f"Counts by invoice date: NS-45310 {A['T3'][0]['NS-45310'][0]:,} pieces instead of {g['NS-45310']['pieces']:,}, NS-44120 {A['T3'][0]['NS-44120'][0]:,} instead of {g['NS-44120']['pieces']:,}.",
  f"Shipments!B{R['cut_in_row']}", "either-or-rule", "cell-value",
  "Put one Lansing shipment on each quarter-end day with an invoice dated in the next quarter."),
 ("T4", f"Clause 7.5 nets only pieces returned against shipments made in the quarter. {RQ3[0]['no']} (450 NS-45310) and {RQ3[1]['no']} (200 NS-46602) are against Q3 ASNs and are netted. {RJUN['no']} (600 NS-44121, dated 9 Jul 2026) is against a June ASN and belongs to Q2.",
  f"Nets every Lansing return dated in Q3: NS-44121 {A['T4'][0]['NS-44121'][0]:,} pieces instead of {g['NS-44121']['pieces']:,}.",
  f"Returns!F{R['rma_rows'][RJUN['no']]}", "excluded-candidate", "cell-value",
  "Dated one Lansing return in early July against a June shipment, among returns that are against Q3 shipments."),
 ("T5", "Norvane's Hermosillo plant (ship-to 4470) buys three of the same part numbers under a separate fixed-price agreement with no steel adjustment (Customers tab). Clause 1.2 and 7.5 limit the adjustment to ship-to 4410.",
  f"Includes Hermosillo: NS-44120 {A['T5'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}.",
  f"Customers!E{R['hmo_row']}", "wrong-source", "cell-value",
  "Shipped the same customer part numbers to a second Norvane plant, with customer code NVS-HMO, in the same ASN log."),
 ("T6", "Four Lansing shipments in Q3 are no-charge samples (unit price $0.00): 400 NS-44120, 250 NS-44121, 300 NS-46602 and 500 NS-47015. Clause 7.5 applies to pieces shipped and invoiced at the Appendix B piece price; samples invoiced at $0.00 carry no steel adjustment.",
  f"Counts the samples: NS-44120 {A['T6'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}, and the same on three other parts.",
  f"Shipments!H{R['sample_rows'][0]}", "excluded-candidate", "cell-value",
  "Shipped four sample lots to Lansing at a zero unit price among the normal priced lines."),
]
MK1, MK2 = X.MK1, X.MK2
TRAPS += [
 ("T7", f"{MK1['asn']} ({MK1['date']:%d %b %Y}, {MK1['qty']:,} pieces to Lansing) is keyed as customer part NS-47051, which does not exist. Its Calder part C-71745 and unit price $5.85 are NS-47015's, so the pieces belong to NS-47015. The digits were transposed when the ASN was keyed; nothing flags it.",
  f"Filters on the customer part number: NS-47015 {A['T7'][0]['NS-47015'][0]:,} pieces instead of {g['NS-47015']['pieces']:,}.",
  f"Shipments!E{R['mk1_row']}", "dirty-data", "cell-value",
  "Keyed one NS-47015 ASN line with the customer part's last two digits swapped, keeping the correct Calder part number and price."),
 ("T8", f"{MK2['asn']} ({MK2['date']:%d %b %Y}, {MK2['qty']:,} pieces to Lansing) is keyed as customer part NS-48320, which does not exist. Its Calder part C-71890 and unit price $12.60 are NS-48230's, so the pieces belong to NS-48230.",
  f"Filters on the customer part number: NS-48230 {A['T8'][0]['NS-48230'][0]:,} pieces instead of {g['NS-48230']['pieces']:,}.",
  f"Shipments!E{R['mk2_row']}", "dirty-data", "cell-value",
  "Keyed one NS-48230 ASN line with two digits of the customer part transposed, keeping the correct Calder part number and price."),
]
PEND = sorted(X.PENDING, key=lambda r: r["no"])
plist = "; ".join(f"{r['no']} ({r['qty']} {r['cpart']})" for r in PEND)
hid = sorted(R['hidden_rows'])
TRAPS += [
 ("T9", f"The Returns tab is saved with a filter on Status = \"Credited\", which hides the RMAs whose credit memo has not been raised yet. Four of the hidden rows are Lansing returns against Q3 shipments: {plist}. The parts were received back, and clause 7.5 nets pieces returned under RMA against shipments of the quarter.",
  f"Nets only the returns on show: NS-44120 {A['T9'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}, and the same on NS-44121, NS-45310 and NS-46602.",
  f"Returns!I{hid[0]}:I{hid[-1]}", "hidden-member", "filtered-row",
  "Saved the Returns tab with an autofilter showing only credited RMAs; four recent Lansing returns against Q3 shipments are credit-pending and so hidden, and the SUBTOTAL under the list adds only the rows on show."),
 ("T12", "Clause 7.5 on the Contract terms tab is a redline: the closing words ', once the credit memo for them has been issued' are struck through (deleted by Amendment No. 2), but only as a struck run inside the cell, so the text still reads as one live sentence. Returns against Q3 shipments come off whether or not the credit memo has been raised, so the four credit-pending RMAs are netted.",
  f"Keeps the deleted condition and leaves out the credit-pending returns: NS-44120 {A['T12'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}, NS-45310 {A['T12'][0]['NS-45310'][0]:,} instead of {g['NS-45310']['pieces']:,}.",
  f"Contract terms!C{R['c75_row']}", "superseded-content", "cell-value",
  "Struck through only the closing phrase of clause 7.5 as a rich-text run, leaving the rest of the sentence live."),
]
V1, V2 = X.VOIDS
TRAPS += [
 ("T10", f"Two Lansing ASN lines in Q3 were cancelled and re-sent: {V1['asn']} ({V1['date']:%d %b %Y}, {V1['qty']:,} NS-44121) was re-sent as {V1['reissue']['asn']} on {V1['reissue']['date']:%d %b}, and {V2['asn']} ({V2['date']:%d %b %Y}, {V2['qty']:,} NS-48230) as {V2['reissue']['asn']} on {V2['reissue']['date']:%d %b}. Only the cell note on each cancelled ASN says Norvane's EDI rejected it and nothing shipped on it; the cancelled line still shows the same part, quantity, price and invoice number as the re-sent one. Clause 7.5 counts pieces shipped, so each shipment counts once.",
  f"Counts the cancelled ASNs as shipments: NS-44121 {A['T10'][0]['NS-44121'][0]:,} pieces instead of {g['NS-44121']['pieces']:,}, NS-48230 {A['T10'][0]['NS-48230'][0]:,} instead of {g['NS-48230']['pieces']:,}.",
  f"Shipments!A{R['void_rows'][0]}", "dirty-data", "cell-comment",
  "Left two cancelled ASNs in the shipment export, each a day before its re-sent ASN with the same quantity and invoice number, and put the cancellation only in a cell note on the ASN."),
]
TRAPS += [
 ("T11", f"Appendix B lists the blank weights of NS-47015 and NS-48230 in kilograms, not pounds: the cells read {X.P['NS-47015']['ap_blank']} and {X.P['NS-48230']['ap_blank']} with a \"kg\" number format, under a column headed 'Blank weight (lb)'. Clause 7.2 works in lb, so they convert to 3.48 lb and 2.36 lb (the Part master tab carries the same parts at 3.48 and 2.36 lb). The Q2 claim tab pulled the kg figures as if they were lb.",
  f"Uses the kg figures as lb: NS-47015 {m4(A['T11'][0]['NS-47015'][1])} per piece instead of {m4(g['NS-47015']['adj'])}, NS-48230 {m4(A['T11'][0]['NS-48230'][1])} instead of {m4(g['NS-48230']['adj'])}.",
  f"Appendix B!E{R['ap_rows']['NS-47015']}:E{R['ap_rows']['NS-48230']}", "unit-or-basis", "number-format-masked",
  "Entered two parts' weights from their metric drawings in kg, with the unit only in the cells' number format, under a column headed in lb; the Part master keeps the lb figures."),
]
TRAPS += [
 ("T13", f"The MetalsWire feed on the Index tab is dated by week commencing (the column header says so), but clause 7.3 averages the assessments for the weeks ENDING in the quarter. Filtering the feed's own dates to April-June drops the week ending 3 Apr 2026 (dated 30 Mar) and picks up the week ending 3 Jul 2026 (dated 29 Jun). The Index tab's own quarter-average block makes the same slip. The correct Q2 2026 weeks are those ending 3 Apr to 26 Jun.",
  f"Averages the weeks commencing in Q2: Q2 index {X.Q2_COMM:,.4f} instead of {X.Q2_AVG:,.4f}, so NS-44120 {m4(A['T13'][0]['NS-44120'][1])} per piece instead of {m4(g['NS-44120']['adj'])}, and every other rate moves too.",
  f"Index!A1, Index!A{R['wk_apr3_row']}, Index!A{R['wk_jul3_row']}", "unit-or-basis", "cell-value",
  "Kept the MetalsWire feed dated by week commencing, as the data service delivers it, while the contract counts weeks ending; the quarter-average block beside it filters on the feed dates."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]}, open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
add("Lists exactly six customer parts in the table.", None, "0")
PCS = {"NS-44120": "T5", "NS-44121": "T4", "NS-45310": "T3", "NS-46602": "T6", "NS-47015": "T7"}
for cp, t in PCS.items():
    add(f"States {cp}'s Q3 pieces as {g[cp]['pieces']:,}.", t, "0")
add(f"States NS-48230's Q3 pieces as {g['NS-48230']['pieces']:,}.", "T8", "0")
ADJ = {"NS-44120": "T1", "NS-44121": "T1", "NS-45310": "T1", "NS-46602": "T1", "NS-47015": "T11", "NS-48230": "T2"}
for cp, t in ADJ.items():
    add(f"States {cp}'s adjustment per piece as {m4(g[cp]['adj'])}.", t, "0.00005")
AMT = {"NS-44120": "T12", "NS-44121": "T10", "NS-45310": "T9", "NS-46602": "T6", "NS-47015": "T7", "NS-48230": "T8"}
for cp, t in AMT.items():
    add(f"States {cp}'s adjustment amount as {m(g[cp]['amount'])}.", t, "1")
add(f"States the total Q3 2026 steel adjustment as {m(X.G_TOTAL)}.", "T13", "1")
add("Identifies DM-6619 as the interim memo deducted from the Q3 total.", None, "0")
add(f"States the balance to bill (the total adjustment minus the interim memo already billed) as {m(X.G_BAL)}.", None, "1")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit], open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference ----------------
N46 = [(i, s) for i, s in enumerate(X.SHIP_X, 2) if s["cust"] == "NVS-LAN" and s["cpart"] == "NS-46602" and X.Q3a <= s["date"] <= X.Q3b and not s["nc"]]
N46x = [t for t in N46 if t[1]["asn"] == "ASN-59051"][0]
rr = lambda rows: ", ".join(str(x) for x in rows)
L = ["Customer part | Pieces | Adjustment per piece | Adjustment amount"]
for cp in X.SHIPPING:
    L.append(f"{cp} | {g[cp]['pieces']:,} | {m4(g[cp]['adj'])} | {m(g[cp]['amount'])}")
L += ["", f"Total Q3 2026 steel adjustment: {m(X.G_TOTAL)}", f"Less interim memo (DM-6619): {m(X.INTERIM)}", f"Balance to bill: {m(X.G_BAL)}", "",
     "How I got there",
     f"- Rate. Q3 shipments are priced off the Q2 2026 MetalsWire average against the ${X.BASE:,.2f} Q4 2025 base (Contract terms!C12, clause 7.1). "
     "The rise in dollars per short ton is divided by 2,000 and multiplied by each part's blank weight (Appendix B!E4:E9), then rounded to four decimals.",
     f"- Which weeks. The feed on the Index tab is dated by week commencing (Index!A1), while clause 7.3 counts the weeks ending in the quarter. "
     f"Q2 2026 is therefore the 13 weeks ending 3 Apr to 26 Jun (rows {R['wk_apr3_row']} to {R['wk_jul3_row']-1}, dated 30 Mar to 22 Jun), not the rows dated in April to June.",
     f"- Index correction. The MetalsWire correction notice is the picture anchored at Index!E13. It corrects week ending 15 May 2026 to 1,058 and "
     f"22 May 2026 to 1,053; the feed in Index!B{R['corr_rows'][0]} and Index!B{R['corr_rows'][1]} still shows the published 1,112 and 1,107. "
     f"Index!I{R['q2_avg_row']} shows {X.Q2_COMM_PUB:,.4f} because it uses those published values and also the wrong 13 weeks. Clause 7.6 says to use corrected values, so the Q2 average is {X.Q2_AVG:,.4f}.",
     f"- No 6% limit. Clause 7.4 (Contract terms!A{R['strike_row']}:C{R['strike_row']}) is struck through, and Amendment No. 2 (Contract terms!C{R['amend_row']}) "
     f"changes Schedule 7 for shipments from 1 July 2026. The Q2 claim tab still applies 6%, but that was filed before the amendment. "
     f"With the limit, {', '.join(capped)} would have been cut back.",
     f"- Quarter by ship date. {CI['asn']} (Shipments!B{R['cut_in_row']}, 1,050 NS-45310) shipped 30 Sep and counts although invoiced 2 Oct; "
     f"{CO['asn']} (Shipments!B{R['cut_out_row']}, 600 NS-44120) shipped 30 Jun and does not.",
     "- Lansing only. Hermosillo (ship-to 4470) buys on a fixed-price agreement with no steel clause (Customers!E3), so its lines are left out.",
     f"- Samples. Four $0.00 sample lots (Shipments!H{R['sample_rows'][0]}, H{R['sample_rows'][1]}, H{R['sample_rows'][2]}, H{R['sample_rows'][3]}: "
     "300 NS-46602, 500 NS-47015, 400 NS-44120, 250 NS-44121) aren't invoiced at the Appendix B price, so they're out.",
     f"- Weights in kg. Appendix B!E{R['ap_rows']['NS-47015']} and E{R['ap_rows']['NS-48230']} show {X.P['NS-47015']['ap_blank']} kg and {X.P['NS-48230']['ap_blank']} kg (the number format says kg, the header says lb). "
     "Converted at 2.20462 lb/kg they are 3.48 lb and 2.36 lb, which matches the Part master.",
     f"- Mistyped part numbers. {MK1['asn']} (Shipments!E{R['mk1_row']}) says NS-47051 and {MK2['asn']} (Shipments!E{R['mk2_row']}) says NS-48320; "
     f"neither part exists, and their Calder part numbers and prices make them NS-47015 ({MK1['qty']:,}) and NS-48230 ({MK2['qty']:,}).",
     f"- Cancelled ASNs. The notes on {V1['asn']} (Shipments!A{R['void_rows'][0]}) and {V2['asn']} (Shipments!A{R['void_rows'][1]}) say they were "
     f"rejected and re-sent as {V1['reissue']['asn']} and {V2['reissue']['asn']}, so those {V1['qty']:,} NS-44121 and {V2['qty']:,} NS-48230 count once.",
     f"- Returns. {RQ3[0]['no']} (Returns!E{R['rma_rows'][RQ3[0]['no']]}, 450 NS-45310) and {RQ3[1]['no']} (Returns!E{R['rma_rows'][RQ3[1]['no']]}, 200 NS-46602) "
     f"come off. {RJUN['no']} (Returns!F{R['rma_rows'][RJUN['no']]}, 600 NS-44121) is against a June shipment, so it stays in Q2. The Returns tab is saved "
     "filtered to credited RMAs; clearing it shows four more Lansing returns against Q3 shipments with the credit still pending: "
     + "; ".join(f"{r['no']} (Returns!E{R['rma_rows'][r['no']]}, {r['qty']} {r['cpart']})" for r in PEND) + ". "
     f"Clause 7.5 (Contract terms!C{R['c75_row']}) once made a return wait for its credit memo, but that closing condition is struck through, so these come off too.",
     f"- NS-46602 count. {len(N46)} priced Lansing lots shipped in Q3 (Shipments!G{N46[0][0]} to G{N46[-1][0]}, including {N46x[1]['asn']} for {N46x[1]['qty']} on Shipments!G{N46x[0]}) add up to {sum(s['qty'] for _, s in N46):,}. "
     f"Less RMA-3318 (200) and RMA-3328 (150), that leaves {g['NS-46602']['pieces']:,}.",
     f"- Interim memo. DM-6619 (Steel memos!A{R['interim_row']}:F{R['interim_row']}) billed {m(X.INTERIM)} for July shipments and is deducted under clause 7.7."]
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap test answer ----------------
T = ["Took the contract terms as listed (incl. the 6% limit), Appendix B weights as shown, the Q2 average from the Index tab's own block (feed dates April-June), and Norvane shipments by invoice date, net of Q3 returns.", "",
     "Customer part | Pieces | Adjustment per piece | Adjustment amount"]
for cp in X.SHIPPING:
    T.append(f"{cp} | {n[cp]['pieces']:,} | {m4(n[cp]['adj'])} | {m(n[cp]['amount'])}")
T += ["", f"Total Q3 2026 steel adjustment: {m(X.N_TOTAL)}", f"Less interim memo DM-6619: {m(X.INTERIM)}", f"Balance to bill: {m(X.N_BAL)}"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- annotation ----------------
steps = [
 (1, "lookup", "Contract terms!C12:C18", f"Schedule 7: base ${X.BASE:,.2f}/st; adj = (quarter index - base)/2000 x blank wt, 4 dp; Q3 uses Q2 average; ship-to 4410 by ASN date, net of returns against Q3 shipments; corrected values used."),
 (2, "lookup", f"Contract terms!A{R['strike_row']}:C{R['strike_row']}, Contract terms!C{R['amend_row']}", "Clause 7.4 (6% limit) is struck through - deleted by Amendment No. 2 from 1 Jul 2026. No limit."),
 (3, "lookup", "Index!E13", f"Correction notice picture anchored at Index!E13: 15 May 1,058 and 22 May 1,053 replace the published 1,112 and 1,107 in Index!B{R['corr_rows'][0]}:B{R['corr_rows'][1]}."),
 (4, "calculation", f"Index!A2:B{len(X.INDEX)+1}", f"Feed dates are week commencing; add 4 days to get week ending. Q2 2026 = weeks ending 3 Apr to 26 Jun (Index!A{R['wk_apr3_row']} to A{R['wk_jul3_row']-1}), 13 weeks with the two corrections = {X.Q2_AVG:,.4f}."),
 (5, "calculation", "Appendix B!A4:E9", f"Adjustment per piece for each of the six parts from its blank weight in lb; Appendix B!E{R['ap_rows']['NS-47015']}:E{R['ap_rows']['NS-48230']} are in kg (number format), so convert to 3.48 lb and 2.36 lb."),
 (6, "lookup", f"Shipments!A2:K{len(X.SHIP_X)+1}, Customers!A2:E6", f"Q3 pieces: ship-to 4410 only (Hermosillo excluded), by ship date (30-Sep in, 30-Jun out), excluding $0.00 samples; drop {V1['asn']} and {V2['asn']} (cell notes: cancelled ASNs re-sent as {V1['reissue']['asn']} and {V2['reissue']['asn']})."),
 (7, "lookup", f"Returns!A2:I{len(X.RMAS)+1}", f"Net {RQ3[0]['no']} and {RQ3[1]['no']} (against Q3 ASNs); {RJUN['no']} is against a June ASN - not netted. Clear the Status filter: {', '.join(r['no'] for r in PEND)} (credit pending, hidden) are against Q3 ASNs - netted, because the credit-memo condition in clause 7.5 is struck through."),
 (8, "calculation", f"Steel memos!F{R['interim_row']}", f"Amounts = pieces x adj; total {m(X.G_TOTAL)}; less interim DM-6619 {m(X.INTERIM)}; balance {m(X.G_BAL)}."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"combos": {"Category": "Extract with rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
           "multi": {"Where the decisive fact lives": ["A picture in the sheet"]}, "time": 5,
           "aiuse": open(os.path.join(D, "aiuse.md")).read().strip()},
          open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts written:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
