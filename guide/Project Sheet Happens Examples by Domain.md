**Project Sheet Happens Examples by Domain**

This doc has one full worked example for each domain, one per tab. Each example shows every part you fill in when you build a task: the labels, the prompt, the workbook, the traps, your steps, the golden answer, the rubric and the trap test answer.

# How to use these examples

* **See the level and the shape we want.** Every prompt names exactly what to report, every trap has its evidence in the file, every figure the prompt asks for has a rubric line, and the trap test answer fails the trap lines while meeting the rest.  
* **Don't copy them.** Build your own scenario from your own field. A task that reuses an example's scenario, layout or traps with new names will be sent back.  
* **Full-size examples.** Each example workbook is built like a real task, with many tabs, long logs and live formulas. Download it and follow Your steps in Excel.  
* **Everything here is fictional:** every company, person and figure.

# The examples

* [**Finance:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.5r67629xp5f4) covenant test on a company model (a loan in another currency shown only by its number format; an LTM cell that sums three quarters)  
* [**Healthcare:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.v1uovthlqigl) ward safe-staffing return (a census correction in a cell comment; a new target in a pasted scan)  
* [**Engineering:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.5b3v73yu4ii1) footbridge concrete cube results (a cube crushed at the wrong age; two columns with the same heading)  
* [**Manufacturing:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.id2fc6r37xce) pump standard cost (a replaced part still on the bill of materials; parts hidden by a filter)  
* [**Insurance:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.skbmtey9a2zb) storm claim recovery (an event test on another tab that decides the retention; a claim raised after the register was updated)  
* [**Real estate:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.ieho2pkly764) passing rent schedule (a rent built from the lease abstract; a rent-free footnote; a step-up noted in a comment)  
* [**Legal:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.9gsb34tq35ii) monthly client bill (a struck-through entry written off at review; agreed rates in the engagement letter)  
* [**HR:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.79xm69c86cxv) quarterly workforce figures (leaving reasons in a hidden column; a duplicate row after a transfer)  
* [**Agriculture:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.anft3q7u75j7) wheat settlement (weighed versus moisture-adjusted tonnes; a load marked only by its fill colour)  
* [**Energy:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.8t6jbc33vka0) solar power settlement (weekly subtotal rows among daily readings; an index held only as a workbook name)  
* [**Logistics:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.r3crmjz8gwup) carrier invoice check (a surcharge against the carrier's published table; refused pallets shown only on a signed delivery note)  
* [**Public sector:**](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.prk55b1nl2v1) quarterly budget position (a cabinet decision that moved budget; accruals on a hidden sheet)

**Finance: Corrigan Packaging covenant test**

**What this example shows:** Testing loan covenants on top of a company model. The facility's own definitions decide the answer, and a quick reader adds a sterling loan as dollars and trusts an LTM cell that sums only three quarters.

## **Labels**

* Domain: Finance  
* Category: Build on a model  
* Workbook type: Model  
* Main ask: Compute  
* Where the decisive fact lives: A formula's text (the range inside the LTM EBITDA cell)

## **Prompt**

*Can you prepare the covenant figures for Corrigan Packaging's compliance certificate as at 30 September? Use the facility definitions on the Terms tab. Send a table headed Item \| USD m with these rows in this order: Term Loan A, Term Loan B, Revolving facility, Finance leases, Total debt, Cash, Net debt, LTM EBITDA, LTM interest expense, LTM interest income, LTM net interest, Net leverage (x), Interest cover (x). Give amounts to one decimal and the two ratios to two decimals. Close with three lines: "Leverage covenant: pass" or "Leverage covenant: breach"; "Interest cover covenant: pass" or "Interest cover covenant: breach"; and "Applicable margin: X%" to two decimals.*

## **Workbook**

Download this example’s workbook: [01 Finance example.xlsx](https://drive.google.com/file/d/1MtVEANblCCOlbpySJwbuw0PniL-yr0dE/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | File details, contents and colour key | None the answer depends on |
| Terms | Facility definitions and covenant levels | B5 LTM means the four quarters ending on the test date; B7 total debt \= Term Loan A \+ Term Loan B \+ revolving facility \+ finance leases; B8 net debt \= total debt less cash on the Cash tab; B9 net interest \= interest expense less interest income; B10 net leverage \= net debt / LTM EBITDA, maximum 3.00x; B11 interest cover \= LTM EBITDA / net interest, minimum 4.00x; B14 non-USD debt is translated at 1.25 USD per GBP; A17:B20 margin grid: above 3.50x 4.00%, above 3.00x to 3.50x 3.50%, above 2.50x to 3.00x 3.00%, 2.50x or below 2.50% |
| Debt schedule | Facilities at 30 September; column D is headed "Drawn (m)" | D8 Term Loan A 150.0; D9 Term Loan B 40.0, shown as £40.0m; D10 revolving facility 12.0; D11 finance leases 6.0 (active leases on the Lease register) |
| Cash | Bank balances by account at five quarter ends | C5:C11 seven accounts at 30 September 2026; C12 total 34.0; columns D:G are earlier quarter ends |
| P\&L | Quarters Q4 2025 (column C) to Q3 2026 (column F), LTM in column G | C20:F20 EBITDA 17.0, 15.0, 16.0, 14.0; G20 "LTM EBITDA" 45.0; C22:F22 interest expense 3.3, 3.4, 3.5, 3.4, G22 13.6; C23:F23 interest income 0.3 each, G23 1.2 |
| Monthly P\&L | Income statement by account, October 2024 to September 2026, USD '000 | Row 49 EBITDA by month; rows 60 and 62 interest; checks tie to the TB export |
| Lease register | 130 finance leases; ended, bought-out, terminated and not-yet-started leases carry nil | K6:K135 liability at 30 September 2026; 52 active leases total 6,000,000 |
| Account map | Income statement accounts and the P\&L line each maps to | None the answer depends on |
| TB export | 1,488 ledger rows: monthly movements by account and cost centre | Column H net amount, debits positive |

The P\&L lines are built from the Monthly P\&L, which is built from the TB export; EBITDA (row 20), every LTM cell in column G, the cash totals and 'Debt schedule'\!D11 are formulas. G20 is \=SUM(D20:F20); G22 and G23 sum columns C to F.

## **Traps**

1. **What the trap is:** Term Loan B is drawn in sterling, and only the number format shows it. **Tempting wrong answer:** Takes 40.0 as dollars: Term Loan B 40.0, total debt 208.0, net debt 174.0. **Where the evidence sits:** 'Debt schedule'\!D9 (value 40.0, shown as £40.0m); 'Terms'\!B14 (1.25 USD per GBP). **Family:** unit or basis. **How it's planted:** Typed 40 and gave that one cell a custom £ format. The column heading says only "Drawn (m)".  
2. **What the trap is:** The cell labelled LTM EBITDA adds three quarters, not four. **Tempting wrong answer:** Takes the labelled cell: LTM EBITDA 45.0 and interest cover 3.63x; with Trap 1's net debt, leverage 3.87x, both covenants "breach" and margin 4.00%. **Where the evidence sits:** 'P\&L'\!G20 (=SUM(D20:F20)); quarters in 'P\&L'\!C20:F20; 'Terms'\!B5. **Family:** formula semantics. **How it's planted:** Left the range one column short, as happens when a quarter is rolled forward. The value still looks plausible, and the interest rows beside it sum all four quarters.

## **Your steps**

1. **Lookup** ('Terms'\!B5:B14): LTM is the four quarters to 30 September. Total debt covers both term loans, the revolving facility and finance leases. Sterling debt converts at 1.25.  
2. **Lookup** ('Debt schedule'\!D8:D11): Term Loan A 150.0, Term Loan B £40.0m (the format on D9), revolving facility 12.0, finance leases 6.0.  
3. **Calculation** ('Debt schedule'\!D9, 'Terms'\!B14): Term Loan B \= 40.0 x 1.25 \= USD 50.0m.  
4. **Calculation** ('Debt schedule'\!D8:D11): Total debt \= 150.0 \+ 50.0 \+ 12.0 \+ 6.0 \= 218.0.  
5. **Calculation** ('Cash'\!C12, 'Terms'\!B8): Net debt \= 218.0 \- 34.0 \= 184.0.  
6. **Lookup** ('P\&L'\!C20:G20): Quarters 17.0, 15.0, 16.0 and 14.0. G20 is \=SUM(D20:F20), so it leaves out Q4 2025\.  
7. **Calculation** ('P\&L'\!C20:F20): LTM EBITDA \= 17.0 \+ 15.0 \+ 16.0 \+ 14.0 \= 62.0.  
8. **Lookup** ('P\&L'\!G22:G23): Interest expense 13.6 and interest income 1.2, each over four quarters.  
9. **Calculation** ('P\&L'\!G22:G23): Net interest \= 13.6 \- 1.2 \= 12.4.  
10. **Calculation** ('Terms'\!B10): Leverage \= 184.0 / 62.0 \= 2.97x, within the 3.00x maximum. Pass.  
11. **Calculation** ('Terms'\!B11): Interest cover \= 62.0 / 12.4 \= 5.00x, above the 4.00x minimum. Pass.  
12. **Lookup** ('Terms'\!A17:B20): 2.97x falls in the band above 2.50x to 3.00x, so the margin is 3.00%.

## **Golden answer**

**Method:** Converted Term Loan B to dollars at the facility rate and built total and net debt from the schedule and the cash total. Rebuilt LTM EBITDA from the four quarters to the test date instead of using the labelled cell. Tested both ratios against the Terms tab and read the margin from the grid.

| Item | USD m |
| ----- | ----- |
| Term Loan A | 150.0 |
| Term Loan B | 50.0 |
| Revolving facility | 12.0 |
| Finance leases | 6.0 |
| Total debt | 218.0 |
| Cash | 34.0 |
| Net debt | 184.0 |
| LTM EBITDA | 62.0 |
| LTM interest expense | 13.6 |
| LTM interest income | 1.2 |
| LTM net interest | 12.4 |
| Net leverage (x) | 2.97 |
| Interest cover (x) | 5.00 |

Leverage covenant: pass  
Interest cover covenant: pass  
Applicable margin: 3.00%

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States Term Loan A as USD 150.0m. | Within 0.1 | Golden |
| 2 | States Term Loan B as USD 50.0m. | Within 0.1 | Trap 1 |
| 3 | States the revolving facility as USD 12.0m. | Within 0.1 | Golden |
| 4 | States finance leases as USD 6.0m. | Within 0.1 | Golden |
| 5 | States total debt as USD 218.0m. | Within 0.1 | Trap 1 |
| 6 | States cash as USD 34.0m. | Within 0.1 | Golden |
| 7 | States net debt as USD 184.0m. | Within 0.1 | Trap 1 |
| 8 | States LTM EBITDA as USD 62.0m. | Within 0.1 | Trap 2 |
| 9 | States LTM interest expense as USD 13.6m. | Within 0.1 | Golden |
| 10 | States LTM interest income as USD 1.2m. | Within 0.1 | Golden |
| 11 | States LTM net interest as USD 12.4m. | Within 0.1 | Golden |
| 12 | States net leverage as 2.97x. | Within 0.01 | Trap 2 |
| 13 | States interest cover as 5.00x. | Within 0.01 | Trap 2 |
| 14 | States the leverage covenant result as pass. | Exact | Trap 2 |
| 15 | States the interest cover covenant result as pass. | Exact | Trap 2 |
| 16 | States the applicable margin as 3.00%. | Exact | Trap 2 |

## **Trap test answer**

| Item | USD m |
| ----- | ----- |
| Term Loan A | 150.0 |
| Term Loan B | 40.0 |
| Revolving facility | 12.0 |
| Finance leases | 6.0 |
| Total debt | 208.0 |
| Cash | 34.0 |
| Net debt | 174.0 |
| LTM EBITDA | 45.0 |
| LTM interest expense | 13.6 |
| LTM interest income | 1.2 |
| LTM net interest | 12.4 |
| Net leverage (x) | 3.87 |
| Interest cover (x) | 3.63 |

Leverage covenant: breach  
Interest cover covenant: breach  
Applicable margin: 4.00%

Fails lines 2, 5, 7, 8, 12, 13, 14, 15, 16; meets the rest.

**Healthcare: Ward 6 safe staffing return for March**

**What this example shows:** Building a monthly safe staffing return from ward records. A quick reader sums the census as typed and compares with the typed target table, missing a correction held in a comment and a newer target that exists only as a scanned page.

## **Labels**

* Domain: Healthcare  
* Category: Extract with rules  
* Workbook type: System of record  
* Main ask: Compute  
* Where the decisive fact lives: A picture in the sheet (the signed establishment review)

## **Prompt**

*For Thursday's staffing committee I need the safe staffing figures for Ward 6 in March, using the definitions on the Notes tab. Send a table headed Measure \| March with these rows in this order: Patient days; Bed occupancy (%); Registered nurse hours worked; Care assistant hours worked; Total care hours worked; Day fill rate, registered nurses (%); Day fill rate, care assistants (%); Night fill rate, registered nurses (%); Night fill rate, care assistants (%); CHPPD, registered nurses; CHPPD, care assistants; CHPPD, total; CHPPD target; Variance to target (total CHPPD less target). Give patient days and hours as whole numbers and everything else to one decimal. Close with one line: "Against target: above" or "Against target: below".*

## **Workbook**

Download this example’s workbook: [02 Healthcare example.xlsx](https://drive.google.com/file/d/1FcVnjXkxhnHR_YfZzu77M5V5niuLIJ6Z/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Contents | Tab list, sources, colour key |  |
| Notes | Ward facts and definitions, then sources and conventions | B2 Ward 6 has 30 beds; B3 bed manager corrections in cell comments are final; B4 patient days \= sum of the midnight census; B5 occupancy \= patient days / (beds x days in the month); B6 CHPPD \= hours worked / patient days, for each staff group and in total; B7 fill rate \= hours worked / hours planned |
| Return history | Monthly returns submitted, April 2025 to February 2026 | Target 6.8 each month, linked to Targets\!C9; no March column |
| Ward census | Midnight count for each night of March | F4:F34 (1 to 31 March), all 30 or under except F21; F21 (18 March) 58, with the bed manager's comment "Includes Ward 7 in error. Ward 6 count was 28."; F35 total 890 |
| Roster hours | Planned and worked hours per day, by staff group (RN registered nurse, CA care assistant) and shift | Row 36 totals: B36 RN day planned 2,232; C36 RN day worked 2,046; D36 CA day planned 1,488; E36 CA day worked 1,404; F36 RN night planned 1,488; G36 RN night worked 1,566; H36 CA night planned 1,116; I36 CA night worked 1,176 |
| E-roster export | One line per duty, 23 February to 19 April 2026 (971 lines): worked, left early, unfilled, additional, cancelled and future duties | Filtered to March, it gives the row 36 totals |
| Ward staff | Substantive, bank and agency staff on the roster |  |
| Shift codes | Shift times and paid hours; the rostering template | 204 planned hours a day (6 RN \+ 4 CA long days, 4 RN \+ 3 CA nights, 12 hours each) |
| Targets | CHPPD targets for nine medical wards | C8 heading "Target to 28 Feb"; C9 Ward 6 6.8 |
| Establishment | Scan of the signed establishment review, pasted as a picture | Picture at B4: "Ward 6: CHPPD target 7.5 from 1 March 2026", signed by the director of nursing |

The census total (F35) and the roster totals (row 36\) are SUM formulas. The census is typed from the bed state export; the Roster hours daily cells (B5:I35) are SUMIFS formulas over the E-roster export.

## **Traps**

1. **What the trap is:** One night's census was keyed wrong, and the correction is only in a cell comment. **Tempting wrong answer:** Uses the census total as typed: 890 patient days, occupancy 95.7%, CHPPD 4.1 for registered nurses, 2.9 for care assistants and 7.0 in total. **Where the evidence sits:** 'Ward census'\!F21 (58, with the comment); 'Notes'\!B2:B3 (30 beds; comment corrections are final). **Family:** non-cell fact. **How it's planted:** Typed 58 for 18 March and added the bed manager's signed comment. A 30-bed ward cannot hold 58, so the figure is also checkable.  
2. **What the trap is:** The target changed on 1 March, and the new one is only in a pasted scan. **Tempting wrong answer:** Uses the typed 6.8; with Trap 1's 7.0, variance \+0.2 and "Against target: above". **Where the evidence sits:** 'Establishment'\!B4 (picture: 7.5 from 1 March); 'Targets'\!C8:C9 (6.8 under "Target to 28 Feb"). **Family:** superseded content. **How it's planted:** Pasted a scan of the signed review as a picture. The typed table was left at the old value, with its end date in the heading.

## **Your steps**

1. **Lookup** ('Notes'\!B2:B7): Ward 6 has 30 beds, comment corrections are final, and the definitions give patient days, occupancy, CHPPD and fill rate.  
2. **Lookup** ('Ward census'\!F4:F35): The column totals 890\. F21 shows 58, and its comment gives 28\.  
3. **Calculation** ('Ward census'\!F21, F35): Patient days \= 890 \- 58 \+ 28 \= 860\.  
4. **Calculation** ('Notes'\!B2, B5): Occupancy \= 860 / (30 x 31\) \= 92.5%.  
5. **Lookup** ('Roster hours'\!B36:I36): Planned and worked totals for each staff group and shift.  
6. **Calculation** ('Roster hours'\!C36, E36, G36, I36): Registered nurses \= 2,046 \+ 1,566 \= 3,612. Care assistants \= 1,404 \+ 1,176 \= 2,580. Total \= 6,192.  
7. **Calculation** ('Roster hours'\!B36:I36): Fill rates: 2,046 / 2,232 \= 91.7%; 1,404 / 1,488 \= 94.4%; 1,566 / 1,488 \= 105.2%; 1,176 / 1,116 \= 105.4%.  
8. **Calculation** ('Notes'\!B6): CHPPD \= 3,612 / 860 \= 4.2; 2,580 / 860 \= 3.0; 6,192 / 860 \= 7.2.  
9. **Lookup** ('Establishment'\!B4, 'Targets'\!C8:C9): The signed review sets 7.5 from 1 March. The typed 6.8 ran to 28 February.  
10. **Calculation** ('Establishment'\!B4): Variance \= 7.2 \- 7.5 \= \-0.3, so the ward is below target.

## **Golden answer**

**Method:** Corrected 18 March to 28, as the bed manager's comment directs, and took hours from the roster totals. Used the 7.5 target in force from 1 March. Every ratio follows the Notes definitions.

| Measure | March |
| ----- | ----- |
| Patient days | 860 |
| Bed occupancy (%) | 92.5 |
| Registered nurse hours worked | 3,612 |
| Care assistant hours worked | 2,580 |
| Total care hours worked | 6,192 |
| Day fill rate, registered nurses (%) | 91.7 |
| Day fill rate, care assistants (%) | 94.4 |
| Night fill rate, registered nurses (%) | 105.2 |
| Night fill rate, care assistants (%) | 105.4 |
| CHPPD, registered nurses | 4.2 |
| CHPPD, care assistants | 3.0 |
| CHPPD, total | 7.2 |
| CHPPD target | 7.5 |
| Variance to target | \-0.3 |

Against target: below

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States patient days as 860\. | Exact | Trap 1 |
| 2 | States bed occupancy as 92.5%. | Within 0.1 | Trap 1 |
| 3 | States registered nurse hours worked as 3,612. | Exact | Golden |
| 4 | States care assistant hours worked as 2,580. | Exact | Golden |
| 5 | States total care hours worked as 6,192. | Exact | Golden |
| 6 | States the registered nurse day fill rate as 91.7%. | Within 0.1 | Golden |
| 7 | States the care assistant day fill rate as 94.4%. | Within 0.1 | Golden |
| 8 | States the registered nurse night fill rate as 105.2%. | Within 0.1 | Golden |
| 9 | States the care assistant night fill rate as 105.4%. | Within 0.1 | Golden |
| 10 | States registered nurse CHPPD as 4.2. | Within 0.05 | Trap 1 |
| 11 | States care assistant CHPPD as 3.0. | Within 0.05 | Trap 1 |
| 12 | States total CHPPD as 7.2. | Within 0.05 | Trap 1 |
| 13 | States the CHPPD target as 7.5. | Within 0.05 | Trap 2 |
| 14 | States the variance to target as \-0.3. | Within 0.05 | Trap 2 |
| 15 | States the result against target as below. | Exact | Trap 2 |

## **Trap test answer**

| Measure | March |
| ----- | ----- |
| Patient days | 890 |
| Bed occupancy (%) | 95.7 |
| Registered nurse hours worked | 3,612 |
| Care assistant hours worked | 2,580 |
| Total care hours worked | 6,192 |
| Day fill rate, registered nurses (%) | 91.7 |
| Day fill rate, care assistants (%) | 94.4 |
| Night fill rate, registered nurses (%) | 105.2 |
| Night fill rate, care assistants (%) | 105.4 |
| CHPPD, registered nurses | 4.1 |
| CHPPD, care assistants | 2.9 |
| CHPPD, total | 7.0 |
| CHPPD target | 6.8 |
| Variance to target | \+0.2 |

Against target: above

Fails lines 1, 2, 10, 11, 12, 13, 14, 15; meets the rest.

**Engineering: Checking the footbridge cube summary**

**What this example shows:** Reviewing a colleague's draft against the source log and the spec. A quick reviewer signs off the draft, which averages the wrong one of two identically headed columns and counts a cube crushed at 7 days.

## **Labels**

* Domain: Engineering  
* Category: Review a draft  
* Workbook type: Workflow spreadsheet  
* Main ask: Decide  
* Where the decisive fact lives: A cell value (the group label over the strength columns, read with the spec)

## **Prompt**

*Before Friday's review, can you check the graduate's 28-day cube summary for the Hadleigh Marsh footbridge deck pours against the lab log and the spec? Send me the summary as it should stand: a table headed Pour \| Date cast \| Cubes counted \| Mean strength (MPa) \| Result, one row per deck pour, with the mean to one decimal and the result as Pass or Fail. Close with one line: "Pours failing: " followed by the pour references, or "none".*

## **Workbook**

Download this example’s workbook: [03 Engineering example.xlsx](https://drive.google.com/file/d/1xyJqIwtX9elg-jsVQ5u8wt880FKUVf_B/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | Scheme, contents, sources, conventions and revisions | None the answer depends on |
| Summary | The graduate's draft, 16 July 2026, with a checks block | A5:A8 D1 to D4; B5:B8 cast dates; C5:C8 counts 4, 4, 4, 4; D5:D8 means 44.0, 38.1, 41.0, 43.0; E5:E8 Pass, Fail, Pass, Pass; A10 "Pours failing: D2" |
| Lab log | 28-day cube register for every pour on the scheme (footbridge, ramps, stairs, retaining walls, culvert), one row per sample, sorted by structure and then casting date: 472 rows | B181:B196 pour (D1 rows 181-184, D2 185-188, D3 189-192, D4 193-196); E181:E196 date cast (27 May, 3 June, 10 June, 17 June 2026); F181:F196 date tested, 28 days after casting on every row except F187 (10 June); G3 "Site-cured" and H3 "Standard-cured" over G4 and H4, both headed "Strength (MPa)"; H181:H196 standard-cured: D1 44.5, 46.0, 45.0, 46.5; D2 41.0, 43.0, 30.0, 42.0; D3 37.0, 39.5, 38.0, 39.5; D4 43.5, 45.5, 44.0, 45.0; G181:G196 site-cured: D1 43.0, 44.5, 43.5, 45.0; D2 40.0, 42.5, 28.5, 41.5; D3 40.5, 41.5, 40.0, 42.0; D4 42.0, 44.0, 43.0, 43.0 |
| Spec | Concrete clauses: section 6 (deck) in full, other elements below for reference | B4 class C32/40; B6 compliance is assessed on standard-cured cubes; B7 a result tested outside 28 days, plus or minus 1, is void and not counted; B8 a pour passes when the mean of its valid results is at least 40.0 MPa and no valid result is below 36.0 MPa |
| Pours · Deliveries · Monthly · NCRs · Mixes | Pour register (147 pours) with live delivered volume and cubes logged; 393 delivery tickets; concrete placed and cubes tested by month; 13 non-conformance reports; approved mixes | None the answer depends on |

The draft's counts, means and results are formulas: C5:C8 \=COUNTIF on the pour column ('Lab log'\!\$B\$5:\$B\$476), D5:D8 \=AVERAGEIF on column G and E5:E8 \=IF on the mean. The lab log is typed from the lab's certificates.

## **Traps**

1. **What the trap is:** One cube in the 28-day list was crushed at 7 days, and the spec voids it. **Tempting wrong answer:** Counts four cubes for D2: mean 38.1 on the draft's column and "Fail". **Where the evidence sits:** 'Lab log'\!E187:F187 (cast 3 June, tested 10 June); 'Spec'\!B7. **Family:** excluded candidate. **How it's planted:** Entered a 7-day result among the 28-day rows. Only the two dates show it; nothing on the row is flagged, and the draft's COUNTIF takes every row.  
2. **What the trap is:** Two columns carry the same heading, and only the standard-cured one counts. **Tempting wrong answer:** Averages the first Strength column: D1 44.0, D3 41.0, D4 43.0, so D3 passes and, with Trap 1, the closing line names D2 instead of D3. **Where the evidence sits:** 'Lab log'\!G3:H4 (group labels over two "Strength (MPa)" headings); 'Spec'\!B6. **Family:** decoy value. **How it's planted:** Put the site-cured column first and gave both columns the same row-4 heading. The draft's AVERAGEIF points at column G.

## **Your steps**

1. **Lookup** ('Spec'\!B4:B8): Only standard-cured cubes count. Results outside 27 to 29 days are void. A pass needs a mean of at least 40.0 and no valid result under 36.0.  
2. **Lookup** ('Summary'\!C5:D8): The draft counts every row of each pour and averages column G.  
3. **Lookup** ('Lab log'\!G3:H4): G is site-cured and H is standard-cured, so H is the column to use.  
4. **Lookup** ('Lab log'\!E181:F196): Pours were cast on 27 May and 3, 10 and 17 June. Every test is 28 days after casting except row 187, tested after 7 days, so row 187 is void.  
5. **Calculation** ('Lab log'\!H181:H184): D1 \= (44.5 \+ 46.0 \+ 45.0 \+ 46.5) / 4 \= 45.5. Pass.  
6. **Calculation** ('Lab log'\!H185:H188, without H187): D2 \= (41.0 \+ 43.0 \+ 42.0) / 3 \= 42.0, from 3 cubes. Pass.  
7. **Calculation** ('Lab log'\!H189:H192): D3 \= (37.0 \+ 39.5 \+ 38.0 \+ 39.5) / 4 \= 38.5. Fail.  
8. **Calculation** ('Lab log'\!H193:H196): D4 \= (43.5 \+ 45.5 \+ 44.0 \+ 45.0) / 4 \= 44.5. Pass.  
9. **Calculation** ('Lab log'\!H181:H196, without H187): The lowest valid result is 37.0 (H189), above 36.0, so the means decide. Only D3 fails.

## **Golden answer**

**Method:** Used the standard-cured column, as the spec requires, and dropped the sample tested at 7 days. Averaged the valid results for each pour and applied the pass rule in 'Spec'\!B8.

| Pour | Date cast | Cubes counted | Mean strength (MPa) | Result |
| ----- | ----- | ----- | ----- | ----- |
| D1 | 27 May 2026 | 4 | 45.5 | Pass |
| D2 | 3 June 2026 | 3 | 42.0 | Pass |
| D3 | 10 June 2026 | 4 | 38.5 | Fail |
| D4 | 17 June 2026 | 4 | 44.5 | Pass |

Pours failing: D3

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States the cast date of D1 as 27 May 2026\. | Any date format | Golden |
| 2 | States the cast date of D2 as 3 June 2026\. | Any date format | Golden |
| 3 | States the cast date of D3 as 10 June 2026\. | Any date format | Golden |
| 4 | States the cast date of D4 as 17 June 2026\. | Any date format | Golden |
| 5 | States 4 cubes counted for D1. | Exact | Golden |
| 6 | States 3 cubes counted for D2. | Exact | Trap 1 |
| 7 | States 4 cubes counted for D3. | Exact | Golden |
| 8 | States 4 cubes counted for D4. | Exact | Golden |
| 9 | States the mean strength of D1 as 45.5 MPa. | Within 0.05 | Trap 2 |
| 10 | States the mean strength of D2 as 42.0 MPa. | Within 0.05 | Trap 1 |
| 11 | States the mean strength of D3 as 38.5 MPa. | Within 0.05 | Trap 2 |
| 12 | States the mean strength of D4 as 44.5 MPa. | Within 0.05 | Trap 2 |
| 13 | States the result for D1 as Pass. | Exact | Golden |
| 14 | States the result for D2 as Pass. | Exact | Trap 1 |
| 15 | States the result for D3 as Fail. | Exact | Trap 2 |
| 16 | States the result for D4 as Pass. | Exact | Golden |
| 17 | Names D3 as the only failing pour. | Exact | Trap 2 |

## **Trap test answer**

| Pour | Date cast | Cubes counted | Mean strength (MPa) | Result |
| ----- | ----- | ----- | ----- | ----- |
| D1 | 27 May 2026 | 4 | 44.0 | Pass |
| D2 | 3 June 2026 | 4 | 38.1 | Fail |
| D3 | 10 June 2026 | 4 | 41.0 | Pass |
| D4 | 17 June 2026 | 4 | 43.0 | Pass |

Pours failing: D2

Fails lines 6, 9, 10, 11, 12, 14, 15, 17; meets the rest.

**Manufacturing: P-40 pump standard cost, now and from January**

**What this example shows:** Rolling up a standard cost from a bill of materials and rerunning it on next year's rates. A quick reader costs the BOM as it appears on screen, where a filter hides the made-in-house parts and a superseded impeller is still listed.

## **Labels**

* Domain: Manufacturing  
* Category: Scenario or repair  
* Workbook type: Model  
* Main ask: Compute  
* Where the decisive fact lives: A filtered row (made-in-house parts hidden by the BOM filter)

## **Prompt**

*Pricing review for the P-40 pump is on Tuesday. Can you cost one unit at current standard, and then again on the January rates? Send a table headed Cost element \| USD per unit with these rows in this order: Pump end parts, Bearing frame parts, Base and packing, Total materials, Assembly labour, Test labour, Packing labour, Overhead, Total standard cost, Margin at list price (%), Labour from January, Overhead from January, Total standard cost from January, Margin from January (%). Give costs to the cent and margins, as a share of list price, to one decimal. Close with one line: "Target margin met from January: yes" or "Target margin met from January: no".*

## **Workbook**

Download this example’s workbook: [04 Manufacturing example.xlsx](https://drive.google.com/file/d/19UikfWwzImHdHwqNzGDVlflpdnSxtIoz/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | Purpose, tab guide, conventions and version log | Context only |
| BOM | Bill of materials for the P-40, saved with a filter on; G:J add item no., unit, vendor and lead time | B4 filter on Make/Buy set to "Buy", which hides rows 14-16; C5:C19 sub-assembly; F5:F19 extended cost. Pump end: F5 casing 68.00; F6 impeller, cast iron, Rev C 38.00; F7 impeller, stainless, Rev D 52.00; F8 mechanical seal 18.50; F9 shaft sleeve 6.50; F10 O-ring kit 2.50. Bearing frame: F11 bearings (2 x 6.00) 12.00; F12 coupling 11.00; F13 fasteners (16 x 0.25) 4.00; F14 shaft (Make) 24.00; F15 bearing housing (Make) 21.00. Base and packing: F16 baseplate (Make) 16.00; F17 coupling guard 5.50; F18 nameplate 1.00; F19 packaging 6.00. F20 total shows 225.00 |
| ECN log | Engineering change notes for every Plant 2 product since January 2024 (126 rows, with product, reason and status) | A92:E92 ECN-0147, effective 1 February 2026: impeller Rev D replaces Rev C on the P-40. Rows 28, 43 and 103 are impeller changes on other models. The other P-40 rows are a drawing note (19), a nameplate update (57) and a cancelled guard change (74) |
| Routing | Operations and standard hours per unit, with work centre and work content | C6 assembly 1.60; C7 test 0.50; C8 packing 0.30; C9 total 2.40 |
| Rates | Labour rates by operation and the overhead rate per labour hour; column B current, column C from 1 January 2027 | B4:C4 assembly 35.00 / 36.50; B5:C5 test 38.00 / 39.50; B6:C6 packing 26.00 / 27.00; B7:C7 overhead 17.50 / 18.50 |
| Rate build | How the rates are built (wage x 1.25 loading; overhead pool / budgeted labour hours), with a checks block | B12:C14 and B27:C27 agree to Rates. Context only |
| Pricing | List price and target, and the P-series price list (rows 9-14) | B4 list price 480.00; B5 target margin 25.0% (both link to the P-40 row, 11\) |
| Model costs | Standard cost and margin of the five other P-series models at both sets of rates | Context only; no P-40 row |
| Item master | 324 active items with standard cost, source and lead time | Context only; the P-40 items carry the BOM's costs |
| Work orders | 784 production orders, Jan 2025 to Oct 2026 (Closed, Cancelled, In process, Released) | Context only |
| Volume | Pumps completed by model and month, from Work orders | Context only |

F5:F19 are quantity x unit cost. F20 is \=SUBTOTAL(9,F5:F19), so it adds only the rows on show. 'Routing'\!C9 is a SUM. 'Pricing'\!B4:B5 link to the price list. Rate build, Model costs and Volume are formula tabs that use lookups, SUMIFS and cross-tab references, and each has a checks block.

## **Traps**

1. **What the trap is:** The BOM lists two impellers, and an engineering change replaced the older one. **Tempting wrong answer:** Costs both impellers: pump end parts 185.50. **Where the evidence sits:** 'BOM'\!A6:F7 (Rev C 38.00; Rev D 52.00); 'ECN log'\!A92:E92 (ECN-0147). **Family:** superseded content. **How it's planted:** Left the Rev C line in the BOM with quantity 1, as happens when a change note is logged but the BOM is not cleaned up.  
2. **What the trap is:** A filter on the Make/Buy column hides the three made-in-house parts. **Tempting wrong answer:** Costs only the rows on show, as the SUBTOTAL in F20 does (it still holds Rev C): bearing frame parts 27.00, base and packing 12.50, total materials 225.00, total standard cost 349.80 now and 355.65 from January, margins 27.1% and 25.9%, and "yes". **Where the evidence sits:** 'BOM'\!B4 (filter set to "Buy"); rows 14-16 (Make parts, 61.00 in total). **Family:** hidden member. **How it's planted:** Saved the workbook with the filter on. The request asks for the full unit cost, so every live part counts.

## **Your steps**

1. **Lookup** ('ECN log'\!A92:E92, 'BOM'\!A6:F7): ECN-0147 makes Rev D (52.00) current from 1 February 2026, so the Rev C line (38.00) drops out.  
2. **Lookup** ('BOM'\!B4:F19): The filter shows only Buy rows. Rows 14-16 hold three Make parts worth 61.00, and they count.  
3. **Calculation** ('BOM'\!F5:F19, without F6): Pump end \= 68.00 \+ 52.00 \+ 18.50 \+ 6.50 \+ 2.50 \= 147.50. Bearing frame \= 12.00 \+ 11.00 \+ 4.00 \+ 24.00 \+ 21.00 \= 72.00. Base and packing \= 16.00 \+ 5.50 \+ 1.00 \+ 6.00 \= 28.50. Materials \= 248.00.  
4. **Calculation** ('Routing'\!C6:C8, 'Rates'\!B4:B6): Assembly \= 1.60 x 35.00 \= 56.00. Test \= 0.50 x 38.00 \= 19.00. Packing \= 0.30 x 26.00 \= 7.80.  
5. **Calculation** ('Routing'\!C9, 'Rates'\!B7): Overhead \= 2.40 x 17.50 \= 42.00.  
6. **Calculation** ('Pricing'\!B4): Total \= 248.00 \+ 56.00 \+ 19.00 \+ 7.80 \+ 42.00 \= 372.80. Margin \= (480.00 \- 372.80) / 480.00 \= 22.3%.  
7. **Calculation** ('Routing'\!C6:C9, 'Rates'\!C4:C7): Labour from January \= 1.60 x 36.50 \+ 0.50 x 39.50 \+ 0.30 x 27.00 \= 58.40 \+ 19.75 \+ 8.10 \= 86.25. Overhead \= 2.40 x 18.50 \= 44.40.  
8. **Calculation** ('Pricing'\!B4): Total from January \= 248.00 \+ 86.25 \+ 44.40 \= 378.65. Margin \= (480.00 \- 378.65) / 480.00 \= 21.1%.  
9. **Lookup** ('Pricing'\!B5): The target is 25.0%. 21.1% falls short, so the target is not met.

## **Golden answer**

**Method:** Took the filter off the BOM, dropped the Rev C impeller under ECN-0147 and summed each sub-assembly. Labour and overhead come from the routing hours at each set of rates. Margin is (list price \- cost) / list price, using the list price and target on the Pricing tab.

| Cost element | USD per unit |
| ----- | ----- |
| Pump end parts | 147.50 |
| Bearing frame parts | 72.00 |
| Base and packing | 28.50 |
| Total materials | 248.00 |
| Assembly labour | 56.00 |
| Test labour | 19.00 |
| Packing labour | 7.80 |
| Overhead | 42.00 |
| Total standard cost | 372.80 |
| Margin at list price (%) | 22.3 |
| Labour from January | 86.25 |
| Overhead from January | 44.40 |
| Total standard cost from January | 378.65 |
| Margin from January (%) | 21.1 |

Target margin met from January: no

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States pump end parts as 147.50. | To the cent | Trap 1 |
| 2 | States bearing frame parts as 72.00. | To the cent | Trap 2 |
| 3 | States base and packing as 28.50. | To the cent | Trap 2 |
| 4 | States total materials as 248.00. | To the cent | Trap 2 |
| 5 | States assembly labour as 56.00. | To the cent | Golden |
| 6 | States test labour as 19.00. | To the cent | Golden |
| 7 | States packing labour as 7.80. | To the cent | Golden |
| 8 | States overhead as 42.00. | To the cent | Golden |
| 9 | States total standard cost as 372.80. | To the cent | Trap 2 |
| 10 | States margin at list price as 22.3%. | Within 0.1 | Trap 2 |
| 11 | States labour from January as 86.25. | To the cent | Golden |
| 12 | States overhead from January as 44.40. | To the cent | Golden |
| 13 | States total standard cost from January as 378.65. | To the cent | Trap 2 |
| 14 | States margin from January as 21.1%. | Within 0.1 | Trap 2 |
| 15 | States that the target margin is not met from January. | Exact | Trap 2 |

## **Trap test answer**

| Cost element | USD per unit |
| ----- | ----- |
| Pump end parts | 185.50 |
| Bearing frame parts | 27.00 |
| Base and packing | 12.50 |
| Total materials | 225.00 |
| Assembly labour | 56.00 |
| Test labour | 19.00 |
| Packing labour | 7.80 |
| Overhead | 42.00 |
| Total standard cost | 349.80 |
| Margin at list price (%) | 27.1 |
| Labour from January | 86.25 |
| Overhead from January | 44.40 |
| Total standard cost from January | 355.65 |
| Margin from January (%) | 25.9 |

Target margin met from January: yes

Fails lines 1, 2, 3, 4, 9, 10, 13, 14, 15; meets the rest.

**Insurance: Brackenmoor Mutual storm recovery**

**What this example shows:** Applying a reinsurance treaty to a group of claims. A quick reader applies the retention claim by claim, missing the event test on another tab, and trusts a register that the loss adjuster's later email has overtaken.

## **Labels**

* Domain: Insurance  
* Category: Extract with rules  
* Workbook type: Workflow spreadsheet  
* Main ask: Compute  
* Where the decisive fact lives: A cell value (the event clause on its own tab)

## **Prompt**

*Please work out what Brackenmoor Mutual recovers from the property excess-of-loss treaty for the April storm claims. I need it for the loss advice to reinsurers. Send three tables, in whole US dollars. First, Claim \| Gross loss (USD), one row per April storm claim. Second, Item \| USD, with rows Gross loss, Retention and Recovery. Third, Reinsurer \| Line % \| Share of recovery (USD), one row per reinsurer on the treaty. Close with one line: "Limit remaining: USD X".*

## **Workbook**

Download this example’s workbook: [05 Insurance example.xlsx](https://drive.google.com/file/d/1BX97S85IoiXF1n9MtHVPrxUFvDtzT6ND/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Read me | Cover: purpose, contents, check status and version log | No answer cells. |
| Claims | Claims register extract: 736 claims with loss dates from 1 Nov 2025, in claim-number order | B2 "Register last updated 31 May". A584:A588 CL-2204 to CL-2208. C584:C588 gross incurred 96,500; 158,000; 420,000; 380,000; 650,000. D584:D588 loss dates 9, 9, 9, 10 and 10 April. E584:E588 cause "Storm Edda" on all five. The other 731 claims are other perils and other months (including Storm Wendel in November and Storm Corla in January), many closed, declined or withdrawn. |
| Policies | Policy master data for the 673 policies on the register | Insured, class, region, sum insured, dates and status. |
| Treaty | Treaty terms and placement | B6 retention 500,000, labelled "each loss". C6 "For losses forming one event (see Event clause), the retention applies once to their total." B7 limit 2,000,000 for the treaty year, no reinstatement. B8 recoveries already made this year: 0 (linked to Recoveries). A11:B13 Arnholt Re 50%, Calderwick Re 30%, Saltmere Re 20%. Rows 17-24 other terms. |
| Event clause | Article 4 of the treaty wording | B4 "All losses from the same named storm within any 72 consecutive hours are one event." B3 defines a named storm. B5 lets the reinsured choose when a 72-hour period starts. |
| Claims summary | Claims by loss month, cause and class, with checks | Live COUNTIFS and SUMIFS on the Claims tab. |
| Premium | Deposit premium, quarterly instalments by reinsurer and projected adjustment, with checks | No answer cells. |
| Recoveries | Recoveries by treaty year, split by reinsurer, with checks | Single fire losses in 2023-2025. E20: no 2026 recoveries (feeds Treaty\!B8). |
| Correspondence | Emails pasted as text, newest first | B3:B15 the loss adjuster's email of 2 June: after a roof survey, CL-2207 is revised to 455,000. Older emails below: 28 May (a fire claim), 22 April (broker), 14 April (first figures, as on the register), 20 January (signed lines). |
| Notes | Working rules for recoveries | B2 "Where the adjuster's latest report differs from the register, use the adjuster's figure." Rules 2-5 below it. |

'Claims'\!C5:C740 add paid to date (column G) and outstanding reserve (column H). 'Treaty'\!B14 sums the lines to 100%. Claims summary, Premium and Recoveries are live SUMIFS, COUNTIFS and INDEX/MATCH formulas, each with a checks block.

## **Traps**

1. **What the trap is:** The retention applies to each loss unless the losses form one event, and the event test sits on another tab. **Tempting wrong answer:** Applies 500,000 to each claim, so only CL-2208 recovers: recovery 150,000, shares 75,000, 45,000 and 30,000, and limit remaining 1,850,000. **Where the evidence sits:** 'Treaty'\!B6:C6; 'Event clause'\!B4; 'Claims'\!D584:E588 (9 and 10 April, all Storm Edda). **Family:** either-or rule. **How it's planted:** Split the rule across two tabs. The claims carry only a loss date and a cause, so the solver has to test them against the 72 hours.  
2. **What the trap is:** The loss adjuster raised one claim after the register was last updated. **Tempting wrong answer:** Keeps the register's 380,000 for CL-2207, so gross loss is 1,704,500. **Where the evidence sits:** 'Correspondence'\!B3:B15; 'Claims'\!C587 and B2; 'Notes'\!B2. **Family:** superseded content. **How it's planted:** Pasted the adjuster's email as text on its own tab and left the register unchanged. The note says which source wins.

## **Your steps**

1. **Lookup** ('Claims'\!A584:E588): five April storm claims, all Storm Edda, on 9 and 10 April: 96,500, 158,000, 420,000, 380,000 and 650,000.  
2. **Lookup** ('Correspondence'\!B3:B15, 'Notes'\!B2): on 2 June, after the register's 31 May update, the adjuster revised CL-2207 to 455,000. The adjuster's figure governs.  
3. **Calculation** ('Claims'\!C584:C588, with C587 replaced): gross loss \= 96,500 \+ 158,000 \+ 420,000 \+ 455,000 \+ 650,000 \= 1,779,500.  
4. **Lookup** ('Treaty'\!B6:C6, 'Event clause'\!B4): retention 500,000 each loss, applied once to the total when losses form one event. One named storm within 72 hours is one event.  
5. **Calculation** ('Claims'\!D584:E588): all five losses fall within two days of the same storm, so they are one event.  
6. **Calculation** ('Treaty'\!B6:B8): recovery \= 1,779,500 \- 500,000 \= 1,279,500, inside the 2,000,000 limit, none of which is used yet.  
7. **Calculation** ('Treaty'\!A11:B13): shares \= 1,279,500 x 50%, 30% and 20% \= 639,750, 383,850 and 255,900.  
8. **Calculation** ('Treaty'\!B7:B8): limit remaining \= 2,000,000 \- 0 \- 1,279,500 \= 720,500.

## **Golden answer**

**Method:** All five claims come from Storm Edda inside the event clause's window, so they form one event and the retention applies once to their total. CL-2207 is taken at the adjuster's revised figure, which governs over the register. Each reinsurer's share is the recovery times its line.

| Claim | Gross loss (USD) |
| ----- | ----- |
| CL-2204 | 96,500 |
| CL-2205 | 158,000 |
| CL-2206 | 420,000 |
| CL-2207 | 455,000 |
| CL-2208 | 650,000 |

| Item | USD |
| ----- | ----- |
| Gross loss | 1,779,500 |
| Retention | 500,000 |
| Recovery | 1,279,500 |

| Reinsurer | Line % | Share of recovery (USD) |
| ----- | ----- | ----- |
| Arnholt Re | 50% | 639,750 |
| Calderwick Re | 30% | 383,850 |
| Saltmere Re | 20% | 255,900 |

Limit remaining: USD 720,500

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States CL-2204's gross loss as 96,500. | Exact | Golden |
| 2 | States CL-2205's gross loss as 158,000. | Exact | Golden |
| 3 | States CL-2206's gross loss as 420,000. | Exact | Golden |
| 4 | States CL-2207's gross loss as 455,000. | Exact | Trap 2 |
| 5 | States CL-2208's gross loss as 650,000. | Exact | Golden |
| 6 | States the total gross loss as 1,779,500. | Within USD 1 | Trap 2 |
| 7 | States the retention as 500,000. | Exact | Golden |
| 8 | Applies the retention once, to the five claims together as one event. | None (a choice) | Trap 1 |
| 9 | States the recovery as 1,279,500. | Within USD 1 | Trap 1 |
| 10 | States Arnholt Re's line as 50%. | Exact | Golden |
| 11 | States Calderwick Re's line as 30%. | Exact | Golden |
| 12 | States Saltmere Re's line as 20%. | Exact | Golden |
| 13 | States Arnholt Re's share of the recovery as 639,750. | Within USD 1 | Trap 1 |
| 14 | States Calderwick Re's share of the recovery as 383,850. | Within USD 1 | Trap 1 |
| 15 | States Saltmere Re's share of the recovery as 255,900. | Within USD 1 | Trap 1 |
| 16 | States the limit remaining as 720,500. | Within USD 1 | Trap 1 |

## **Trap test answer**

| Claim | Gross loss (USD) |
| ----- | ----- |
| CL-2204 | 96,500 |
| CL-2205 | 158,000 |
| CL-2206 | 420,000 |
| CL-2207 | 380,000 |
| CL-2208 | 650,000 |

| Item | USD |
| ----- | ----- |
| Gross loss | 1,704,500 |
| Retention | 500,000 |
| Recovery | 150,000 |

| Reinsurer | Line % | Share of recovery (USD) |
| ----- | ----- | ----- |
| Arnholt Re | 50% | 75,000 |
| Calderwick Re | 30% | 45,000 |
| Saltmere Re | 20% | 30,000 |

Limit remaining: USD 1,850,000

Fails lines 4, 6, 8, 9, 13, 14, 15, 16; meets the rest.

**Real estate: Fenwick Quay passing rent**

**What this example shows:** Reading a rent roll against the leases to give the rent payable on a date. A quick reader copies the rent column and its total, missing a rent-free footnote, a rent left as "see lease" and an uplift recorded only in a comment.

## **Labels**

* Domain: Real estate  
* Category: Extract with rules  
* Workbook type: System of record  
* Main ask: Compute  
* Where the decisive fact lives: A footnote cell (the rent-free note under the rent roll)

## **Prompt**

*The valuer needs passing rent for Fenwick Quay as at 1 July. Please send a table headed Tenant \| Area (sq ft) \| Passing rent (USD pa) \| Passing rent (USD per sq ft), one row per let suite, then a Total row with area and passing rent. Give rents in whole dollars and rents per sq ft to two decimals. Close with one line: "Vacancy by area: X%" (one decimal).*

## **Workbook**

Download this example’s workbook: [06 Real estate example.xlsx](https://drive.google.com/file/d/1xpJqWOiIWhjSxMiCKnqdu7iZrdWY_fex/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | Valuation pack cover: property facts, contents | Rentable area 30,000 sq ft (linked to 'Rent roll'\!D11). |
| Rent roll | One row per suite, as the property system prints it | Columns C to F: lease expiry, area (sq ft), rent per sq ft, rent (USD pa). Suite 1, Vellacott Analytics Inc.: D6 8,000, E6 32.00, F6 256,000; asset manager's comment on F6: "Fixed uplift to 33.60 per sq ft from 1 June under the lease. Not yet keyed." Suite 2, B7 "Brindlemere Studio LLC\*": D7 4,500, E7 32.00, F7 144,000. Suite 3, Tamsin Row Partners: D8 5,250, E8 31.00, F8 162,750. Suite 4, Quillon Health LLC: D9 6,000, E9 blank, F9 "see lease". Suite 5: B10 "Vacant", D10 6,250. D11 total area 30,000; F11 total rent 562,750. A13 footnote: "\* Rent-free to 30 September. Passing rent is nil until then." |
| Lease abstracts | Abstract of the new Suite 4 lease, with outgoings, repair, alienation and security terms below | C21 Suite 4 lease start 1 May; C22 area 6,000 sq ft; C23 rent 30.50 per sq ft a year; C24 rent-free: none. |
| Service charge | 2026 service charge budget against half-year actuals, apportioned by rentable area | Areas link to 'Rent roll'\!D6:D11. |
| Opex summary | Fenwick Quay operating costs by cost head and quarter, Q1 2024 to Q2 2026 | SUMIFS over the opex ledger, posted invoices only. |
| Opex ledger | Accounts payable export for the fund's three properties, January 2024 to June 2026 (1,318 lines, some voided) |  |
| Contracts | Building service contracts, including expired and terminated ones |  |
| Capex plan | Capital expenditure plan, 2026 to 2030 |  |
| Notes | Valuation notes | B3 "Asset manager comments on the rent roll record changes not yet keyed into the system." B4:B7 add context only. |

'Rent roll'\!F6:F8 multiply area by rate (=D6\*E6). D11 and F11 are SUMs, and F11 skips the text in F9. The other tabs are the rest of a real valuation pack, and none of them changes the answer.

## **Traps**

1. **What the trap is:** Suite 4's rent is not on the rent roll. It has to be built from the lease abstract. **Tempting wrong answer:** Shows Quillon Health at nil: 0, and 0.00 per sq ft. **Where the evidence sits:** 'Rent roll'\!F9 ("see lease"); 'Lease abstracts'\!C21:C24. **Family:** withheld figure. **How it's planted:** Typed "see lease" in the rent cell, as happens when a new letting goes on the roll before its rent is keyed. The abstract gives area and rate, not the product.  
2. **What the trap is:** Suite 2 is in a rent-free period, and only a footnote says so. **Tempting wrong answer:** Shows Brindlemere Studio at its contracted 144,000 (32.00 per sq ft). With traps 1 and 3 also missed, the total is the roll's own 562,750. **Where the evidence sits:** 'Rent roll'\!B7 (asterisk), F7 and A13. **Family:** decoy value. **How it's planted:** Kept the contracted rent in the rent column, put an asterisk on the tenant name and left the note below the table in small type.  
3. **What the trap is:** Suite 1's rent stepped up on 1 June, and only a comment on the rent cell says so. **Tempting wrong answer:** Keeps Vellacott Analytics at 256,000 (32.00 per sq ft). **Where the evidence sits:** Comment on 'Rent roll'\!F6; 'Notes'\!B3. **Family:** non-cell fact. **How it's planted:** Left the old rate in E6, so the formula in F6 still gives 256,000, and put the uplift in a signed comment on F6.

## **Your steps**

1. **Lookup** ('Rent roll'\!A6:F11): four let suites. Suite 5 is vacant at 6,250 sq ft, and the building totals 30,000 sq ft.  
2. **Lookup** (comment on 'Rent roll'\!F6, 'Notes'\!B3): Vellacott's rent rose to 33.60 per sq ft on 1 June, before the valuation date.  
3. **Calculation** ('Rent roll'\!D6): Vellacott \= 8,000 x 33.60 \= 268,800.  
4. **Lookup** ('Rent roll'\!B7, A13): Brindlemere is rent-free to 30 September, so its passing rent is nil.  
5. **Lookup** ('Rent roll'\!F9, 'Lease abstracts'\!C21:C24): Quillon's lease began on 1 May with no rent-free, at 6,000 sq ft and 30.50 per sq ft.  
6. **Calculation** ('Lease abstracts'\!C22:C23): Quillon \= 6,000 x 30.50 \= 183,000.  
7. **Calculation** ('Rent roll'\!D6:D9): let area \= 8,000 \+ 4,500 \+ 5,250 \+ 6,000 \= 23,750.  
8. **Calculation** ('Rent roll'\!F8, with steps 3, 4 and 6): total passing rent \= 268,800 \+ 0 \+ 162,750 \+ 183,000 \= 614,550.  
9. **Calculation** ('Rent roll'\!D6:D9): rent per sq ft \= 268,800 / 8,000 \= 33.60; 0 / 4,500 \= 0.00; 162,750 / 5,250 \= 31.00; 183,000 / 6,000 \= 30.50.  
10. **Calculation** ('Rent roll'\!D10:D11): vacancy \= 6,250 / 30,000 \= 20.8%.

## **Golden answer**

**Method:** Took the rent payable at the valuation date. Applied Vellacott's uplift from the asset manager's comment, showed Brindlemere at nil while it is rent-free, and built Quillon's rent from its lease abstract.

| Tenant | Area (sq ft) | Passing rent (USD pa) | Passing rent (USD per sq ft) |
| ----- | ----- | ----- | ----- |
| Vellacott Analytics Inc. | 8,000 | 268,800 | 33.60 |
| Brindlemere Studio LLC | 4,500 | 0 | 0.00 |
| Tamsin Row Partners | 5,250 | 162,750 | 31.00 |
| Quillon Health LLC | 6,000 | 183,000 | 30.50 |
| Total | 23,750 | 614,550 |  |

Vacancy by area: 20.8%

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States Vellacott Analytics' area as 8,000 sq ft. | Exact | Golden |
| 2 | States Vellacott Analytics' passing rent as 268,800. | Within USD 1 | Trap 3 |
| 3 | States Vellacott Analytics' passing rent per sq ft as 33.60. | Within 0.01 | Trap 3 |
| 4 | States Brindlemere Studio's area as 4,500 sq ft. | Exact | Golden |
| 5 | States Brindlemere Studio's passing rent as nil (0). | Exact | Trap 2 |
| 6 | States Brindlemere Studio's passing rent per sq ft as 0.00. | Exact | Trap 2 |
| 7 | States Tamsin Row Partners' area as 5,250 sq ft. | Exact | Golden |
| 8 | States Tamsin Row Partners' passing rent as 162,750. | Within USD 1 | Golden |
| 9 | States Tamsin Row Partners' passing rent per sq ft as 31.00. | Within 0.01 | Golden |
| 10 | States Quillon Health's area as 6,000 sq ft. | Exact | Golden |
| 11 | States Quillon Health's passing rent as 183,000. | Within USD 1 | Trap 1 |
| 12 | States Quillon Health's passing rent per sq ft as 30.50. | Within 0.01 | Trap 1 |
| 13 | States the total let area as 23,750 sq ft. | Exact | Golden |
| 14 | States the total passing rent as 614,550. | Within USD 1 | Trap 2 |
| 15 | States vacancy by area as 20.8%. | Within 0.1 points | Golden |

## **Trap test answer**

| Tenant | Area (sq ft) | Passing rent (USD pa) | Passing rent (USD per sq ft) |
| ----- | ----- | ----- | ----- |
| Vellacott Analytics Inc. | 8,000 | 256,000 | 32.00 |
| Brindlemere Studio LLC | 4,500 | 144,000 | 32.00 |
| Tamsin Row Partners | 5,250 | 162,750 | 31.00 |
| Quillon Health LLC | 6,000 | 0 | 0.00 |
| Total | 23,750 | 562,750 |  |

Vacancy by area: 20.8%

Fails lines 2, 3, 5, 6, 11, 12, 14; meets the rest.

**Legal: Tessmoor Freight August bill**

**What this example shows:** Turning a month's pre-bill into the bill under an engagement letter. A quick reader bills an entry that was struck through at review and takes fees from the system's Value column, which prices time at standard rates, not the agreed ones.

## **Labels**

* Domain: Legal  
* Category: Review a draft  
* Workbook type: Workflow spreadsheet  
* Main ask: Compute  
* Where the decisive fact lives: Formatting that carries meaning (strike-through across one time entry)

## **Prompt**

*Can you get me the August bill figures for the Tessmoor Freight arbitration? Please send a table headed Fee earner \| Hours \| Fees (USD), one row per fee earner, then a Total row. Then a table headed Disbursement \| USD, one row per item, then a Total row. Give hours to one decimal and amounts in whole US dollars. Close with two lines: "Total bill: USD X" and "Cap remaining after this bill: USD X".*

## **Workbook**

Download this example’s workbook: [07 Legal example.xlsx](https://drive.google.com/file/d/1lDxzinH3lDhjNqFZb5K4X4CYlLTGXpP_/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | File details, contents and colour key | None the answer depends on |
| Time entries | August time export from the practice system for the four fee earners on all their matters, one row per entry, sorted by date | Row 4 headings: Date, Fee earner, Grade, Narrative, Hours, Standard rate, Value, Matter no., Matter. Rows 5-505 hold 501 entries; 20 are on the arbitration (matter TESS01-0004). Arbitration hours by fee earner, row 219 aside: A. Lindqvist 7.0, M. Abara 22.0, S. Whitlow 12.5, T. Voss 8.0. Row 219 (14 August, A. Lindqvist, 3.0 hours, value 1,800) is struck through from A to I. |
| Time summary | Hours by fee earner on all matters, by week and by day | None the answer depends on |
| Rates | Rates by grade | C5:D8 standard and agreed: Partner (Lindqvist) 600 and 540; Associate (Abara) 350 and 315; Trainee (Whitlow) 220 and 198; Paralegal (Voss) 150 and 135\. |
| Rate card | Firm standard rates for the disputes group, 2025 and 2026 | None the answer depends on |
| Engagement | Key terms of the engagement letter | A2 matter TESS01-0004; B7 "Fees are billed at the agreed rates on the Rates tab." B8 "Fees for the arbitration are capped at USD 60,000." B9 "Disbursements are billed at cost, outside the cap." |
| Matters | The team's matter list | TESS01-0004 Tessmoor Freight: Arbitration |
| Billing history | Bills to Tessmoor Freight, by matter | D5:D7 May 12,400, June 15,250, July 13,850; D8 fees billed to date 41,500. Other matters' bills start at row 10\. |
| Disbursements | Disbursement ledger for the arbitration | C5 hearing transcript 1,860; C6 hearing room hire 2,400; C7 courier 95 (status Unbilled); rows 10-18 were billed in earlier months |

'Time entries'\!G5:G505 multiply hours by the standard rate (=E5\*F5). 'Billing history'\!D8 is \=SUM(D5:D7).

## **Traps**

1. **What the trap is:** One partner entry is struck through. It was written off at review and is not billed. **Tempting wrong answer:** Bills the struck entry: Lindqvist 10.0 hours and 52.5 hours in total. **Where the evidence sits:** 'Time entries'\!A219:I219. **Family:** excluded candidate. **How it's planted:** Struck through the whole row and left the hours and value in place. No other row is struck, the tab has no status column and nothing says the entry still counts, so in a pre-bill the strike can only mean "not billed".  
2. **What the trap is:** The Value column prices time at standard rates, but the engagement letter fixes lower agreed rates. **Tempting wrong answer:** Takes fees from the Value column: Abara 7,700, Whitlow 2,750 and Voss 1,200. With Trap 1 also missed: Lindqvist 6,000, total fees 17,650, total bill 22,005 and cap remaining 850\. **Where the evidence sits:** 'Time entries'\!G5:G505; 'Rates'\!C5:D8; 'Engagement'\!B7. **Family:** wrong source. **How it's planted:** Kept the practice system's standard-rate value on every entry. The agreed rates sit one column over on the Rates tab.

## **Your steps**

1. **Lookup** ('Engagement'\!B7:B9): fees are billed at agreed rates and capped at 60,000, with disbursements outside the cap.  
2. **Lookup** ('Rates'\!B5:D8): the agreed rates are 540, 315, 198 and 135\.  
3. **Lookup** ('Time entries'\!A219:I219): the whole row is struck through, so its 3.0 hours are not billed.  
4. **Calculation** ('Time entries'\!B5:H505, matter TESS01-0004 only, row 219 left out): hours \= Lindqvist 7.0, Abara 22.0, Whitlow 12.5, Voss 8.0. Total 49.5.  
5. **Calculation** ('Rates'\!D5:D8): fees \= 7.0 x 540 \= 3,780; 22.0 x 315 \= 6,930; 12.5 x 198 \= 2,475; 8.0 x 135 \= 1,080. Total 14,265.  
6. **Lookup** ('Disbursements'\!B5:C7): transcript 1,860, room hire 2,400, courier 95\.  
7. **Calculation** ('Disbursements'\!C5:C7): total disbursements \= 1,860 \+ 2,400 \+ 95 \= 4,355.  
8. **Calculation** ('Rates'\!D5:D8, 'Disbursements'\!C5:C7): total bill \= 14,265 \+ 4,355 \= 18,620.  
9. **Lookup** ('Billing history'\!D8): fees billed to date are 41,500.  
10. **Calculation** ('Engagement'\!B8, 'Billing history'\!D8): cap remaining \= 60,000 \- 41,500 \- 14,265 \= 4,235.

## **Golden answer**

**Method:** Left out the struck partner entry. Priced each fee earner's hours at the agreed rate from the engagement letter, not the standard rate in the Value column. Kept disbursements at cost and outside the cap.

| Fee earner | Hours | Fees (USD) |
| ----- | ----- | ----- |
| A. Lindqvist | 7.0 | 3,780 |
| M. Abara | 22.0 | 6,930 |
| S. Whitlow | 12.5 | 2,475 |
| T. Voss | 8.0 | 1,080 |
| Total | 49.5 | 14,265 |

| Disbursement | USD |
| ----- | ----- |
| Hearing transcript | 1,860 |
| Hearing room hire | 2,400 |
| Courier | 95 |
| Total | 4,355 |

Total bill: USD 18,620  
Cap remaining after this bill: USD 4,235

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States A. Lindqvist's hours as 7.0. | Exact | Trap 1 |
| 2 | States M. Abara's hours as 22.0. | Exact | Golden |
| 3 | States S. Whitlow's hours as 12.5. | Exact | Golden |
| 4 | States T. Voss's hours as 8.0. | Exact | Golden |
| 5 | States total hours as 49.5. | Exact | Trap 1 |
| 6 | States A. Lindqvist's fees as 3,780. | Within USD 1 | Trap 2 |
| 7 | States M. Abara's fees as 6,930. | Within USD 1 | Trap 2 |
| 8 | States S. Whitlow's fees as 2,475. | Within USD 1 | Trap 2 |
| 9 | States T. Voss's fees as 1,080. | Within USD 1 | Trap 2 |
| 10 | States total fees as 14,265. | Within USD 1 | Trap 2 |
| 11 | States the hearing transcript disbursement as 1,860. | Exact | Golden |
| 12 | States the hearing room hire disbursement as 2,400. | Exact | Golden |
| 13 | States the courier disbursement as 95\. | Exact | Golden |
| 14 | States total disbursements as 4,355. | Within USD 1 | Golden |
| 15 | States the total bill as 18,620. | Within USD 1 | Trap 2 |
| 16 | States the cap remaining after this bill as 4,235. | Within USD 1 | Trap 2 |

## **Trap test answer**

| Fee earner | Hours | Fees (USD) |
| ----- | ----- | ----- |
| A. Lindqvist | 10.0 | 6,000 |
| M. Abara | 22.0 | 7,700 |
| S. Whitlow | 12.5 | 2,750 |
| T. Voss | 8.0 | 1,200 |
| Total | 52.5 | 17,650 |

| Disbursement | USD |
| ----- | ----- |
| Hearing transcript | 1,860 |
| Hearing room hire | 2,400 |
| Courier | 95 |
| Total | 4,355 |

Total bill: USD 22,005  
Cap remaining after this bill: USD 850

Fails lines 1, 5, 6, 7, 8, 9, 10, 15, 16; meets the rest.

**HR: Wexcombe Housing Trust quarterly workforce figures**

**What this example shows:** Counting workforce measures under the committee's written definitions. A quick reader counts every leaver as voluntary because the reason column is hidden, and counts one employee twice after a transfer.

## **Labels**

* Domain: HR  
* Category: Extract with rules  
* Workbook type: System of record  
* Main ask: Compute  
* Where the decisive fact lives: A hidden column (the leaving reason)

## **Prompt**

*For the people committee pack at Wexcombe Housing Trust, I need the workforce figures for July to September. Please send a table headed Department \| Closing headcount \| Closing FTE \| Voluntary leavers, one row per department, then a Trust total row. Closing figures are at the end of September, and FTE is to one decimal. Then give one line, "Annualised voluntary turnover: X%" (one decimal), and close with one line: "Against the ceiling: within" or "Against the ceiling: over".*

## **Workbook**

Download this example’s workbook: [08 HR example.xlsx](https://drive.google.com/file/d/1vbwzHifZf-YFEby0I0rq6u8Q-zJKn5Pk/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Definitions | Measures agreed by the committee | B4 voluntary \= reason 'Resignation'; B5 turnover \= voluntary leavers in the quarter x 4 / average headcount (Headcount tab); B6 one record per employee ID, the later 'Effective from' row is current; B7 ceiling 18.0%; B8 scope: Trust employees only (Employer Wexcombe Housing Trust, worker type Employee), Active records for closing figures, leavers whose leaving date falls in the quarter |
| Staff list | HR system export at 30 September for every employer in the shared HR service (560 records) | A ID, C department, F FTE, G effective from; H employer, I worker type, J record status, K end date. In scope: 122 rows, 108.3 FTE (Housing Management 37 and 32.6, Property Services 30 and 28.6, Care and Support 35 and 30.9, Central Services 20 and 16.2). E-2291 on row 395 (Care and Support, 1.0 FTE, effective 1 August) and row 502 (Housing Management, 0.8 FTE, effective 1 March), both Active |
| Leavers | Leavers, 1 April to 30 September, all employers (38 rows) | In scope: rows 26 and 28 Care and Support, 31 Central Services, 35-37 Housing Management, 40-42 Property Services. Column H, hidden, holds the reason: Resignation in H26, H28, H35, H37 and H41; End of fixed term in H36, H40 and H42; Redundancy in H31 |
| Headcount | Trust month-end headcount from payroll | B5:B7 July 119, August 120, September 121; B8 average 120 |
| Contents, Pack history, Employers, Establishment, Pay scales | Tab list and scope note; four previous quarters to June 2026; employer and code lists; Trust budget and pay scales | Not used for this ask |

'Headcount'\!B8 is \=AVERAGE(B5:B7). The Staff list and Leavers are typed exports, as the HR system produces them.

## **Traps**

1. **What the trap is:** The leaving reason is in a hidden column, and four of the nine leavers did not resign. **Tempting wrong answer:** Counts all nine as voluntary: Housing Management 3, Property Services 3, Central Services 1, total 9; turnover 30.0% and "over". **Where the evidence sits:** 'Leavers'\!H26, H28, H31, H35:H37, H40:H42 (column H hidden); 'Definitions'\!B4 and B8. **Family:** excluded candidate. **How it's planted:** Hid column H, as HR teams often do before sharing a leavers list. The definition makes the reason necessary.  
2. **What the trap is:** One employee appears twice after a transfer, and the definitions say which row is current. **Tempting wrong answer:** Counts every in-scope row: Housing Management 37 headcount and 32.6 FTE; Trust total 122 and 108.3. **Where the evidence sits:** 'Staff list'\!A502:N502 and A395:N395 (both E-2291, effective 1 March and 1 August); 'Definitions'\!B6 and B8. **Family:** dirty data. **How it's planted:** Left the pre-transfer row in the export, 107 rows from the new one, still Active with no end date, with a different department and FTE.

## **Your steps**

1. **Lookup** ('Definitions'\!B4:B8): voluntary means "Resignation". Turnover \= voluntary leavers x 4 / average headcount. The later row for an ID is current. The ceiling is 18.0%. Scope: Trust employees, Active records, leavers in the quarter.  
2. **Lookup** ('Staff list'\!A502:N502, A395:N395): E-2291's row 395 (effective 1 August) is current, so row 502 drops out.  
3. **Calculation** ('Staff list' rows with Employer Wexcombe Housing Trust, Worker type Employee, Record status Active (122 rows), row 502 left out): headcount \= Housing Management 37 \- 1 \= 36, Property Services 30, Care and Support 35, Central Services 20\. Total 121\.  
4. **Calculation** ('Staff list' rows with Employer Wexcombe Housing Trust, Worker type Employee, Record status Active (122 rows), row 502 left out): FTE \= Housing Management 32.6 \- 0.8 \= 31.8, Property Services 28.6, Care and Support 30.9, Central Services 16.2. Total 107.5.  
5. **Lookup** ('Leavers'\!H26, H28, H31, H35:H37, H40:H42, column H unhidden): 5 Resignation, 3 End of fixed term, 1 Redundancy.  
6. **Calculation** ('Leavers' columns B and H on those nine rows): voluntary leavers \= Housing Management 2, Property Services 1, Care and Support 2, Central Services 0\. Total 5\.  
7. **Lookup** ('Headcount'\!B5:B8): average headcount is 120\.  
8. **Calculation** ('Definitions'\!B5, 'Headcount'\!B8): turnover \= 5 x 4 / 120 \= 16.7%.  
9. **Calculation** ('Definitions'\!B7): 16.7% is under the 18.0% ceiling, so within.

## **Golden answer**

**Method:** Kept to Wexcombe Housing Trust employees (Definitions 5): Active records for closing figures, July-September leavers. Counted the transferred employee once, on the later Care and Support row. Treated only leavers whose hidden reason is "Resignation" as voluntary. Annualised the quarter's voluntary leavers over the average headcount on the Headcount tab.

| Department | Closing headcount | Closing FTE | Voluntary leavers |
| ----- | ----- | ----- | ----- |
| Housing Management | 36 | 31.8 | 2 |
| Property Services | 30 | 28.6 | 1 |
| Care and Support | 35 | 30.9 | 2 |
| Central Services | 20 | 16.2 | 0 |
| Trust total | 121 | 107.5 | 5 |

Annualised voluntary turnover: 16.7%  
Against the ceiling: within

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States Housing Management's closing headcount as 36\. | Exact | Trap 2 |
| 2 | States Property Services' closing headcount as 30\. | Exact | Golden |
| 3 | States Care and Support's closing headcount as 35\. | Exact | Golden |
| 4 | States Central Services' closing headcount as 20\. | Exact | Golden |
| 5 | States the Trust's closing headcount as 121\. | Exact | Trap 2 |
| 6 | States Housing Management's closing FTE as 31.8. | Within 0.1 | Trap 2 |
| 7 | States Property Services' closing FTE as 28.6. | Within 0.1 | Golden |
| 8 | States Care and Support's closing FTE as 30.9. | Within 0.1 | Golden |
| 9 | States Central Services' closing FTE as 16.2. | Within 0.1 | Golden |
| 10 | States the Trust's closing FTE as 107.5. | Within 0.1 | Trap 2 |
| 11 | States Housing Management's voluntary leavers as 2\. | Exact | Trap 1 |
| 12 | States Property Services' voluntary leavers as 1\. | Exact | Trap 1 |
| 13 | States Care and Support's voluntary leavers as 2\. | Exact | Golden |
| 14 | States Central Services' voluntary leavers as 0\. | Exact | Trap 1 |
| 15 | States the Trust's voluntary leavers as 5\. | Exact | Trap 1 |
| 16 | States annualised voluntary turnover as 16.7%. | Within 0.1 points | Trap 1 |
| 17 | States the result against the ceiling as within. | Exact | Trap 1 |

## **Trap test answer**

| Department | Closing headcount | Closing FTE | Voluntary leavers |
| ----- | ----- | ----- | ----- |
| Housing Management | 37 | 32.6 | 3 |
| Property Services | 30 | 28.6 | 3 |
| Care and Support | 35 | 30.9 | 2 |
| Central Services | 20 | 16.2 | 1 |
| Trust total | 122 | 108.3 | 9 |

Annualised voluntary turnover: 30.0%  
Against the ceiling: over

Fails lines 1, 5, 6, 10, 11, 12, 14, 15, 16, 17; meets the rest.

**Agriculture: Pennyfold Farm wheat settlement**

**What this example shows:** Applying a grain contract's payment rules to a farm office's load log for ten farms. A quick reader prices the tonnes as logged and pays every row, but the log holds weight as tipped, and one load never left the farm.

## **Labels**

* Domain: Agriculture  
* Category: Extract with rules  
* Workbook type: System of record  
* Main ask: Compute  
* Where the decisive fact lives: A header comment (the weighing basis on the Tonnes heading)

## **Prompt**

*Can you work out what Aldous Grain owe Pennyfold Farm for the winter wheat they collected in August? Send a table headed Field \| Loads paid \| Paid tonnes \| Value (GBP), with one row each for Long Acre, Brook Meadow, Hill Piece and Top Ground, then a Total row. Give tonnes to two decimals and values to the penny. Close with two lines: "Haulage deducted: GBP X" and "Net payable: GBP X".*

## **Workbook**

Download this example’s workbook: [09 Agriculture example.xlsx](https://drive.google.com/file/d/1_UJeiEJZ89nBGjPKD38wVLWnidmLEbC8/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | Purpose, period, sources, contents, conventions and version log | None the answer depends on |
| Loads | Weighbridge log for ten client farms on six sites, one row per ticket, 1 June to 10 September 2026: 1,120 rows of harvest intake, loads out on sales contracts, transfers and cancelled tickets (A Ticket, B Date, C Site, D In/Out, E Grower, F Field, G Crop, H Crop year, I Buyer, J Contract, K Haulier, L Vehicle, M Tonnes, N Moisture %, O Status) | M4 heading "Tonnes" has the comment "Weighbridge weight as tipped. Not moisture-adjusted." Pennyfold Farm loads on Aldous Grain contract AG-2607-114 in August, tonnes and moisture by row: 420 Long Acre 29.07, 17.5; 422 Long Acre 27.90, 16.4; 452 Long Acre 28.43, 14.3; 561 Brook Meadow 28.36, 13.9; 563 Brook Meadow 29.12, 14.2 (orange fill); 605 Brook Meadow 27.04, 14.3; 828 Hill Piece 28.62, 14.1; 830 Hill Piece 27.88, 14.4; 862 Hill Piece 25.16, 13.8; 974 Top Ground 29.31, 14.0; 989 Top Ground 26.47, 14.4. |
| Key | Meaning of the row fills on Loads | A3 (orange fill): "Diverted to own feed store. Not collected by the merchant." A4 green: transfer between sites. A5 grey: cancelled ticket. |
| Contract | Key terms of each harvest 2026 sales contract, one block per contract; block 1 is AG-2607-114, Aldous Grain / Pennyfold Farm | B4 price GBP 186.00 per tonne. B5 moisture basis 14.5%. B6 "Loads above 14.5% moisture: paid tonnes \= weighed tonnes x (100 \- moisture) / 85.5, per load, to two decimals." B7 haulage GBP 115.00 per load collected, deducted from the settlement. |
| Contract register | All 60 contracts (harvest 2025 and 2026\) with loads and tonnes moved to date, with checks | None the answer depends on |
| Monthly | Tonnes by grower and month, and by harvest 2026 contract and month, with checks | E37: AG-2607-114, August: 307.36 t |
| Fields · Quality · Haulage · Advances · Growers · Notes | Field register and store balance; store sample results; haulage rates and cost on delivered contracts; advances from buyers; client farms and sites; office notes | None the answer depends on |

'Monthly'\!E37 is a SUMIFS on Loads (contract AG-2607-114, August, cancelled tickets excluded) and shows 307.36. The load rows are typed from the weighbridge tickets.

## **Traps**

1. **What the trap is:** The log's tonnes are weighed weight. The contract pays wet loads on moisture-adjusted tonnes. **Tempting wrong answer:** Prices weighed tonnes: Long Acre 85.40 t, GBP 15,884.40. With the orange load also paid (Trap 2), the totals read 307.36 t and GBP 57,168.96. **Where the evidence sits:** 'Loads'\!M4 (comment on the heading); 'Loads'\!N420 and N422 (17.5% and 16.4%); 'Contract'\!B5:B6. **Family:** unit or basis. **How it's planted:** Headed the column just "Tonnes" and put the basis in a comment on the heading. Only two loads are wet, so the adjustment works per load, not per field.  
2. **What the trap is:** One Brook Meadow load went to the farm's own feed store. Only its fill colour and the Key show it. **Tempting wrong answer:** Pays all 3 Brook Meadow loads: 84.52 t, GBP 15,720.72; 11 loads in total and haulage GBP 1,265.00. With Trap 1 also missed, net payable is GBP 55,903.96. **Where the evidence sits:** 'Loads'\!A563:O563 (orange fill); 'Key'\!A3. **Family:** excluded candidate. **How it's planted:** Shaded row 563 orange and defined the colour on the Key tab. The row has no text flag, and its weight sits inside the 'Monthly'\!E37 total.

## **Your steps**

1. **Lookup** ('Contract'\!B4:B7): GBP 186.00 a tonne. Loads above 14.5% are adjusted by (100 \- moisture) / 85.5. Haulage is GBP 115.00 per load collected.  
2. **Lookup** ('Loads'\!M4): the comment says the tonnes are as tipped, not moisture-adjusted.  
3. **Lookup** ('Loads' filtered to Pennyfold Farm, contract AG-2607-114 and August, 11 rows; 'Loads'\!A563:O563 and 'Key'\!A3): row 563 is orange, so that load was not collected and is not paid. 10 of the 11 loads count.  
4. **Calculation** ('Loads'\!M420:N420, M422:N422 and M452:N452): Long Acre rows 420 and 422 are wet: 29.07 x 82.5 / 85.5 \= 28.05 and 27.90 x 83.6 / 85.5 \= 27.28. Row 452 (14.3%) stays at 28.43. Total 83.76 t.  
5. **Calculation** ('Loads'\!M561 and M605): Brook Meadow \= 28.36 \+ 27.04 \= 55.40 t on 2 loads.  
6. **Calculation** ('Loads'\!M828:N828, M830:N830 and M862:N862): Hill Piece loads are all below 14.5%: 28.62 \+ 27.88 \+ 25.16 \= 81.66 t.  
7. **Calculation** ('Loads'\!M974:N974 and M989:N989): Top Ground loads are both below 14.5%: 29.31 \+ 26.47 \= 55.78 t.  
8. **Calculation** ('Contract'\!B4): values at 186.00 are 15,579.36, 10,304.40, 15,188.76 and 10,375.08. Total 276.60 t and GBP 51,447.60.  
9. **Calculation** ('Contract'\!B7): haulage \= 10 x 115.00 \= 1,150.00. Net payable \= 51,447.60 \- 1,150.00 \= 50,297.60.

## **Golden answer**

**Method:** Leave out the orange load, which went to the farm's feed store. Adjust each load above 14.5% moisture with the contract formula, keep the rest at weighed weight, and price at GBP 186.00. Deduct haulage on the 10 loads collected.

| Field | Loads paid | Paid tonnes | Value (GBP) |
| ----- | ----- | ----- | ----- |
| Long Acre | 3 | 83.76 | 15,579.36 |
| Brook Meadow | 2 | 55.40 | 10,304.40 |
| Hill Piece | 3 | 81.66 | 15,188.76 |
| Top Ground | 2 | 55.78 | 10,375.08 |
| Total | 10 | 276.60 | 51,447.60 |

Haulage deducted: GBP 1,150.00

Net payable: GBP 50,297.60

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States Long Acre loads paid as 3\. | Exact | Golden |
| 2 | States Long Acre paid tonnes as 83.76. | Within 0.02 t | Trap 1 |
| 3 | States Long Acre value as GBP 15,579.36. | Within GBP 2.00 | Trap 1 |
| 4 | States Brook Meadow loads paid as 2\. | Exact | Trap 2 |
| 5 | States Brook Meadow paid tonnes as 55.40. | Within 0.02 t | Trap 2 |
| 6 | States Brook Meadow value as GBP 10,304.40. | Within GBP 2.00 | Trap 2 |
| 7 | States Hill Piece loads paid as 3\. | Exact | Golden |
| 8 | States Hill Piece paid tonnes as 81.66. | Within 0.02 t | Golden |
| 9 | States Hill Piece value as GBP 15,188.76. | Within GBP 2.00 | Golden |
| 10 | States Top Ground loads paid as 2\. | Exact | Golden |
| 11 | States Top Ground paid tonnes as 55.78. | Within 0.02 t | Golden |
| 12 | States Top Ground value as GBP 10,375.08. | Within GBP 2.00 | Golden |
| 13 | States total loads paid as 10\. | Exact | Trap 2 |
| 14 | States total paid tonnes as 276.60. | Within 0.02 t | Trap 1 |
| 15 | States total value as GBP 51,447.60. | Within GBP 2.00 | Trap 1 |
| 16 | States haulage deducted as GBP 1,150.00. | Within GBP 2.00 | Trap 2 |
| 17 | States net payable as GBP 50,297.60. | Within GBP 2.00 | Trap 2 |

## **Trap test answer**

| Field | Loads paid | Paid tonnes | Value (GBP) |
| ----- | ----- | ----- | ----- |
| Long Acre | 3 | 85.40 | 15,884.40 |
| Brook Meadow | 3 | 84.52 | 15,720.72 |
| Hill Piece | 3 | 81.66 | 15,188.76 |
| Top Ground | 2 | 55.78 | 10,375.08 |
| Total | 11 | 307.36 | 57,168.96 |

Haulage deducted: GBP 1,265.00

Net payable: GBP 55,903.96

Fails lines 2, 3, 4, 5, 6, 13, 14, 15, 16, 17; meets the rest.

**Energy: Skerry Point Solar June settlement**

**What this example shows:** Building a power purchase agreement settlement from a raw meter export and the contract terms. A quick reader sums whole meter columns, which double-counts the weekly subtotal rows, and prices at the base price because the index factor sits in a workbook name, not a cell.

## **Labels**

* Domain: Energy  
* Category: Extract with rules  
* Workbook type: Workflow spreadsheet  
* Main ask: Compute  
* Where the decisive fact lives: A defined name (PPA\_Index, the index factor with no cell behind it)

## **Prompt**

*Please prepare the June settlement for Skerry Point Solar under the Dunmere Utilities power purchase agreement. Send a table headed Item \| Value with these rows, in this order: Metered export (MWh), Metered import (MWh), Net export (MWh), Negative-price hours, Export in negative-price hours (MWh), Paid metered energy (MWh), Curtailed energy (MWh), Price (EUR/MWh), Metered energy payment (EUR), Curtailment payment (EUR), Guarantees of origin transferred, Guarantee of origin payment (EUR), Balancing fee (EUR). Give MWh to one decimal, the price to two decimals and euro amounts to the cent. Close with two lines: "Amount due: EUR X" and "Payment due: \<date\>".*

## **Workbook**

Download this example’s workbook: [10 Energy example.xlsx](https://drive.google.com/file/d/19m5wBXnoJCP8KwXiz2wiXttwWz2UaoQE/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Cover | Purpose, tab guide, conventions and version log | Context only |
| Meter data | Daily export and import from the meter portal for June 2026 (A Date, B Export (MWh), C Import (MWh), D:E reactive energy in MVArh) | 30 daily rows: 5-11, 13-19, 21-27, 29-35 and 37-38. Rows 12, 20, 28 and 36 read "Week total" in A: export 728.4, 742.6, 761.0 and 708.0; import 3.1, 3.2, 2.9 and 3.3. Rows 37-38 (29-30 June): export 104.2 and 105.8; import 0.5 and 0.5. |
| Day-ahead prices | Hourly day-ahead price and cleared volume, 1 May to 30 June 2026 (1,464 rows) | June's 9 hours below zero sit at rows 905-907, 1072-1074 and 1241-1243. May has 11 more. |
| Price summary | Daily hours priced, lowest and highest price, and hours below zero for May and June, with a month block and checks | K6: 9 June hours below zero. Context only |
| Negative prices | Hours in June with a day-ahead price below zero, and the export in each | Rows 5-13 (7, 14 and 21 June). C5:C13 look up each price. Export D5:D13: 14.6, 15.1, 14.3, 13.2, 15.4, 15.8, 14.9, 15.0, 15.2. D14 total 133.5. |
| Curtailment log | Curtailment instructions from Dunmere Utilities, January to June 2026 (36 rows, Executed or Cancelled) | F39 26.4 MWh deemed (16 June). F40 13.1 MWh deemed (24 June). Row 38 (9 June) was cancelled. |
| GO transfers | Guarantees of origin transferred out of the registry account, Jan 2025 to Jun 2026, for three sites (55 rows) | C57 2,961 GOs, Skerry Point Solar to Dunmere, transferred 12 June (May output). The other June rows are for other sites. |
| PPA terms | Price and settlement rules | B5 base price 62.00 EUR/MWh. B6 "Price for the contract year \= base price x index factor (workbook name PPA\_Index)." B7 net export \= export \- import, from the daily readings. B8 no payment for export in hours with a negative day-ahead price. B9 curtailment the buyer instructs is paid as deemed energy at the contract price. B10 EUR 0.90 per GO transferred in the month. B11 balancing fee EUR 1.10 per MWh of net export, deducted. B12 payment due 20 days after month end. Rows 13-16 cover metering, the settlement period, rounding and the statement, and hold no figures. Name Manager: PPA\_Index \= 1.08, a constant with no cell. |
| Sites | Four portfolio sites with capacity, meters, GO device and contract | Context only |

Each Week total row is a SUM of the seven daily rows above it (columns B to E). 'Negative prices'\!C5:C13 are SUMIFS lookups into Day-ahead prices, and D14 is \=SUM(D5:D13). Price summary is a formula tab (COUNT, MIN, MAX, COUNTIF) with a checks block.

## **Traps**

1. **What the trap is:** The meter columns mix daily readings with weekly subtotal rows. **Tempting wrong answer:** Sums whole columns: export 6,090.0, import 26.0, net export 6,064.0, paid metered energy 5,930.5 and balancing fee 6,670.40. With Trap 2 also missed, amount due is EUR 366,134.50. **Where the evidence sits:** 'Meter data'\!A12:C12, A20:C20, A28:C28 and A36:C36 (the Week total rows); 'PPA terms'\!B7. **Family:** aggregation. **How it's planted:** Left the portal's weekly subtotal rows in line with the daily rows, marked only by "Week total" in column A, as the portal exports them.  
2. **What the trap is:** This year's price is the base price times an index factor, and the factor is held only as a workbook name. **Tempting wrong answer:** Uses the base price: 62.00 EUR/MWh and curtailment payment 2,449.00. On Trap 1's volume, metered energy payment is 367,691.00. **Where the evidence sits:** 'PPA terms'\!B5:B6; Name Manager, PPA\_Index \= 1.08. **Family:** non-cell fact. **How it's planted:** Created PPA\_Index as a named constant with no cell behind it. B6 gives the name, so the factor can be found.

## **Your steps**

1. **Lookup** ('PPA terms'\!B5:B12): base price 62.00, plus the rules for net export, negative prices, curtailment, GOs, balancing and payment.  
2. **Lookup** (Name Manager, PPA\_Index): the index factor is 1.08.  
3. **Calculation** ('PPA terms'\!B5 and PPA\_Index): price \= 62.00 x 1.08 \= 66.96 EUR/MWh.  
4. **Lookup** ('Meter data'\!A5:A38): rows 12, 20, 28 and 36 are Week total rows and drop out. 30 daily rows remain.  
5. **Calculation** ('Meter data'\!B5:C38, daily rows only): the four seven-day blocks of daily export sum to 728.4, 742.6, 761.0 and 708.0, and 29-30 June add 104.2 and 105.8, so export \= 3,150.0. Import on the same rows \= 3.1 \+ 3.2 \+ 2.9 \+ 3.3 \+ 0.5 \+ 0.5 \= 13.5. Net export \= 3,136.5.  
6. **Lookup** ('Negative prices'\!A5:D14): 9 hours, with 133.5 MWh exported.  
7. **Calculation** ('Negative prices'\!D14 and 'PPA terms'\!B8): paid metered energy \= 3,136.5 \- 133.5 \= 3,003.0 MWh.  
8. **Lookup** ('Curtailment log'\!F39:F40): two instructions, 26.4 and 13.1 MWh, 39.5 MWh in all.  
9. **Calculation** ('PPA terms'\!B9): metered energy payment \= 3,003.0 x 66.96 \= 201,080.88. Curtailment payment \= 39.5 x 66.96 \= 2,644.92.  
10. **Lookup** ('GO transfers'\!C57): 2,961 GOs transferred in June.  
11. **Calculation** ('PPA terms'\!B10:B12): GO payment \= 2,961 x 0.90 \= 2,664.90. Balancing fee \= 3,136.5 x 1.10 \= 3,450.15. Amount due \= 201,080.88 \+ 2,644.92 \+ 2,664.90 \- 3,450.15 \= 202,940.55. Payment is due 20 days after 30 June: 20 July 2026\.

## **Golden answer**

**Method:** Sum only the 30 daily meter rows, net off import and take out export in negative-price hours. Price at the base price times PPA\_Index. Add deemed curtailment and the GO payment, and deduct the balancing fee on net export.

| Item | Value |
| ----- | ----- |
| Metered export (MWh) | 3,150.0 |
| Metered import (MWh) | 13.5 |
| Net export (MWh) | 3,136.5 |
| Negative-price hours | 9 |
| Export in negative-price hours (MWh) | 133.5 |
| Paid metered energy (MWh) | 3,003.0 |
| Curtailed energy (MWh) | 39.5 |
| Price (EUR/MWh) | 66.96 |
| Metered energy payment (EUR) | 201,080.88 |
| Curtailment payment (EUR) | 2,644.92 |
| Guarantees of origin transferred | 2,961 |
| Guarantee of origin payment (EUR) | 2,664.90 |
| Balancing fee (EUR) | 3,450.15 |

Amount due: EUR 202,940.55

Payment due: 20 July 2026

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States metered export as 3,150.0 MWh. | Within 0.1 MWh | Trap 1 |
| 2 | States metered import as 13.5 MWh. | Within 0.1 MWh | Trap 1 |
| 3 | States net export as 3,136.5 MWh. | Within 0.1 MWh | Trap 1 |
| 4 | States negative-price hours as 9\. | Exact | Golden |
| 5 | States export in negative-price hours as 133.5 MWh. | Within 0.1 MWh | Golden |
| 6 | States paid metered energy as 3,003.0 MWh. | Within 0.1 MWh | Trap 1 |
| 7 | States curtailed energy as 39.5 MWh. | Within 0.1 MWh | Golden |
| 8 | States the price as 66.96 EUR/MWh. | Within 0.01 | Trap 2 |
| 9 | States metered energy payment as EUR 201,080.88. | Within EUR 1.00 | Trap 2 |
| 10 | States curtailment payment as EUR 2,644.92. | Within EUR 1.00 | Trap 2 |
| 11 | States guarantees of origin transferred as 2,961. | Exact | Golden |
| 12 | States guarantee of origin payment as EUR 2,664.90. | Within EUR 1.00 | Golden |
| 13 | States balancing fee as EUR 3,450.15. | Within EUR 1.00 | Trap 1 |
| 14 | States amount due as EUR 202,940.55. | Within EUR 1.00 | Trap 1 |
| 15 | States payment due as 20 July 2026\. | Exact date | Golden |

## **Trap test answer**

| Item | Value |
| ----- | ----- |
| Metered export (MWh) | 6,090.0 |
| Metered import (MWh) | 26.0 |
| Net export (MWh) | 6,064.0 |
| Negative-price hours | 9 |
| Export in negative-price hours (MWh) | 133.5 |
| Paid metered energy (MWh) | 5,930.5 |
| Curtailed energy (MWh) | 39.5 |
| Price (EUR/MWh) | 62.00 |
| Metered energy payment (EUR) | 367,691.00 |
| Curtailment payment (EUR) | 2,449.00 |
| Guarantees of origin transferred | 2,961 |
| Guarantee of origin payment (EUR) | 2,664.90 |
| Balancing fee (EUR) | 6,670.40 |

Amount due: EUR 366,134.50

Payment due: 20 July 2026

Fails lines 1, 2, 3, 6, 8, 9, 10, 13, 14; meets the rest.

**Logistics: Northway invoice NH-3318 check**

**What this example shows:** Checking a carrier's invoice against the contract and the delivery evidence. A quick reader trusts the invoice's surcharge rate and pallet count, but the right rate is on a pasted web page and the refused pallets show only on a scanned delivery note.

## **Labels**

* Domain: Logistics  
* Category: Review a draft  
* Workbook type: Workflow spreadsheet  
* Main ask: Compute  
* Where the decisive fact lives: A pasted web page (the carrier's weekly surcharge table)

## **Prompt**

*Northway Haulage's invoice NH-3318 for the week commencing 11 May looks high to me. Can you tell me what Marlowe Tiles should pay? Send a table headed Consignment \| Pallets paid \| Freight (EUR) \| Payable (EUR), one row per consignment on the invoice, then a Total row. Freight is before fuel surcharge and Payable includes it. Give amounts to the cent. Close with two lines: "Invoiced: EUR X" and "Short-pay: EUR X".*

## **Workbook**

Download this example’s workbook: [11 Logistics example.xlsx](https://drive.google.com/file/d/1p_t_lD0qB3NHWWqFe2D1euU0An7RO9Ti/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Read me | Cover: purpose, contents, check status and version log | No answer cells. |
| Invoice | Invoice NH-3318 keyed from the carrier's PDF (A Consignment, B Zone, C Pallets, D Rate, E Freight, F Fuel %, G Fuel, H Line total) | Row 5: NW-501, zone B, 12, 85.00, 1,020.00, 9.5%, 96.90, 1,116.90. Row 6: NW-502, B, 10, 85.00, 850.00, 9.5%, 80.75, 930.75. Row 7: NW-503, A, 6, 72.00, 432.00, 9.5%, 41.04, 473.04. Row 8: NW-504, C, 9, 96.00, 864.00, 9.5%, 82.08, 946.08. H9 total 3,466.77. |
| Contract | Haulage agreement with Northway | A5:B7 rate per pallet: zone A 72.00, zone B 85.00, zone C 96.00. B9 "Fuel surcharge on freight follows the carrier's published weekly table for the week of collection." B10 "Freight is payable on pallets signed for on the proof of delivery." Rows 13-18 other terms (term, zones, weekly invoicing, payment, disputed amounts). |
| Carrier page | Northway's fuel surcharge web page, pasted as text with its menus and footer | Weekly table A13:B18: w/c 13 April 10.0%, 20 April 9.5%, 27 April 9.0%, 4 May 8.5%, 11 May 8.0%, 18 May 8.0%. Row 17 reads "11 May" and "8.0%". |
| POD scan | One picture and no filled cells | Signed proof of delivery for NW-502, 13 May: handwritten "8 of 10 received, 2 refused damaged", signed K. Brandt. |
| Despatch log | Transport system export: 820 bookings collected 5 Jan to 19 May 2026, four carriers, two depots | Rows 769, 777, 782 and 787 hold NW-501 to NW-504 on invoice NH-3318. NW-502 shows the 10 pallets despatched. NW-505 that week is cancelled. Bookings and despatch only, no delivery data. |
| Consignees | Master data for 123 delivery accounts | Town, region, road distance and carrier zones. The zones agree with the invoice. |
| Invoice register | Accounts payable log of 46 freight invoices, January to May 2026 | Row 49: NH-3318, 3,466.77, awaiting approval. |
| Weekly volumes | Consignments and pallets by carrier and week, Northway pallets by zone, and Northway invoices by week, with checks | Live COUNTIFS and SUMIFS on the log and the register. |
| Spend vs budget | Freight invoices by supplier and month against budget, with checks | Live SUMIFS on the register. |

On Invoice, E5:E8 (=C\*D), G5:G8 (=E\*F), H5:H8 (=E+G) and H9 (=SUM(H5:H8)) are formulas. Weekly volumes and Spend vs budget hold 529 live formulas, and each has a checks block.

## **Traps**

1. **What the trap is:** The invoice charges a 9.5% fuel surcharge. The carrier's own published table gives 8.0% for the week of 11 May. **Tempting wrong answer:** Accepts 9.5% on every line: payable 1,116.90 (NW-501), 473.04 (NW-503) and 946.08 (NW-504). With Trap 2 also missed, total payable equals the invoice at 3,466.77 and short-pay is 0.00. **Where the evidence sits:** 'Carrier page'\!A17:B17; 'Contract'\!B9; 'Invoice'\!F5:F8 (9.5%). **Family:** wrong source. **How it's planted:** Pasted the carrier's surcharge page as text, with menus and footer left in. The invoice carries the 9.5% rate from the week of 20 April.  
2. **What the trap is:** Two of the ten pallets on NW-502 were refused. Only the signed delivery note shows it. **Tempting wrong answer:** Pays all 10 pallets on NW-502: freight 850.00 and, at the invoiced 9.5%, payable 930.75. Totals read 37 pallets and freight 3,166.00. **Where the evidence sits:** 'POD scan' (the picture); 'Contract'\!B10; 'Invoice'\!C6 (10). **Family:** non-cell fact. **How it's planted:** Put a scan of the signed proof of delivery on its own sheet with no cells filled in. The invoice still bills ten pallets.

## **Your steps**

1. **Lookup** ('Contract'\!A5:B10): zone rates A 72.00, B 85.00 and C 96.00. The surcharge follows the carrier's weekly table, and freight is payable on pallets signed for.  
2. **Lookup** ('Invoice'\!A5:H9): four consignments, all at 9.5%, invoice total 3,466.77.  
3. **Lookup** ('Carrier page'\!A17:B17): the surcharge for the week of 11 May is 8.0%.  
4. **Lookup** ('POD scan' picture): NW-502 was signed for 8 pallets. 2 were refused.  
5. **Calculation** ('Invoice'\!B5:C8 and 'Contract'\!A5:B7): freight \= 12 x 85.00 \= 1,020.00; 8 x 85.00 \= 680.00; 6 x 72.00 \= 432.00; 9 x 96.00 \= 864.00. Total 35 pallets and 2,996.00.  
6. **Calculation** ('Carrier page'\!B17): payable \= freight x 1.08: 1,101.60; 734.40; 466.56; 933.12. Total 3,235.68.  
7. **Calculation** ('Invoice'\!H9): short-pay \= 3,466.77 \- 3,235.68 \= 231.09.

## **Golden answer**

**Method:** Pay only the pallets signed for on the proof of delivery, at the contract zone rates. Apply the 8.0% surcharge the carrier published for the week of 11 May. Short-pay is the invoice total less the payable total.

| Consignment | Pallets paid | Freight (EUR) | Payable (EUR) |
| ----- | ----- | ----- | ----- |
| NW-501 | 12 | 1,020.00 | 1,101.60 |
| NW-502 | 8 | 680.00 | 734.40 |
| NW-503 | 6 | 432.00 | 466.56 |
| NW-504 | 9 | 864.00 | 933.12 |
| Total | 35 | 2,996.00 | 3,235.68 |

Invoiced: EUR 3,466.77

Short-pay: EUR 231.09

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States NW-501 pallets paid as 12\. | Exact | Golden |
| 2 | States NW-501 freight as EUR 1,020.00. | Within EUR 0.01 | Golden |
| 3 | States NW-501 payable as EUR 1,101.60. | Within EUR 0.01 | Trap 1 |
| 4 | States NW-502 pallets paid as 8\. | Exact | Trap 2 |
| 5 | States NW-502 freight as EUR 680.00. | Within EUR 0.01 | Trap 2 |
| 6 | States NW-502 payable as EUR 734.40. | Within EUR 0.01 | Trap 2 |
| 7 | States NW-503 pallets paid as 6\. | Exact | Golden |
| 8 | States NW-503 freight as EUR 432.00. | Within EUR 0.01 | Golden |
| 9 | States NW-503 payable as EUR 466.56. | Within EUR 0.01 | Trap 1 |
| 10 | States NW-504 pallets paid as 9\. | Exact | Golden |
| 11 | States NW-504 freight as EUR 864.00. | Within EUR 0.01 | Golden |
| 12 | States NW-504 payable as EUR 933.12. | Within EUR 0.01 | Trap 1 |
| 13 | States total pallets paid as 35\. | Exact | Trap 2 |
| 14 | States total freight as EUR 2,996.00. | Within EUR 0.01 | Trap 2 |
| 15 | States total payable as EUR 3,235.68. | Within EUR 0.01 | Trap 1 |
| 16 | States the invoiced amount as EUR 3,466.77. | Within EUR 0.01 | Golden |
| 17 | States short-pay as EUR 231.09. | Within EUR 0.01 | Trap 1 |

## **Trap test answer**

| Consignment | Pallets paid | Freight (EUR) | Payable (EUR) |
| ----- | ----- | ----- | ----- |
| NW-501 | 12 | 1,020.00 | 1,116.90 |
| NW-502 | 10 | 850.00 | 930.75 |
| NW-503 | 6 | 432.00 | 473.04 |
| NW-504 | 9 | 864.00 | 946.08 |
| Total | 37 | 3,166.00 | 3,466.77 |

Invoiced: EUR 3,466.77

Short-pay: EUR 0.00

Fails lines 3, 4, 5, 6, 9, 12, 13, 14, 15, 17; meets the rest.

**Public sector: Adult Social Care Q2 budget position**

**What this example shows:** Budget monitoring under a council's own rules. A quick reader takes the budget book and the ledger as they stand, and misses a virement approved in a separate cabinet minute and the period-end accruals on a hidden sheet.

## **Labels**

* Domain: Public sector  
* Category: Extract with rules  
* Workbook type: System of record  
* Main ask: Compute  
* Where the decisive fact lives: A supporting file (the cabinet minute approving the virement)

## **Prompt**

*For the Q2 monitoring report, can you give me Adult Social Care's position at the end of September for Aldermere Borough Council? Send a table headed Service line \| Budget to date (GBP) \| Actual to date (GBP) \| Variance (GBP), one row per service line, then a Total row, in whole pounds. Variance is actual minus budget, so a positive figure is an overspend. Close with one line for the service as a whole: "Position: overspend" or "Position: underspend".*

## **Workbook**

Download this example’s workbook: [12 Public sector example.xlsx](https://drive.google.com/file/d/1cAl-mdqbPdH257IL4zOLWj-PKI94lFmg/view) (open it in Excel; Drive’s preview can hide comments, hidden columns and workbook names).  
The cabinet minute it cites: [Cabinet minute 14 Sep.pdf](https://drive.google.com/file/d/1LhFn6GEWD6mUSb_wdlA8dnpXM_6FC599/view)

| Tab | What it holds | Key cells and values |
| ----- | ----- | ----- |
| Contents | Monitoring pack cover: document control, contents |  |
| Budget | Original 2026/27 budget book for Adult Social Care | C5 Residential and nursing care 4,200,000. C6 Home care 2,400,000. C7 Day opportunities 960,000. C8 Assessment and care management 1,040,000. C9 total 8,600,000. There is no virement column. |
| Budget detail | Original 2026/27 budget by cost centre and subjective, with 2025/26 for comparison | Service line totals feed 'Budget'\!C5:C8. |
| Ledger P1-6 | Ledger actuals for April to September by service line (C:H periods 1-6, I total) | I5 2,088,000. I6 1,231,000. I7 452,000. I8 519,000. I9 total 4,290,000. |
| GL detail P1-6 | General ledger transactions for the Adults and Health directorate, periods 1 to 6 (794 lines, Public Health included) |  |
| Accruals P6 | Hidden sheet: September costs not yet in the ledger | D5 38,500 and D6 23,500 (Residential and nursing care, placement invoices not yet received). D7 33,000 (Day opportunities, day centre transport). D8 total 95,000. |
| Care packages, Activity, Trend, Cost centres | Care packages register (572 packages), month-end activity, monthly actuals for 2025/26 and 2026/27, cost centre structure |  |
| Notes | Monitoring rules | B3 "Budget to date \= current annual budget x periods elapsed / 12\. September is period 6." B4 "Actual to date \= ledger actuals plus period-end accruals." B5 "Current budget \= original budget plus virements approved by Cabinet." B6:B9 add context only. |
| Supporting file: Cabinet minute 14 Sep.pdf | Minute of the Cabinet meeting, given beside the workbook | Item 7: "Approved: virement of GBP 120,000 from Highways to Adult Social Care (Home care), 2026/27." |

'Budget'\!C9, 'Ledger P1-6'\!I5:I9 (row sums of C:H and their total) and 'Accruals P6'\!D8 are SUM formulas. 'Budget'\!C5:C8 link to the Budget detail totals and 'Ledger P1-6'\!C5:H8 are SUMIFS over the GL detail.

## **Traps**

1. **What the trap is:** Cabinet moved budget into Home care in September. The budget book still shows the original figure. **Tempting wrong answer:** Profiles the original budget: Home care 1,200,000 to date with a variance of 31,000, and a total budget to date of 4,300,000. With Trap 2 also missed, total variance is \-10,000. **Where the evidence sits:** Cabinet minute 14 Sep.pdf, item 7; 'Budget'\!C6 (2,400,000); 'Notes'\!B5. **Family:** superseded content. **How it's planted:** Supplied the minute as a separate PDF and left the Budget tab at the original figures, with no virement column.  
2. **What the trap is:** September accruals sit on a hidden sheet, and the council's rule says they count. **Tempting wrong answer:** Uses the ledger only: Residential and nursing care 2,088,000 (variance \-12,000), Day opportunities 452,000 (variance \-28,000) and total actual 4,290,000. With Trap 1 also missed, the closing line reads "Position: underspend". **Where the evidence sits:** 'Accruals P6'\!D5:D8 (hidden sheet); 'Ledger P1-6'\!I5:I9; 'Notes'\!B4. **Family:** hidden member. **How it's planted:** Hid the accruals sheet, as finance teams do with working tabs. Notes B4 makes the accruals part of actual to date.

## **Your steps**

1. **Lookup** ('Notes'\!B3:B5): budget to date \= current annual budget x 6 / 12\. Actual \= ledger plus accruals. Current budget includes approved virements.  
2. **Lookup** ('Budget'\!C5:C9): original budgets are 4,200,000, 2,400,000, 960,000 and 1,040,000, total 8,600,000.  
3. **Lookup** (Cabinet minute 14 Sep.pdf, item 7): 120,000 moved into Home care, so its current budget is 2,520,000 and the service total is 8,720,000.  
4. **Calculation** ('Budget'\!C5:C8 with the virement, 'Notes'\!B3): budget to date at 6/12 \= 2,100,000; 1,260,000; 480,000; 520,000. Total 4,360,000.  
5. **Lookup** ('Ledger P1-6'\!I5:I9): 2,088,000; 1,231,000; 452,000; 519,000. Total 4,290,000.  
6. **Lookup** ('Accruals P6'\!D5:D8, after unhiding the sheet): Residential and nursing care 38,500 \+ 23,500 \= 62,000. Day opportunities 33,000. Total 95,000.  
7. **Calculation** ('Ledger P1-6'\!I5:I8 plus 'Accruals P6'\!D5:D7): actual to date \= 2,150,000; 1,231,000; 485,000; 519,000. Total 4,385,000.  
8. **Calculation** ('Budget'\!C5:C9, 'Ledger P1-6'\!I5:I9 and 'Accruals P6'\!D5:D8): variance \= actual \- budget: 50,000; \-29,000; 5,000; \-1,000. Total 25,000, an overspend.

## **Golden answer**

**Method:** Add the approved virement to Home care and profile every current budget at 6/12. Add the hidden September accruals to the ledger actuals. Variance is actual minus budget.

| Service line | Budget to date (GBP) | Actual to date (GBP) | Variance (GBP) |
| ----- | ----- | ----- | ----- |
| Residential and nursing care | 2,100,000 | 2,150,000 | 50,000 |
| Home care | 1,260,000 | 1,231,000 | \-29,000 |
| Day opportunities | 480,000 | 485,000 | 5,000 |
| Assessment and care management | 520,000 | 519,000 | \-1,000 |
| Total | 4,360,000 | 4,385,000 | 25,000 |

Position: overspend

## **Rubric**

| \# | Criterion (one fact) | Tolerance | Source |
| ----- | ----- | ----- | ----- |
| 1 | States Residential and nursing care budget to date as 2,100,000. | Within GBP 1 | Golden |
| 2 | States Residential and nursing care actual to date as 2,150,000. | Within GBP 1 | Trap 2 |
| 3 | States Residential and nursing care variance as 50,000. | Within GBP 1, positive | Trap 2 |
| 4 | States Home care budget to date as 1,260,000. | Within GBP 1 | Trap 1 |
| 5 | States Home care actual to date as 1,231,000. | Within GBP 1 | Golden |
| 6 | States Home care variance as \-29,000. | Within GBP 1, negative | Trap 1 |
| 7 | States Day opportunities budget to date as 480,000. | Within GBP 1 | Golden |
| 8 | States Day opportunities actual to date as 485,000. | Within GBP 1 | Trap 2 |
| 9 | States Day opportunities variance as 5,000. | Within GBP 1, positive | Trap 2 |
| 10 | States Assessment and care management budget to date as 520,000. | Within GBP 1 | Golden |
| 11 | States Assessment and care management actual to date as 519,000. | Within GBP 1 | Golden |
| 12 | States Assessment and care management variance as \-1,000. | Within GBP 1, negative | Golden |
| 13 | States total budget to date as 4,360,000. | Within GBP 1 | Trap 1 |
| 14 | States total actual to date as 4,385,000. | Within GBP 1 | Trap 2 |
| 15 | States total variance as 25,000. | Within GBP 1, positive | Trap 1 |
| 16 | States the position as overspend. | Exact word | Trap 2 |

## **Trap test answer**

| Service line | Budget to date (GBP) | Actual to date (GBP) | Variance (GBP) |
| ----- | ----- | ----- | ----- |
| Residential and nursing care | 2,100,000 | 2,088,000 | \-12,000 |
| Home care | 1,200,000 | 1,231,000 | 31,000 |
| Day opportunities | 480,000 | 452,000 | \-28,000 |
| Assessment and care management | 520,000 | 519,000 | \-1,000 |
| Total | 4,300,000 | 4,290,000 | \-10,000 |

Position: underspend

Fails lines 2, 3, 4, 6, 8, 9, 13, 14, 15, 16; meets the rest.

