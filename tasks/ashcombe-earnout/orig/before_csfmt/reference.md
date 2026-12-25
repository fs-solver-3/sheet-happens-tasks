I rebuilt EBITDA under SPA 1.3 (SPA_Terms!B4) from the trial balance rather than the P&L totals. The DE P&L (PnL_DE!B3:B15) leaves out account 6450, vehicle leasing, which opened in January 2026 (PnL_DE!B16). Its EUR 63,600 (TB_Export!E367:E375) is an operating expense, so I charged it, which takes DE EBITDA to EUR 1,324,453. I translated the DE result month by month at each month's average rate, as SPA 2.1 and 2.2 require (SPA_Terms!B7, FX_Rates!B3:B14). SPA 1.3 also charges the Management Bonus at the amount set by paragraph 4.5, 10% of the Earn-out Payment (SPA_Terms!B11, SPA_Terms!B17), in place of the GBP 240,000 accrual (PnL_UK!B8, TB_Export!E363). The bonus and the payment depend on each other, so I solved them together. The UK trial balance ties to the UK P&L, with the IC-NFAB sales inside UK revenue and the Moselland and 2023 legal costs inside operating expenses. That gives a bonus of 15.8 inside UK EBITDA: UK 1,804,892 (PnL_UK!B9) + 240,000 - 15,794 = 2,029.1, and with DE 1,132.6 the Unadjusted EBITDA is 3,161.7.

The complete-month rule in SPA 1.6 (SPA_Terms!B6) applies to every Buyer Group customer. Group Legal's note on the register (comment on Buyer_Group!A5) says Corvane Sensors was sold on 13 March 2026, so I excluded October to February only. Norrland joined on 17 April 2026 (comment on Buyer_Group!A6), so I excluded May to September only. From June its sales sit in the ledger under the intercompany code IC-NFAB (TB_Export!E376:E379), which the contract register misses (Contract_Register!J9 holds only the May C-U12 revenue). Corvane Automation GmbH is the former Weissach Automotive Test GmbH and a Buyer Group subsidiary (Buyer_Group!B7, comment on Buyer_Group!A7), a DE customer (Contract_Register!C10:N10), so I excluded that contract for the whole year at each month's own rate. The register stops at Jun-26 for C-D11 because from July its sales are posted to the intercompany code IC-CAG (TB_Export!E380:E382, "contract C-D11"), so those three months come from the ledger. Lausitz Energie Service GmbH is a 40% associate, not a subsidiary (Buyer_Group!B8), so it is not in the Buyer Group under SPA 1.5 (SPA_Terms!B5) and I did not exclude it.

The Deed of Variation noted on the cap cell (comment on SPA_Terms!B18) cuts the restructuring cap to GBP 150k. The Kassel project team recharge from Corvane is both a restructuring cost and a Buyer Group charge, so under SPA 3.1 (SPA_Terms!B8) it counts once, as restructuring, inside the cap (Adjustments_Log!D7). That leaves the A07 buyer group management charge of 150,000 (Adjustments_Log!D10) as the only Buyer Group charge. The integration fees in the Buyer-Requested claim were recharged to Corvane in July (TB_Export!E364:E365), so the add-back is nil. I left out the unclaimed Moselland settlement because it concerns 2025 deliveries, after Completion (Adjustments_Log!D11). Total Permitted Adjustments is restructuring 150.0, Buyer Group charges 150.0 and the 22.4 of pre-completion litigation costs, which were charged in Nov-25 (Adjustments_Log!D8, TB_Export!E383, SPA_Terms!B12). The payment follows SPA 4.4 (SPA_Terms!B10, SPA_Terms!B14:B15): solving E = 3,047,381.1 - 0.5 x (E - 3,000,000) gives Earn-out EBITDA 3,031,587, so the payment is 5 x 31,587 = 157.9.

Item | GBP k
UK EBITDA | 2,029.1
DE EBITDA (translated) | 1,132.6
Unadjusted EBITDA | 3,161.7
Buyer Group Contract exclusions | -452.5
Restructuring Costs | 150.0
Buyer Group Charges | 150.0
Total Permitted Adjustments | 322.4
Earn-out EBITDA | 3,031.6
Earn-out Payment | 157.9

Contracts excluded:
Corvane Sensors s.r.o. (C-U07), Oct-25 to Feb-26: 82.8. Revenue of 197.0 (Contract_Register!C8:G8) less 58% direct cost (Contract_Register!O8).
Norrland Fluidics AB (C-U12 and IC-NFAB), May-26 to Sep-26: 125.2. Revenue of 260.9 (Contract_Register!J9, TB_Export!E376:E379) less 52% direct cost (Contract_Register!O9).
Weissach Automotive Test GmbH, now Corvane Automation GmbH (C-D11), Oct-25 to Sep-26: 244.5. Revenue of EUR 714.5k (Contract_Register!C10:K10 for Oct-25 to Jun-26, TB_Export!E380:E382 for Jul-26 to Sep-26 under IC-CAG) less 60% direct cost (Contract_Register!O10), each month at its own rate (FX_Rates!B3:B14).

Management Bonus | 15.8