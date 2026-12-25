Method. Worked from the trust's month 6 EBD schedule ('EBD schedule'!A2:Q296), taking the 10 HRGs with excess days charged, and applied the contract rules on the Contract notes tab (C8:C13). Length of stay = discharge date minus admission date, less critical care days ('Critical care'!G2:G28, matched to spells by NHS number and dates), ending at the agreed MFFD date where the data challenge outcome sets one (picture at Challenges!J4). Trim point = the Tariff tab's elective trim point with a 5-day minimum (Tariff!C4:C27). Excess days = length of stay minus trim point, not below zero, paid at the Tariff tab's EBD unit price. Only patients of Harrowfield & Tensbury ICB practices are paid (Practices!A2:D47). The invoiced amount is the schedule total ('EBD schedule'!Q298, Invoice!D9): £33,002.20.

- Clause 5.5 (LV-2025-02, HN EBDs at 115%) is struck through (Contract notes!A12:C12): it was withdrawn by CV-07 (Contract notes!C16) for discharges from 1 Sep 2026, so HN HRGs are paid at the EBD unit price without the 1.15 local price factor (Tariff!E14 and the other HN rows).
- Data challenge outcome (picture at Challenges!J4): WX2604859 (FF31B) length of stay ends at MFFD 04 Sep 2026 instead of discharge 11 Sep 2026; WX2605848 (HN22B) length of stay ends at MFFD 21 Sep 2026 instead of discharge 26 Sep 2026; WX2606064 (MA08B) length of stay ends at MFFD 26 Sep 2026 instead of discharge 29 Sep 2026.
- Trim point floor of 5 days: HN14C (Tariff!C16, 4 days) and LB40C (Tariff!C23, 3 days) are both taken as 5.
- Critical care days deducted: WX2605330 (HN13B) 2 days ('Critical care'!G16); WX2605379 (FF31B) 4 days ('Critical care'!G11); WX2606057 (HN12A) 2 days ('Critical care'!G19).
- Critical care matched by NHS number and dates (the ACP spell IDs are not reliable): WX2604464 (LB40C) 2 days ('Critical care'!G8, keyed under a transposed spell ID); WX2605791 (HN24C) 2 days ('Critical care'!G25, keyed under a transposed spell ID); the periods keyed under WX2605714 ('Critical care'!B22, NHS number 881 093 8011 = WX2605221) and WX2604190 ('Critical care'!B5, NHS number 235 001 5920 = WX2604139) belong to other patients and are not deducted.
- Length of stay counts calendar days: the Admitted/Discharged cells hold date-times shown as dates, and WX2605994 (HN12A, 'EBD schedule'!G270:H270); WX2604182 (HN22B, 'EBD schedule'!G11:H11); WX2604955 (EA14Z, 'EBD schedule'!G121:H121); WX2604868 (FF31B, 'EBD schedule'!G109:H109); WX2605402 (HN13B, 'EBD schedule'!G185:H185) run from an evening admission to a morning discharge, so each keeps its full calendar-day count.
- Priced on the spell HRG (column K), not the first-episode HRG the trust charged (column J): WX2604182 charged HN22B, spell HRG HN12A ('EBD schedule'!K11); WX2605402 charged HN13B, spell HRG HN14C ('EBD schedule'!K185); WX2605731 charged HN14C, spell HRG HN13B ('EBD schedule'!K232).
- Not payable (practice in North Avonmere ICB): WX2605543 (HN24C, practice K31274, 'EBD schedule'!D205, Practices!D20); WX2605787 (EA14Z, practice K32092, 'EBD schedule'!D240, Practices!D26).

HRG | Validated excess bed days | Validated amount
HN12A | 11 | £3,498.00
HN13B | 3 | £888.00
HN14C | 7 | £2,016.00
HN22B | 5 | £1,510.00
HN24C | 3 | £822.00
HC04B | 6 | £2,010.00
FF31B | 7 | £2,072.00
LB40C | 4 | £1,084.00
MA08B | 3 | £786.00
EA14Z | 5 | £2,025.00

Total validated EBD amount: £16,711.00
Invoiced EBD amount: £33,002.20
Challenge amount: £16,291.20

HN12A: 11 validated excess bed days at £318.00 = £3,498.00.
HN13B: 3 validated excess bed days at £296.00 = £888.00.
HN14C: 7 validated excess bed days at £288.00 = £2,016.00.
HN22B: 5 validated excess bed days at £302.00 = £1,510.00.
HN24C: 3 validated excess bed days at £274.00 = £822.00.
HC04B: 6 validated excess bed days at £335.00 = £2,010.00.
FF31B: 7 validated excess bed days at £296.00 = £2,072.00.
LB40C: 4 validated excess bed days at £271.00 = £1,084.00.
MA08B: 3 validated excess bed days at £262.00 = £786.00.
EA14Z: 5 validated excess bed days at £405.00 = £2,025.00.
The total validated EBD amount is £16,711.00, and the challenge amount is £33,002.20 minus £16,711.00 = £16,291.20.
