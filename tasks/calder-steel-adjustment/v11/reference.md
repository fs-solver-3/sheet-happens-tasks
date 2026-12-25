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
- No 6% limit. Clause 7.4 (Contract terms!A15:C15) is struck through, and Amendment No. 2 (Contract terms!C21) changes Schedule 7 for shipments from 1 July 2026. The Q2 claim tab still applies 6%, but that was filed before the amendment. With the limit, NS-44120, NS-44121, NS-45310, NS-46602 would have been cut back.
- Quarter by ship date. ASN-59248 (Shipments!B698, 1,050 NS-45310) shipped 30 Sep and counts although invoiced 2 Oct; ASN-58727 (Shipments!B177, 600 NS-44120) shipped 30 Jun and does not.
- Lansing only. Hermosillo (ship-to 4470) buys on a fixed-price agreement with no steel clause (Customers!E3), so its lines are left out.
- Samples. Four $0.00 sample lots (Shipments!H288, H579, H419, H537: 300 NS-46602, 500 NS-47015, 400 NS-44120, 250 NS-44121) aren't invoiced at the Appendix B price, so they're out.
- Weights in kg. Appendix B!E8 and E9 show 1.5785 kg and 1.0705 kg (the number format says kg, the header says lb). Converted at 2.20462 lb/kg they are 3.48 lb and 2.36 lb, which matches the Part master.
- Mistyped part numbers. ASN-59031 (Shipments!E481) says NS-47051 and ASN-58896 (Shipments!E346) says NS-48320; neither part exists, and their Calder part numbers and prices make them NS-47015 (1,600) and NS-48230 (950).
- Cancelled ASNs. The notes on ASN-58945 (Shipments!A395) and ASN-59184 (Shipments!A634) say they were rejected and re-sent as ASN-58953 and ASN-59190, so those 700 NS-44121 and 950 NS-48230 count once.
- Returns. RMA-3316 (Returns!E8, 450 NS-45310) and RMA-3318 (Returns!E10, 200 NS-46602) come off. RMA-3313 (Returns!F5, 600 NS-44121) is against a June shipment, so it stays in Q2. The Returns tab is saved filtered to credited RMAs; clearing it shows four more Lansing returns against Q3 shipments with the credit still pending: RMA-3325 (Returns!E17, 400 NS-44120); RMA-3326 (Returns!E18, 300 NS-44121); RMA-3327 (Returns!E19, 250 NS-45310); RMA-3328 (Returns!E20, 150 NS-46602). Clause 7.5 (Contract terms!C16) once made a return wait for its credit memo, but that closing condition is struck through, so these come off too.
- NS-46602 count. 26 priced Lansing lots shipped in Q3 (Shipments!G195 to G686, including ASN-59051 for 600 on Shipments!G501) add up to 16,250. Less RMA-3318 (200) and RMA-3328 (150), that leaves 15,900.
- Interim memo. DM-6619 (Steel memos!A8:F8) billed $36,758.44 for July shipments and is deducted under clause 7.7.
