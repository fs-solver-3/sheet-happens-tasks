| WTG | Contractor hours | Excused hours | Availability (%) |
|---|---|---|---|
| WTG01 | 333.58 | 122.45 | 96.14 |
| WTG02 | 280.65 | 119.42 | 96.75 |
| WTG03 | 372.10 | 114.00 | 95.70 |
| WTG04 | 304.57 | 119.78 | 96.48 |
| WTG05 | 350.35 | 115.80 | 95.95 |
| WTG06 | 378.62 | 182.33 | 95.59 |
| WTG07 | 237.32 | 139.50 | 97.25 |
| WTG08 | 273.77 | 101.73 | 96.84 |
| WTG09 | 357.18 | 116.45 | 95.87 |
| WTG10 | 307.75 | 106.80 | 96.44 |
| WTG11 | 319.68 | 101.17 | 96.31 |
| WTG12 | 268.52 | 104.65 | 96.90 |

Contract availability: 96.35%

Annual net output: 98,573.652 MWh

Availability LDs: GBP 36,592.88

How I got there:

- Rules: Schedule 4 on 'Contract terms' rows 4-13 (availability formula 4.1, allocation 4.2-4.5, Contract Year 4.6, mean of the twelve WTGs 4.7, 97.0% guarantee, LD formula and GBP 55.00/MWh rate 4.8-4.10).
- C601 (SCADA communication lost) is struck through on 'Annex A codes' row 39, so it is unlisted and its stops count as Contractor Hours ('Stop log 2026' rows 89, 131, 176, 271, 311, 330, 411).
- Grid-coded stops are Excused only where 'Grid operator log' shows a Brannock Rigg event; that log is in UK local time ('Grid operator log'!A2), so it is compared in UTC. No event matches WTG03 row 285, WTG09 row 394; their work orders ('Work orders'!F60, F90) show converter failures.
- Three G101 stops have no Brannock event on their written dates, but each turbine has a site reset after a grid voltage dip on the day-month-swapped date ('Work orders' rows 19, 41, 50) and the grid log has a Brannock dip at the same time ('Grid operator log' rows 34, 36 and 41). Clause 4.2 corrects the timestamps, so they are Excused.
- WTG07's F520 stop on 'Stop log 2025' row 316 runs to 6 January 2026; its 130.25 h in 2026 are Contractor Hours.
- WTG05's converter fault ('Stop log 2026' row 103) overlaps the 14 March loss of mains (row 112); the overlap counts once, as Excused.
- Scheduled service is Excused up to 35 h per WTG: Variation No. 4 ('Contract terms' row 24) amended clause 4.3(b) from 2026, and the comment on that row gives the signed wording ('40 hours' replaced by '35 hours'; Halvard's 'Service excused (h)' column also stops there, 'Halvard statement'!O8); the transcribed 4.3(b) still shows the old 40 h without an amendment mark. Over the allowance: WTG04 47.42 h (12.42 h over), WTG06 36.50 h (1.50 h over), WTG08 35.33 h (0.33 h over), WTG09 36.75 h (1.75 h over), WTG10 35.67 h (0.67 h over), WTG11 35.92 h (0.92 h over), WTG12 35.50 h (0.50 h over); those hours are Contractor Hours.
- WTG06's owner-requested stop ('Stop log 2026' row 293) is Excused only within request OR-26-011 on the hidden 'Owner requests' sheet (row 9, 11 August 07:00-17:00); the rest is Contractor Hours.
- WTG11's main bearing exchange is only in 'Work orders' row 82 (13-17 October, no stop-log row); it counts as Contractor Hours.
- High-wind stops (E201) are genuine when the whole site stops; WTG03's two and WTG01's three E201 stops hit one turbine while the other eleven ran, and each turbine then had its nacelle anemometer replaced for reading high ('Work orders' rows 14 and 92). Clause 4.2 counts a stop by its actual cause, so those 13.33 h and 17.67 h are Contractor Hours, not Excused.
- Annual net output uses the latest settlement run per month on 'Revenue meter' (the re-posted runs in rows 30, 31, 32 replace their months).
- Contract availability is the mean of the twelve unrounded availabilities; LDs = (97% - CA) x 55.00 x net output / CA.
