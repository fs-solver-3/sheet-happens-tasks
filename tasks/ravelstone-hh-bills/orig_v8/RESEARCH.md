# Research notes - ravelstone-hh-bills (HH electricity bill check, energy)

Sources opened and read in full (text extracted):
- UKPN South Eastern Power Networks LC14 Use of System Charging Statement, effective 1 April 2026, V1.3
  https://media.umbraco.io/ukpn-cms/m2aj0zfs/south-eastern-power-networks-lc14-statement-2026-v1-3.pdf
  - 2.39 MIC reduction applies "from the start of the next billing period after the date that the request was received".
  - 2.41-2.43 Demand exceeded capacity = max(2*sqrt(AI^2 + max(RI,RE)^2) - MIC, 0), every half hour, MAX of billing period,
    charged p/kVA/day "for the full duration of the billing period in which the breach occurs". Only reactive at times of active import.
  - 2.48-2.53 Chargeable kVArh = max(max(RI,RE) - sqrt(1/0.95^2 - 1)*AI, 0) per half hour (sqrt to 2 dp = 0.33), SUMMED over period.
  - Annex 1 time bands: Red 16:00-19:00 Mon-Fri INCLUDING bank holidays; Amber 07:00-16:00 & 19:00-23:00; Green rest + weekends. UK clock time.
    => a "bank holiday billed as red" trap is NOT valid for this DNO. Dropped.
  - HV Site Specific Band 2 (LLFC 92): red 6.010, amber 0.177, green 0.056 p/kWh; fixed 636.85 p/day; capacity 6.66, exceeded 6.66 p/kVA/day; reactive 0.186 p/kVArh.
- HMRC VAT Notice 701/19 Fuel and power (last updated 28 Oct 2026) https://www.gov.uk/guidance/vat-on-fuel-and-power-notice-70119
  - 5.2 de minimis 33 kWh/day, 1,000 kWh/month -> reduced rate. 3.4 60% qualifying use -> whole supply reduced.
  - Temporary ZERO rate for qualifying electricity in GB 1 Oct 2026 - 30 Jun 2027 -> keep the bill period before Oct 2026, or keep VAT out of scope.
- Ofgem 2006 "A common approach to reactive power charging" (DNO comparison table, pdftotext): per-HH (RI - RE) - 0.33*AI, summed. (Older; UKPN 2026 statement supersedes.)

Read only as search summaries (not opened):
- Elexon COP4 guidance: "Check the current transformer ratio against the Meter Technical Details" (https://www.elexon.co.uk/guidance-note/cop-4-guidance/)
- Elexon CT/VT ratios page: ratios passed in MTD flows (D0268) are "instrumental in allowing a meter to record the correct primary energy flow" (https://elexon.co.uk/operational/metering/current-and-voltage-transformer-ratios)
- Elexon CP1530 (valid set of transformer ratios) https://elexon.co.uk/change-proposal/cp1530
- Punjab ombudsman wrong-multiplier cases (CT 200/5 vs meter 100/5; wrong multiplying factor with healthy meter):
  https://pserc.punjab.gov.in/pages/ombudsman-orders/Deciison%20A-26-2024%20Davinder%20Singh.pdf
- Elexon HH technical-assurance non-compliance page: 404, not read.
- SSEN SEPD 2026/27 DUoS PDF: HTTP 500, not read.

Candidate traps (real mistake -> trap -> fairness proof):
1. CT ratio changed mid-month (multiplier 40 -> 60) recorded only in Meter Technical Details (hidden sheet / MTD record); supplier kept 40. Proof: MTD record + commissioning date.
2. Excess reactive computed on monthly totals (nets out good half-hours) instead of per-HH floor-at-zero sum. Proof: charging statement 2.53 quoted in pack.
3. Excess capacity on kW (2*AI) or on monthly totals instead of the HH max kVA incl. reactive; charged all days of the period. Proof: 2.41-2.43.
4. MIC reduction requested mid-month applied by the supplier from the request date instead of next billing period. Proof: request letter date + 2.39.
