# Thornbury Hydraulics – FY26 year-end stock count adjustment (design draft)

Status: design only, nothing built. Lattice spec passes (expected mean ~0.58, 659 passing combinations).

## Scenario
Thornbury Hydraulics Ltd (fictional UK maker of hydraulic pumps, valves and cylinders), Plant 2.
Financial year ends 30 November 2026. Wall-to-wall count on 30 November 2026; movements frozen from 14:00.
The ERP variance report lists every item where the tag total differs from book. Finance has to post the
book-to-physical adjustment at standard cost and say whether it needs CFO sign-off.

## Deliverable (prompt to be written in the user's own words)
Table: Item | Book qty | Agreed count | Adjustment qty | Adjustment GBP, one row per item on the variance
report; then the net adjustment; then one closing line "CFO sign-off needed: yes/no" (policy: net write-off
over a threshold or any single item over a threshold).

## Workbook tabs (planned)
Read me (version log) · Variance report (live formulas: SUMIFS over tags, VLOOKUP to standards) · Count tags
(~600 tags) · Tag control (issued/void/returned ranges + uncaptioned recount picture) · Item master (~350 items, UOM,
pack size, bin) · Bin master · Standard costs (lookup table the formulas use) · Receiving dock log · GRN postings ·
Shipping & gate log · Transfer postings · VMI agreement + supplier stock statement · Count instructions · Approval policy.

## Traps (each bites on its own items, unequal line groups, none on more than half the lines)
| # | Trap | Real source | Wrong answer | Proof that keeps it fair | Est. catch |
|---|---|---|---|---|---|
| T1 | Dock receipt counted 30 Nov 15:52, GRN posted 1 Dec | datastudios ASC 330 (unrecorded receipt); accountingtools (improper cut-off) | Books a gain | Dock log timestamp + GRN posting date | 0.9 |
| T2 | Supplier-owned VMI fasteners counted as own | datastudios (consigned-in counted); permute (custody ≠ ownership) | Books a gain | VMI agreement + supplier stock statement | 0.85 |
| T3 | Same pallet on two tags (two teams) | accountingtools / Oracle tag control | Double count | Same bin, lot and qty on both tags | 0.7 |
| T4 | Transposed part no. on a tag (two items move) | accountingtools "incorrect part number" (double error) | Gain on one item, loss on the other | Bin master + lot prefix belong to the other item | 0.75 |
| T5 | Tag counted in boxes, item UOM is EA (pack 50) | accountingtools "incorrect unit of measure" | Large false loss | Tag remark "bx" + item master pack size | 0.7 |
| T6 | Pumps on a trailer to Plant 1 on 30 Nov; transfer posted 2 Dec | datastudios goods in transit; accountingtools transfer imbalance | Books a loss | Gate log departure + Plant 1 receipt log only (no pointer) | 0.35 (coin flip) |
| T7 | Uncaptioned photo of a signed recount sheet supersedes one tag | Oracle/accountingtools recount documentation | Uses the original tag | Picture on Tag control tab; instructions say recounts supersede tags | 0.5 (coin flip) |
| T8 | Whole struck row in the Standard costs lookup (withdrawn revised standard) that VLOOKUP picks first | datastudios "count priced at an outdated standard" | Values 3 genuine-loss items at the wrong cost | Struck row + Read me note that the FY27 roll was withdrawn | ~0.06 (only format trap) |

Free lines: the quantity lines of the genuine-loss items (2). One all-trap line: net adjustment.
