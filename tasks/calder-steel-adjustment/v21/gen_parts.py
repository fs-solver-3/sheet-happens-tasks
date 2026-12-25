"""Generate every task part except the prompt (the prompt is the user's own writing - see prompt_checklist.md)."""
import json, csv, os
import design as X
from ablate import line as _line
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g = X.golden; n = X.naive
m = lambda v: f"-${-v:,.2f}" if v < 0 else f"${v:,.2f}"
m4 = lambda v: f"${v:,.4f}"
A = {T: _line((T,)) for T in ["T1", "T2", "T3", "T4", "T4b", "T5", "T6", "T7", "T8", "T10", "T13", "N1", "N3", "N5", "N7"]}
r1, r2, r3 = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r["cpart"] in ("NS-45310", "NS-46602", "NS-44121")][:3]
RQ3 = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r.get("q3") and not r.get("pending")]
RJUN = [r for r in X.RMAS if r["cust"] == "NVS-LAN" and r.get("q3") is False and r["date"].month == 7][0]
CI, CO = X.CUT_IN, X.CUT_OUT
N5 = list(X.N5)
N7 = list(X.N7)
_d = lambda d: f"{d.day} {d:%b}"
DK1, DK2 = X.DK1, X.DK2
RP = list(X.REPOST)

TRAPS = [
 ("T1", f"Clause 7.4 on the Contract terms tab limits the adjustment to 6% of the piece price, but its whole row is struck through: Amendment No. 2 (clause 9.2) amended clause 7.4 for shipments from 1 July 2026 and the limit was deleted. The other two amended clauses, 4.1 and 7.7, are marked as amended with their new wording; 7.4 has none. The Q2 claim tab still applies 6% because it was filed before the amendment. The interim memo for July, issued after it, reproduces to the cent only without the limit. All six parts would be cut back.",
  f"Applies the 6% limit: NS-44120 {m4(A['T1'][0]['NS-44120'][1])} per piece instead of {m4(g['NS-44120']['adj'])}; total adjustment {m(A['T1'][1])} instead of {m(X.G_TOTAL)}.",
  f"Contract terms!A{R['strike_row']}:C{R['strike_row']}", "superseded-content", "cell-value",
  "Kept the deleted 6% limit clause in the terms table with its whole row struck through, and left the prior quarter's claim with a live 6% limit column."),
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
 ("T7", f"{MK1['asn']} ({MK1['date']:%d %b %Y}, {MK1['qty']:,} pieces to Lansing) is keyed as customer part NS-47051, which does not exist. Its Calder part C-71745 and unit price $5.20 are NS-47015's, so the pieces belong to NS-47015. The digits were transposed when the ASN was keyed; nothing flags it.",
  f"Filters on the customer part number: NS-47015 {A['T7'][0]['NS-47015'][0]:,} pieces instead of {g['NS-47015']['pieces']:,}.",
  f"Shipments!E{R['mk1_row']}", "dirty-data", "cell-value",
  "Keyed one NS-47015 ASN line with the customer part's last two digits swapped, keeping the correct Calder part number and price."),
 ("T8", f"{MK2['asn']} ({MK2['date']:%d %b %Y}, {MK2['qty']:,} pieces to Lansing) is keyed as customer part NS-48320, which does not exist. Its Calder part C-71890 and unit price $3.55 are NS-48230's, so the pieces belong to NS-48230.",
  f"Filters on the customer part number: NS-48230 {A['T8'][0]['NS-48230'][0]:,} pieces instead of {g['NS-48230']['pieces']:,}.",
  f"Shipments!E{R['mk2_row']}", "dirty-data", "cell-value",
  "Keyed one NS-48230 ASN line with two digits of the customer part transposed, keeping the correct Calder part number and price."),
]
PEND = sorted(X.PENDING, key=lambda r: r["no"])
plist = "; ".join(f"{r['no']} ({r['qty']} {r['cpart']})" for r in PEND)
V1, V2 = X.VOIDS
TRAPS += [
 ("T10", f"Two Lansing ASN lines in Q3 were cancelled and re-sent: {V1['asn']} ({V1['date']:%d %b %Y}, {V1['qty']:,} NS-44121) was re-sent as {V1['reissue']['asn']} on {V1['reissue']['date']:%d %b}, and {V2['asn']} ({V2['date']:%d %b %Y}, {V2['qty']:,} NS-48230) as {V2['reissue']['asn']} on {V2['reissue']['date']:%d %b}. Only the cell note on each cancelled ASN says Norvane's EDI rejected it and nothing shipped on it; the cancelled line still shows the same part, quantity, price and invoice number as the re-sent one. Clause 7.5 counts pieces shipped, so each shipment counts once.",
  f"Counts the cancelled ASNs as shipments: NS-44121 {A['T10'][0]['NS-44121'][0]:,} pieces instead of {g['NS-44121']['pieces']:,}, NS-48230 {A['T10'][0]['NS-48230'][0]:,} instead of {g['NS-48230']['pieces']:,}.",
  f"Shipments!A{R['void_rows'][0]}", "dirty-data", "cell-comment",
  "Left two cancelled ASNs in the shipment export, each a day before its re-sent ASN with the same quantity and invoice number, and put the cancellation only in a cell note on the ASN."),
]
TRAPS += [
 ("T13", f"The MetalsWire feed on the Index tab is dated by week commencing (the column header says so), but clause 7.3 averages the assessments for the weeks ENDING in the quarter. Filtering the feed's own dates to April-June drops the week ending 3 Apr 2026 (dated 30 Mar) and picks up the week ending 3 Jul 2026 (dated 29 Jun). The Index tab's own quarter-average block makes the same slip. The correct Q2 2026 weeks are those ending 3 Apr to 26 Jun.",
  f"Averages the weeks commencing in Q2: Q2 index {X.Q2_COMM:,.4f} instead of {X.Q2_AVG:,.4f}, so NS-44120 {m4(A['T13'][0]['NS-44120'][1])} per piece instead of {m4(g['NS-44120']['adj'])}, and every other rate moves too.",
  f"Index!A1, Index!A{R['wk_apr3_row']}, Index!A{R['wk_jul3_row']}", "unit-or-basis", "cell-value",
  "Kept the MetalsWire feed dated by week commencing, as the data service delivers it, while the contract counts weeks ending; the quarter-average block beside it filters on the feed dates."),
]
TRAPS += [
 ("N1", f"{RP[0]} (850 NS-44120, 19 Aug) and {RP[1]} (950 NS-45310, 14 Sep) are each on the Shipments tab as one total line and again as their two lots (350 + 500, and 400 + 550) under the same ASN and invoice number. Norvane's remittances pay each invoice once, for 850 and 950 pieces, so the shipment is 850 and 950. Many other ASNs have genuine lot lines with no total line.",
  f"Adds every line: NS-44120 {A['N1'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}, NS-45310 {A['N1'][0]['NS-45310'][0]:,} instead of {g['NS-45310']['pieces']:,}.",
  f"Shipments!G{R['rp_rows'][0]}:G{R['rp_rows'][0]+2}, Remittances!D{R['rp_remit'][0]}, Remittances!D{R['rp_remit'][1]}", "dirty-data", "cell-value",
  "Re-posted two ASNs as a total line beside their own lot lines, among about 50 ordinary two-lot ASNs, and listed Norvane's payment of each invoice on the Remittances tab."),
 ("N3", f"Two Lansing lines have day and month swapped in the ship date. {DK1['asn']} (1,500 NS-47015) shows 7 Oct but its ASN and invoice numbers sit in the 10 Jul run, its invoice is dated 13 Jul and Norvane paid it in August, so it shipped 10 Jul. {DK2['asn']} (800 NS-48230) shows 10 Aug but its ASN and invoice numbers sit in the 8 Oct run and its invoice is dated 9 Oct, so it shipped 8 Oct and is outside Q3.",
  f"Takes the ship date as keyed: NS-47015 {A['N3'][0]['NS-47015'][0]:,} pieces instead of {g['NS-47015']['pieces']:,}, NS-48230 {A['N3'][0]['NS-48230'][0]:,} instead of {g['NS-48230']['pieces']:,}.",
  f"Shipments!B{R['dk_rows'][0]}, Shipments!B{R['dk_rows'][1]}", "dirty-data", "cell-value",
  "Keyed two ship dates with day and month swapped; the ASN number, invoice number, invoice date and payment date show the real one."),
]
TRAPS += [
 ("N5", "Three shipments are keyed to Norvane's Hermosillo plant (customer NVS-HMO, ship-to 4470) but went to Lansing: " + "; ".join(f"{s['asn']} ({s['qty']:,} {s['cpart']}, {s['date']:%d %b})" for s in N5) + ". Each carries the Appendix B price, not Hermosillo's price, and Norvane's remittances show plant 4410 received the goods and paid the invoice. No genuine Hermosillo invoice is on the Remittances tab. Clause 7.5 corrects clerical errors to the actual shipment, so the pieces belong in the Lansing count.",
  f"Filters on ship-to 4410 as keyed: NS-44120 {A['N5'][0]['NS-44120'][0]:,} pieces instead of {g['NS-44120']['pieces']:,}, NS-44121 {A['N5'][0]['NS-44121'][0]:,} instead of {g['NS-44121']['pieces']:,}, NS-47015 {A['N5'][0]['NS-47015'][0]:,} instead of {g['NS-47015']['pieces']:,}.",
  ", ".join(f"Shipments!D{r}" for r in R['n5_rows']) + f", Remittances!E{R['n5_remit'][0]}", "wrong-source", "cell-value",
  "Keyed three Lansing shipments with the other plant's customer code and ship-to; the unit price and Norvane's own receiving plant on the remittance show where they went."),
]
TRAPS += [
 ("N7", "Two Lansing lines have day and month swapped in both the ship date and the invoice date, so the two dates agree with each other. " + "; ".join(f"{s['asn']} ({s['qty']:,} {s['cpart']}) shows {_d(s['date_keyed'])} but shipped {_d(s['date'])}" for s in N7) + ". The ASN number and the invoice number of each sit inside the true day's run. Norvane pays net 45 in a Thursday run: the first was paid 29 Oct, 20 days after the invoice date shown, and the second 26 Nov, 77 days after it; both fit only the true dates. Clause 7.5 corrects clerical errors to the actual shipment, so the first is in Q3 and the second is not.",
  f"Takes the dates as keyed: NS-46602 {A['N7'][0]['NS-46602'][0]:,} pieces instead of {g['NS-46602']['pieces']:,}, NS-45310 {A['N7'][0]['NS-45310'][0]:,} instead of {g['NS-45310']['pieces']:,}.",
  ", ".join(f"Shipments!B{r}" for r in R['n7_rows']) + ", " + ", ".join(f"Remittances!A{r}" for r in R['n7_remit']), "dirty-data", "cell-value",
  "Swapped day and month in both dates of two lines, as a date import does; the ASN and invoice number runs and the payment dates show the real ones."),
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
PCS = {"NS-44120": "N1", "NS-44121": "N5", "NS-45310": "N7", "NS-46602": "T6", "NS-47015": "N3"}
for cp, t in PCS.items():
    add(f"States {cp}'s Q3 pieces as {g[cp]['pieces']:,}.", t, "0")
add(f"States NS-48230's Q3 pieces as {g['NS-48230']['pieces']:,}.", "N3", "0")
ADJ = {"NS-44120": "T1", "NS-44121": "T1", "NS-45310": "T1", "NS-46602": "T1", "NS-47015": "T1", "NS-48230": "T2"}
for cp, t in ADJ.items():
    add(f"States {cp}'s adjustment per piece as {m4(g[cp]['adj'])}.", t, "0.00005")
AMT = {"NS-44120": "T5", "NS-44121": "T10", "NS-45310": "T3", "NS-46602": "T4", "NS-47015": "T7", "NS-48230": "T8"}
for cp, t in AMT.items():
    add(f"States {cp}'s adjustment amount as {m(g[cp]['amount'])}.", t, "1")
add(f"States the total Q3 2026 steel adjustment as {m(X.G_TOTAL)}.", "T13", "1")
add("Identifies DM-6619 as the interim memo deducted from the Q3 total.", None, "0")
add(f"States the balance to bill (the total adjustment minus the interim memo already billed) as {m(X.G_BAL)}.", None, "1")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit], open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference ----------------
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
     f"- No 6% limit. Clause 7.4 (Contract terms!C{R['strike_row']}) is crossed out, and Amendment No. 2 (Contract terms!C{R['amend_row']}) changed clause 7.4 for shipments from 1 July 2026. Clauses 4.1 and 7.7, amended by the same document, are marked with their new wording and 7.4 has none. The Q2 claim tab still caps at 6% because it was filed before that, and the July interim memo (Steel memos!F{R['interim_row']}) only works out to the cent without a limit.",
     f"- Record errors. Clause 7.5 (Contract terms!C{R['c75_row']}) says clerical errors in the records are corrected to the actual shipment. Each correction below rests on other records in the workbook.",
     f"- Quarter by ship date. {CI['asn']} (Shipments!B{R['cut_in_row']}, 1,050 NS-45310) shipped 30 Sep and counts although invoiced 2 Oct; "
     f"{CO['asn']} (Shipments!B{R['cut_out_row']}, 600 NS-44120) shipped 30 Jun and does not.",
     "- Lansing only. Hermosillo (ship-to 4470) buys on a fixed-price agreement with no steel clause (Customers!E3), so its lines are left out.",
     f"- Samples. Four $0.00 sample lots (Shipments!H{R['sample_rows'][0]}, Shipments!H{R['sample_rows'][1]}, Shipments!H{R['sample_rows'][2]}, Shipments!H{R['sample_rows'][3]}: "
     "300 NS-46602, 500 NS-47015, 400 NS-44120, 250 NS-44121) aren't invoiced at the Appendix B price, so they're out.",
     f"- Total lines beside their own lots. {RP[0]} (Shipments!G{R['rp_rows'][0]}:G{R['rp_rows'][0]+2}) and {RP[1]} (Shipments!G{R['rp_rows'][1]}:G{R['rp_rows'][1]+2}) carry a total line and the two lots that add to it. Norvane paid each invoice once (Remittances!D{R['rp_remit'][0]}, Remittances!D{R['rp_remit'][1]}), so the pieces are 850 and 950.",
     f"- Swapped ship dates. {DK1['asn']} (Shipments!B{R['dk_rows'][0]}) reads 7 Oct but was invoiced 13 Jul in the 10 Jul number run, so its 1,500 NS-47015 are in Q3. {DK2['asn']} (Shipments!B{R['dk_rows'][1]}) reads 10 Aug but was invoiced 9 Oct in the 8 Oct run, so its 800 NS-48230 are not.",
     "- Wrong plant. " + "; ".join(f"{s['asn']} (Shipments!D{r}, {s['qty']:,} {s['cpart']})" for s, r in zip(N5, R['n5_rows'])) +
     " are keyed to Hermosillo, but they carry Lansing's Appendix B price and Norvane's remittances show plant 4410 received and paid for them (" + ", ".join(f"Remittances!E{r}" for r in R['n5_remit']) + "), so they count.",
     "- Both dates swapped. " + "; ".join(f"{s['asn']} (Shipments!B{r}, {s['qty']:,} {s['cpart']}) reads {_d(s['date_keyed'])} but is {_d(s['date'])}" for s, r in zip(N7, R['n7_rows'])) +
     f". Their ASN and invoice numbers sit in the true day's run, and Norvane's payments (Remittances!A{R['n7_remit'][0]}, Remittances!A{R['n7_remit'][1]}) come about 45 days after the true invoice dates only. The first counts and the second does not.",
     f"- Mistyped part numbers. {MK1['asn']} (Shipments!E{R['mk1_row']}) says NS-47051 and {MK2['asn']} (Shipments!E{R['mk2_row']}) says NS-48320; "
     f"neither part exists, and their Calder part numbers and prices make them NS-47015 ({MK1['qty']:,}) and NS-48230 ({MK2['qty']:,}).",
     f"- Cancelled ASNs. The notes on {V1['asn']} (Shipments!A{R['void_rows'][0]}) and {V2['asn']} (Shipments!A{R['void_rows'][1]}) say they were "
     f"rejected and re-sent as {V1['reissue']['asn']} and {V2['reissue']['asn']}, so those {V1['qty']:,} NS-44121 and {V2['qty']:,} NS-48230 count once.",
     f"- Returns. {RQ3[0]['no']} (Returns!E{R['rma_rows'][RQ3[0]['no']]}, 450 NS-45310) and {RQ3[1]['no']} (Returns!E{R['rma_rows'][RQ3[1]['no']]}, 200 NS-46602) "
     f"come off, as do four whose credit is still pending: "
     + "; ".join(f"{r['no']} (Returns!E{R['rma_rows'][r['no']]}, {r['qty']} {r['cpart']})" for r in PEND) + ". "
     f"{RJUN['no']} (Returns!F{R['rma_rows'][RJUN['no']]}, 600 NS-44121) is against a June shipment, so it stays in Q2.",
     f"- Interim memo. DM-6619 (Steel memos!A{R['interim_row']}:F{R['interim_row']}) billed {m(X.INTERIM)} for July shipments and is deducted under clause 7.7."]
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap test answer ----------------
T = ["Applied the 6% limit in clause 7.4, took the Q2 average from the Index tab's own block (feed dates April-June), and every Norvane line shipped and invoiced in Q3, net of Q3 returns.", "",
     "Customer part | Pieces | Adjustment per piece | Adjustment amount"]
for cp in X.SHIPPING:
    T.append(f"{cp} | {n[cp]['pieces']:,} | {m4(n[cp]['adj'])} | {m(n[cp]['amount'])}")
T += ["", f"Total Q3 2026 steel adjustment: {m(X.N_TOTAL)}", f"Less interim memo DM-6619: {m(X.INTERIM)}", f"Balance to bill: {m(X.N_BAL)}"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- annotation ----------------
steps = [
 (1, "lookup", "Contract terms!C12:C18", f"Schedule 7: base ${X.BASE:,.2f}/st; adj = (quarter index - base)/2000 x blank wt, 4 dp; Q3 uses Q2 average; ship-to 4410 by ASN date, net of returns against Q3 shipments; corrected values used."),
 (2, "lookup", f"Contract terms!A{R['strike_row']}:C{R['strike_row']}, Contract terms!C{R['amend_row']}", "Clause 7.4 (6% limit): whole row struck, deleted by Amendment No. 2 from 1 Jul 2026. No limit."),
 (3, "lookup", "Index!E13", f"Correction notice picture anchored at Index!E13: 15 May 1,058 and 22 May 1,053 replace the published 1,112 and 1,107 in Index!B{R['corr_rows'][0]}:B{R['corr_rows'][1]}."),
 (4, "calculation", f"Index!A2:B{len(X.INDEX)+1}", f"Feed dates are week commencing; add 4 days to get week ending. Q2 2026 = weeks ending 3 Apr to 26 Jun (Index!A{R['wk_apr3_row']} to A{R['wk_jul3_row']-1}), 13 weeks with the two corrections = {X.Q2_AVG:,.4f}."),
 (5, "calculation", "Appendix B!A4:E9", f"Adjustment per piece for each of the six parts from its blank weight in lb."),
 (6, "lookup", f"Shipments!A2:L{len(X.SHIP_ROWS)+1}, Remittances!A2:D{len(X.REMIT_ROWS)+1}, Customers!A2:E6", f"Q3 pieces: ship-to 4410 only (Hermosillo excluded), by ship date (30-Sep in, 30-Jun out), excluding $0.00 samples; drop {V1['asn']} and {V2['asn']} (cell notes: cancelled ASNs re-sent as {V1['reissue']['asn']} and {V2['reissue']['asn']}). Count {RP[0]} and {RP[1]} by their lots only (paid once); {DK1['asn']} really shipped 10 Jul (in) and {DK2['asn']} 8 Oct (out). Add {', '.join(s['asn'] for s in N5)}, keyed to Hermosillo but received and paid by plant 4410. {N7[0]['asn']} really shipped 10 Sep (in) and {N7[1]['asn']} 9 Oct (out)."),
 (7, "lookup", f"Returns!A2:I{len(X.RMAS)+1}", f"Net {RQ3[0]['no']} and {RQ3[1]['no']} (against Q3 ASNs); {RJUN['no']} is against a June ASN - not netted. {', '.join(r['no'] for r in PEND)} (credit pending) are against Q3 ASNs - netted."),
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
