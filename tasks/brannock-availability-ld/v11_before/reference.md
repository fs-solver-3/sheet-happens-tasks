| WTG | Contractor hours | Excused hours | Availability (%) |
|---|---|---|---|
| WTG01 | 313.17 | 122.45 | 96.37 |
| WTG02 | 280.65 | 119.42 | 96.75 |
| WTG03 | 355.27 | 114.00 | 95.89 |
| WTG04 | 299.57 | 124.78 | 96.53 |
| WTG05 | 350.35 | 115.80 | 95.95 |
| WTG06 | 377.12 | 183.83 | 95.60 |
| WTG07 | 237.32 | 139.50 | 97.25 |
| WTG08 | 273.43 | 102.07 | 96.84 |
| WTG09 | 355.43 | 118.20 | 95.89 |
| WTG10 | 307.08 | 107.47 | 96.45 |
| WTG11 | 318.77 | 102.08 | 96.32 |
| WTG12 | 268.02 | 105.15 | 96.90 |

Contract availability: 96.40%

Annual net output: 98,573.652 MWh

Availability LDs: GBP 33,997.62

How I got there:

- Rules: Schedule 4 on 'Contract terms' rows 4-13 (availability formula 4.1, allocation 4.2-4.5, Contract Year 4.6, mean of the twelve WTGs 4.7, 97.0% guarantee, LD formula and GBP 55.00/MWh rate 4.8-4.10).
- C601 (SCADA communication lost) is struck through on 'Annex A codes' row 39, so it is unlisted and its stops count as Contractor Hours ('Stop log 2026' rows 88, 126, 172, 269, 309, 327, 404).
- Grid-coded stops are Excused only where 'Grid operator log' shows a Brannock Rigg event; that log is in UK local time ('Grid operator log'!A2), so it is compared in UTC. No event matches WTG03 row 283, WTG09 row 389; their work orders ('Work orders'!F53, F83) show converter failures.
- Three grid stops are out of event-ID order with day and month swapped (WTG09 row 131, WTG10 row 181, WTG05 row 236); at their real dates they match the dips on 'Grid operator log' rows 34, 37 and 42, so they are Excused.
- WTG07's F520 stop on 'Stop log 2025' row 316 runs to 6 January 2026; its 130.25 h in 2026 are Contractor Hours.
- WTG05's converter fault ('Stop log 2026' row 99) overlaps the 14 March loss of mains (row 108); the overlap counts once, as Excused.
- Scheduled service is Excused up to 40 h per WTG; only WTG04 is over (47.42 h), so 7.42 h are Contractor Hours.
- WTG06's owner-requested stop ('Stop log 2026' row 291) is Excused only within request OR-26-011 on the hidden 'Owner requests' sheet (row 9, 11 August 07:00-17:00); the rest is Contractor Hours.
- WTG11's main bearing exchange is only in 'Work orders' row 75 (13-17 October, no stop-log row); it counts as Contractor Hours.
- Annual net output uses the latest settlement run per month on 'Revenue meter' (the re-posted runs in rows 30, 31, 32 replace their months).
- Contract availability is the mean of the twelve unrounded availabilities; LDs = (97% - CA) x 55.00 x net output / CA.
