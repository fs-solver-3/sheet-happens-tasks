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