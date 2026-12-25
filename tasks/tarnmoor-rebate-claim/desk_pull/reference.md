I rebuilt the claim from the AP lines, dating each line by the GRN received date as clause 1.4 requires, rather than using Rebate_Summary, which works by invoice month and sums only three vendor accounts. I checked the extract before applying the agreement, and three things in it change the figure. A fourth comes from the range review.

First, a block of invoices was loaded twice. 32 lines with invoice dates from 1 to 9 June 2026 appear a second time under new line IDs (from 4171664), with the same document number plus "/R", the same GRN, SKU, cases and value. A GRN is invoiced once: for each of those GRNs the cases on the invoice lines come to twice the cases received in GRN_Log. I counted each invoice once. The Tarnmoor copies came to GBP 248,329.33 across 24 lines and 9 GRNs.

Second, 22 Tarnmoor invoice lines carry a credit note number in the Matched CN column, and their value is already net of it. Every other invoice line equals cases times the list cost per case in Product_Master (or the deal cost in Promo_Deals). Each matched line falls short of that by exactly the value of its credit note. Those same credit notes also appear as separate CRN lines (GBP 64,497.45 in total). Deducting them again would take the credit twice, so I left the separate CRN lines out. The other credit notes are deducted as normal.

Third, vendor account V-20641, "TFG Selby Chilled", is Tarnmoor. TFG is the agreement's own short name for Tarnmoor Food Group Ltd in clause 1.1, and the account has Tarnmoor's registered office (Tarnmoor House, Leeds) and VAT number GB 284 6617 03, like the other three Tarnmoor accounts. From April it supplies the chilled lines that Product_Master still shows under Wigan. Its purchases in the year are GBP 909,029.16. Tarn Valley Foods Ltd (V-20455) is a different company with its own VAT number, so I left it out.

Fourth, the note on Range_Review records that the Range Review Board (4-Jun-26) brought the two Wave 3 Tarnmoor lines, 304308 Dutch pea soup and 304210 Pea & ham soup, forward to a Delist Date of 15-Jun-26. Column E still shows 07-Sep-26 because it has not been refreshed. I excluded their invoice lines received from 15 June. Brightholme's quiche stays at 07-Sep-26.

I excluded invoice lines carrying a Supplier-funded Deal ID but kept the Wrenfield-funded ones. I excluded delisted lines received on or after their Delist Date. The macaroni cheese line was retained on appeal, so I did not exclude it. QNP of 8,211,682.65 is 4.33% above the agreed 2024/25 figure of 7,871,206.44. That is band B at 2.25% on all QNP, and it passes the 4% growth threshold, so the 0.50% growth bonus applies.

The JBP offset is the five Tarnmoor JBP 2025/26 receipts within the year, with the euro ones translated at the receipt month's rate. I left out the 9-Nov-26 receipt (after the year), the D-2590 deal funding and the October 2025 receipt under the 2024/25 plan. On account is the Q1 to Q3 receipts. The 2024/25 final settlement is not part of it.

Item | GBP
Net Purchases | 8,650,517.63
Supplier-funded promotional purchases | -250,391.43
Delisted product purchases | -188,443.55
Qualifying Net Purchases | 8,211,682.65
Growth on prior year (%) | 4.33%
Rebate rate (%) | 2.25%
Volume rebate | 184,762.86
Growth bonus | 41,058.41
Total rebate earned | 225,821.27
JBP contributions offset | -103,297.31
On-account rebate received | -99,440.00
Rebate claim due | 23,083.96
Q1 (Nov to Jan) | 2,321,999.10
Q2 (Feb to Apr) | 2,060,195.45
Q3 (May to Jul) | 1,777,066.28
Q4 (Aug to Oct) | 2,052,421.82
