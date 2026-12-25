Customer part | Pieces | Adjustment per piece | Adjustment amount
NS-44120 | 31,400 | $0.6376 | $20,020.64
NS-44121 | 30,950 | $0.6376 | $19,733.72
NS-45310 | 41,450 | $0.4766 | $19,755.07
NS-46602 | 15,900 | $1.0611 | $16,871.49
NS-47015 | 57,150 | $0.3239 | $18,510.89
NS-48230 | 22,000 | $0.2197 | $4,833.40

Total Q3 2026 steel adjustment: $99,725.21
Less interim memo (DM-6619): $36,758.44
Balance to bill: $62,966.77

How I got there
- Rate. Q3 shipments are priced off the Q2 2026 MetalsWire average against the $844.15 Q4 2025 base (Contract terms!C12, clause 7.1). The rise in dollars per short ton is divided by 2,000 and multiplied by each part's blank weight (Appendix B!E4:E9), then rounded to four decimals.
- Which weeks. The feed on the Index tab is dated by week commencing (Index!A1), while clause 7.3 counts the weeks ending in the quarter. Q2 2026 is therefore the 13 weeks ending 3 Apr to 26 Jun (rows 67 to 79, dated 30 Mar to 22 Jun), not the rows dated in April to June.
- Index correction. The MetalsWire correction notice is the picture anchored at Index!E13. It corrects week ending 15 May 2026 to 1,058 and 22 May 2026 to 1,053; the feed in Index!B73 and Index!B74 still shows the published 1,112 and 1,107. Index!I8 shows 1,040.7692 because it uses those published values and also the wrong 13 weeks. Clause 7.6 says to use corrected values, so the Q2 average is 1,030.3077.
- No 6% limit. Clause 7.4 (Contract terms!C15) is crossed out, and Amendment No. 2 (Contract terms!C21) changed clause 7.4 for shipments from 1 July 2026. Clauses 4.1 and 7.7, amended by the same document, are marked with their new wording and 7.4 has none. The Q2 claim tab still caps at 6% because it was filed before that, and the July interim memo (Steel memos!F8) only works out to the cent without a limit.
- Record errors. Clause 7.5 (Contract terms!C16) says clerical errors in the records are corrected to the actual shipment. Each correction below rests on other records in the workbook.
- Quarter by ship date. ASN-59248 (Shipments!B735, 1,050 NS-45310) shipped 30 Sep and counts although invoiced 2 Oct; ASN-58727 (Shipments!B188, 600 NS-44120) shipped 30 Jun and does not.
- Lansing only. Hermosillo (ship-to 4470) buys on a fixed-price agreement with no steel clause (Customers!E3), so its lines are left out.
- Samples. Four $0.00 sample lots (Shipments!H303, Shipments!H611, Shipments!H440, Shipments!H567: 300 NS-46602, 500 NS-47015, 400 NS-44120, 250 NS-44121) aren't invoiced at the Appendix B price, so they're out.
- Total lines beside their own lots. ASN-59006 (Shipments!G480:G482) and ASN-59147 (Shipments!G630:G632) carry a total line and the two lots that add to it. Norvane paid each invoice once (Remittances!D185, Remittances!D245), so the pieces are 850 and 950.
- Swapped ship dates. ASN-58791 (Shipments!B773) reads 7 Oct but was invoiced 13 Jul in the 10 Jul number run, so its 1,500 NS-47015 are in Q3. ASN-59300 (Shipments!B426) reads 10 Aug but was invoiced 9 Oct in the 8 Oct run, so its 800 NS-48230 are not.
- Wrong plant. ASN-59045 (Shipments!D522, 850 NS-44120); ASN-59126 (Shipments!D608, 850 NS-44121); ASN-59165 (Shipments!D650, 1,250 NS-47015) are keyed to Hermosillo, but they carry Lansing's Appendix B price and Norvane's remittances show plant 4410 received and paid for them (Remittances!E201, Remittances!E234, Remittances!E252), so they count.
- Both dates swapped. ASN-59133 (Shipments!B792, 600 NS-46602) reads 9 Oct but is 10 Sep; ASN-59306 (Shipments!B618, 950 NS-45310) reads 10 Sep but is 9 Oct. Their ASN and invoice numbers sit in the true day's run, and Norvane's payments (Remittances!A237, Remittances!A306) come about 45 days after the true invoice dates only. The first counts and the second does not.
- Mistyped part numbers. ASN-59031 (Shipments!E508) says NS-47051 and ASN-58896 (Shipments!E363) says NS-48320; neither part exists, and their Calder part numbers and prices make them NS-47015 (1,600) and NS-48230 (950).
- Cancelled ASNs. The notes on ASN-58945 (Shipments!A414) and ASN-59184 (Shipments!A669) say they were rejected and re-sent as ASN-58953 and ASN-59190, so those 700 NS-44121 and 950 NS-48230 count once.
- Returns. RMA-3316 (Returns!E8, 450 NS-45310) and RMA-3318 (Returns!E10, 200 NS-46602) come off, as do four whose credit is still pending: RMA-3325 (Returns!E17, 400 NS-44120); RMA-3326 (Returns!E18, 300 NS-44121); RMA-3327 (Returns!E19, 250 NS-45310); RMA-3328 (Returns!E20, 150 NS-46602). RMA-3313 (Returns!F5, 600 NS-44121) is against a June shipment, so it stays in Q2.
- Interim memo. DM-6619 (Steel memos!A8:F8) billed $36,758.44 for July shipments and is deducted under clause 7.7.
