import design as X, emit_xlsx as E, json, csv, os
D = os.path.dirname(os.path.abspath(__file__)); g = X.golden; n = X.naive
from decimal import Decimal, ROUND_HALF_UP
def gbp(v): return f"{int(Decimal(str(v)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"
EUR_TOT = sum(r[5] for r in X.L if r[6]); EUR_GBP_TOT = round(EUR_TOT * X.EUR_GBP, 2)
MRAROW = X.L.index(X.MRA) + 2
NC = X.NONCASH; NCTOT = sum(r[5] for r in NC); NCROWS = E.NCROWS

# DRAFT ONLY — the user rewrites this in their own words before it goes to the Desk.
prompt = """Hi — could you put together the FY26 DSCR certificate figures for Fellgate Wind Farm, year to 31 December 2026? Everything is in the attached workbook.

Please reply here with a table headed Item | GBP with these rows in this order: Total generation (MWh), Revenue July to December, Revenue October to December, December revenue, Total revenue, O&M costs, Insurance costs, Spares costs, Administration costs, Total operating costs, CFADS, Total debt service. Whole pounds, and generation in MWh.

Then add three lines:
- "DSCR: X.XXx" (CFADS divided by total debt service, to two decimals);
- "DSCR covenant: pass" or "DSCR covenant: breach";
- "DSCR headroom: X.XXx" (DSCR less the covenant minimum, to two decimals).
"""
# prompt.md is the user's own text; never overwrite it here

TRAPS = [
 (f"The Meter log prices July to December through VLOOKUP on the Tariff tab at {X.PRICE_H2_TABLE:.2f}/MWh, a figure set up on 16 March 2026. Terms PPA 4.2 makes the reset price the calculation agent's Schedule 3 indexed price. The agent's signed determination of 9 June 2026, pasted only as a picture on the Tariff tab, gives {X.PRICE_H2:.2f}/MWh from 1 July 2026. Nothing in the file points to the picture.",
  f"Uses the Tariff tab's {X.PRICE_H2_TABLE:.2f} for July to December, giving total revenue of {gbp(n['rev'])} and DSCR 1.18x (breach) instead of {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Tariff!B10", "non-cell-fact", "embedded-image",
  "Leave a stale strike price in the lookup table the revenue formulas use; put the calculation agent's signed indexation determination as an uncaptioned picture beside the table, with nothing pointing to it."),
 (f"Seven invoices on the ledger (EUR {EUR_TOT:,.2f} in all) are in euros, shown only by a euro number format on the amount cell, inside a {len(X.L)}-line ledger whose other amounts are pounds; the summary SUMIFs them as GBP.",
  f"Counts the euro invoices as pounds, giving total operating costs of {gbp(X.opex(None, False, True))} (all else right) instead of converting EUR {EUR_TOT:,.0f} to GBP {EUR_GBP_TOT:,.0f}.",
  f"Operating costs ledger!G{E.EURROWS[0]}", "unit-or-basis", "number-format-masked",
  "Give a handful of normal-sized ledger lines a euro number format deep in a long ledger; give the EUR rate in a general currency clause on Terms that also lists other currencies."),
 (f"Terms 9.1 defines CFADS excluding non-cash items. The ledger is a nominal-ledger cost listing with a Type column: alongside invoices and genuinely cash journals (quarterly bank charges, company-card spend) it carries three non-cash journals: an insurance prepayment release (GBP {NC[0][5]:,.2f}, cash paid in 2025), an obsolete-spares stock write-down (GBP {NC[1][5]:,.2f}) and a T11 blade repair provision (GBP {NC[2][5]:,.2f}), GBP {NCTOT:,.2f} in all.",
  f"Sums every ledger line by category, keeping the non-cash journals, giving total operating costs of {gbp(X.opex(None, True, False))} instead of {gbp(g['opex'])}.",
  f"Operating costs ledger!G{NCROWS[2]}", "excluded-candidate", "cell-value",
  "Turn the ledger into a nominal-ledger cost listing with a Type column; add a few cash journals and three non-cash journals (provision, prepayment release, stock write-down) at normal sizes; Terms defines CFADS excluding non-cash items."),
 (f"Terms row 6 still lists a 3% reset cap (PPA 4.3) that would hold the July price to {X.PRICE_H1:.2f} x 1.03 = {X.PRICE_H2_CAPPED:.2f}, but the whole row is struck through: the clause was deleted, so the indexed {X.PRICE_H2:.2f} stands. Nothing else in the file mentions the cap or says it is still live.",
  f"Finds the picture but applies the struck-through cap, giving {X.PRICE_H2_CAPPED:.2f}/MWh, total revenue {gbp(X.figures('capped')['rev'])} and DSCR {X.figures('capped')['dscr']:.2f}x (breach) instead of {X.PRICE_H2:.2f}, {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Terms!A6:C6", "superseded-content", "cell-value",
  "Keep a deleted contract clause on the Terms tab as a fully struck-through row, so a values-only read applies a cap that no longer exists."),
 (f"Facility 9.1 on Terms (B8) reads \"excluding non-cash items and any cost met from the Maintenance Reserve Account\", but the MRA words are struck through inside the cell (deleted). The ledger carries a GBP {X.MRA[5]:,.2f} gearbox replacement on T07 described as met from the MRA; it is a cash operating cost and stays in CFADS.",
  f"Drops the MRA-funded gearbox from O&M, giving O&M {gbp(X.figures(mra_ok=False)['om'])}, total operating costs {gbp(X.figures(mra_ok=False)['opex'])} and DSCR {X.figures(mra_ok=False)['dscr']:.2f}x instead of {gbp(g['om'])}, {gbp(g['opex'])} and {g['dscr']:.2f}x.",
  "Terms!B8", "superseded-content", "cell-value",
  "Strike through a deleted CFADS exclusion as a run inside the live clause, and put a normal-sized ledger cost that the deleted words would exclude."),
 (f"The Debt service tab is the facility agent's statement of payments received in calendar 2026, and its own SUM totals all five rows. The first row, interest of GBP {X.INT_PRIOR:,.2f} value-dated 02 Jan 2026, is the 31 December 2025 instalment settled two days late: Facility 8.1 (Terms row 13) pays interest only on 30 June and 31 December, and Facility 1.1 (Terms row 12) counts debt service as what falls due in the year. It belongs to FY25, whose certificate already counts it.",
  f"Takes the statement total of GBP {gbp(X.DS + X.INT_PRIOR)} as debt service, giving DSCR {X.figures(ds_ok=False)['dscr']:.2f}x (breach, and lock-up) instead of {gbp(g['ds'])} and {g['dscr']:.2f}x (pass).",
  "Debt service!C4", "decoy-value", "cell-value",
  "Make the debt service source a cash statement for the calendar year that includes the prior year's last instalment settled a couple of days late, with the statement's own total; state the half-yearly payment dates and a falling-due definition of debt service on Terms."),
 (f"PPA 4.1 on Terms (B4) reads \"at the PPA strike price per MWh for the month of generation, less a balancing charge of GBP {X.BAL_CHARGE:.2f} per MWh for the months January to June\", but the balancing-charge words are struck through inside the cell (deleted). Revenue is metered MWh times the strike price with no deduction, as the Meter log formulas already do.",
  f"Deducts the deleted GBP {X.BAL_CHARGE:.2f}/MWh balancing charge from January to June, giving total revenue {gbp(X.figures(bal_ok=False)['rev'])} and DSCR {X.figures(bal_ok=False)['dscr']:.2f}x (breach) instead of {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Terms!B4", "superseded-content", "cell-value",
  "Strike through a deleted price deduction as a run inside the live revenue clause, so a values-only read cuts revenue by a charge that no longer exists."),
]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

crit = []
def add(t, ty, tol, tr=None): crit.append(dict(text=t, type=ty, tol=tol, trap=tr))
add(f"States total generation as {g['gen']:,} MWh.", "answer", "0")
add(f"States revenue for July to December as GBP {gbp(g['rev_h2'])}.", "trap", "2", "1")
add(f"States revenue for October to December as GBP {gbp(g['rev_q4'])}.", "trap", "2", "1")
add(f"States December revenue as GBP {gbp(g['rev_dec'])}.", "trap", "2", "1")
add(f"States total revenue as GBP {gbp(g['rev'])}.", "trap", "2", "1")
add(f"States O&M costs as GBP {gbp(g['om'])}.", "trap", "2", "5")
add(f"States insurance costs as GBP {gbp(g['ins'])}.", "trap", "2", "3")
add(f"States spares costs as GBP {gbp(g['spares'])}.", "trap", "2", "2")
add(f"States administration costs as GBP {gbp(g['admin'])}.", "trap", "2", "2")
add(f"States total operating costs as GBP {gbp(g['opex'])}.", "trap", "2", "3")
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer", "2")
add(f"States total debt service as GBP {gbp(g['ds'])}.", "trap", "0", "6")
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer", "0")
add(f"States the DSCR covenant result as {g['covenant']}.", "trap", "0", "4")
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer", "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = ["gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds"]
LABELS = ["Total generation (MWh)", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue for the year",
          "O&M costs", "Insurance costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

EURCELLS = ", ".join(f"G{r}" for r in E.EURROWS)
R = [(f"Method. Revenue is metered MWh (Meter log!C2:C366) times the strike price for the month of generation, as PPA 4.1 (Terms!B4) sets out; the words in 4.1 deducting a balancing charge of GBP {X.BAL_CHARGE:.2f} per MWh for January to June are struck through inside the cell, so that deduction was deleted and none is made (applied, it would give total revenue of GBP {gbp(X.figures(bal_ok=False)['rev'])}). The monthly prices are on the Tariff tab: GBP {X.PRICE_H1:.2f}/MWh for January to June (Tariff!B4:B9) and "
      f"GBP {X.PRICE_H2:.2f}/MWh from 1 July 2026. PPA 4.2 (Terms!B5) makes the reset price the calculation agent's Schedule 3 indexed price, and the agent's signed determination of 9 June 2026 (the picture at Tariff!D2) gives {X.PRICE_H2:.2f}. "
      f"The 3% reset cap in PPA 4.3 (Terms!A6:C6) is struck through across the whole row, so it was deleted and does not limit the price (applied, it would give {X.PRICE_H2_CAPPED:.2f}). "
      f"The Tariff table (Tariff!B10:B15, set up on 16 March 2026) and the Meter log formulas still use {X.PRICE_H2_TABLE:.2f}, so July to December is repriced. "
      f"Seven ledger invoices carry a euro number format, totalling EUR {EUR_TOT:,.2f} (Operating costs ledger cells {EURCELLS}); they are translated at the Agent's 0.85 GBP per EUR (Terms!B7) to GBP {EUR_GBP_TOT:,.2f}. "
      f"Facility 9.1 (Terms!B8) excludes non-cash items, so three non-cash journals in the cost listing are left out: the insurance prepayment release "
      f"(GBP {NC[0][5]:,.2f}, ledger row {NCROWS[0]}), the obsolete-spares write-down (GBP {NC[1][5]:,.2f}, row {NCROWS[1]}) and the T11 blade repair provision "
      f"(GBP {NC[2][5]:,.2f}, row {NCROWS[2]}), GBP {NCTOT:,.2f} in all; the cash journals (bank charges, card spend) stay in. "
      f"The words in 9.1 (Terms!B8) excluding costs met from the Maintenance Reserve Account are struck through inside the cell, so that exclusion was deleted and the T07 gearbox replacement (GBP {X.MRA[5]:,.2f}, ledger row {MRAROW}) stays in O&M. "
      f"Total operating costs also include land lease of GBP {gbp(X.opex('Land lease'))} and grid charges of GBP {gbp(X.opex('Grid charges'))}. "
      f"CFADS = total revenue less total operating costs, worked on unrounded figures: {g['rev']:,.2f} less {g['opex']:,.2f} = {g['cfads']:,.2f}, shown as {gbp(g['cfads'])}; total debt service is the interest and principal falling due in 2026 (Facility 1.1, Terms!B12): the 30 June and 31 December interest and principal on Debt service!C5:C8, GBP {gbp(g['ds'])}. The agent's statement also lists interest of GBP {X.INT_PRIOR:,.2f} value-dated 02 Jan 2026 (Debt service!C4); interest falls due only on 30 June and 31 December (Facility 8.1, Terms!B13), so that is the 31 December 2025 instalment settled late and belongs to FY25, and the statement's total of GBP {gbp(X.DS + X.INT_PRIOR)} is not used; "
      f"DSCR = CFADS / total debt service (Terms!B9), tested against the 1.20x minimum (Terms!B10).\n"), "Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x", "",
      f"In words: total generation is {g['gen']:,} MWh; revenue is GBP {gbp(g['rev_h2'])} for July to December "
      f"(October to December GBP {gbp(g['rev_q4'])}; December GBP {gbp(g['rev_dec'])}) and GBP {gbp(g['rev'])} in total. Operating costs are O&M GBP {gbp(g['om'])}, insurance GBP {gbp(g['ins'])}, "
      f"spares GBP {gbp(g['spares'])} and administration GBP {gbp(g['admin'])}; with land lease GBP {gbp(X.opex('Land lease'))} and grid charges GBP {gbp(X.opex('Grid charges'))} they make GBP {gbp(g['opex'])} in total. "
      f"CFADS is GBP {gbp(g['cfads'])} against total debt service of GBP {gbp(g['ds'])}, so the DSCR is {g['dscr']:.2f}x, "
      f"the covenant result is {g['covenant']} and the headroom is {g['headroom']:.2f}x."]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")

steps = [
 (1, "lookup", "Terms!A4:C13", "PPA 4.1: the balancing-charge deduction words are struck through (deleted), so no deduction; PPA 4.2: reset price = calculation agent's indexed price; PPA 4.3 3% cap row is struck through (deleted); EUR at 0.85 GBP; CFADS excludes non-cash items, and its MRA exclusion words are struck through (deleted); covenant minimum 1.20x; debt service = amounts falling due in the year, interest dates 30 Jun / 31 Dec."),
 (2, "lookup", "Tariff!B4:B15", f"Strike {X.PRICE_H1:.2f} Jan-Jun; table shows {X.PRICE_H2_TABLE:.2f} Jul-Dec, which the Meter log VLOOKUPs."),
 (3, "lookup", "Tariff!D2", f"Picture beside the table: calculation agent's determination of 9 June 2026, indexed price {X.PRICE_H2:.2f} from 1 July 2026. The 3% cap row (PPA 4.3) is struck through, so the price is not capped at {X.PRICE_H2_CAPPED:.2f}."),
 (4, "calculation", "Meter log!C2:C366", f"Generation {g['gen']:,} MWh; revenue H1 {gbp(g['rev_h1'])} at 52.00, H2 {gbp(g['rev_h2'])} at the indexed {X.PRICE_H2:.2f} (Dec {gbp(g['rev_dec'])}); total {gbp(g['rev'])}."),
 (5, "lookup", f"Operating costs ledger!G{E.EURROWS[0]}", f"G{E.EURROWS[0]} is the first of seven euro-formatted lines ({EURCELLS}), totalling EUR {EUR_TOT:,.2f}; translate at 0.85 (Terms!B7) to GBP {EUR_GBP_TOT:,.2f}."),
 (6, "lookup", f"Operating costs ledger!B{NCROWS[0]}:G{NCROWS[0]}", f"Non-cash JNL: insurance prepayment release GBP {NC[0][5]:,.2f} (cash paid Dec 2025); non-cash, so out under Facility 9.1."),
 (7, "lookup", f"Operating costs ledger!B{NCROWS[1]}:G{NCROWS[2]}", f"Non-cash JNLs: spares write-down GBP {NC[1][5]:,.2f} and T11 blade provision GBP {NC[2][5]:,.2f}; exclude. Bank-charge and card-spend JNLs are cash and stay. The MRA-funded T07 gearbox (GBP {X.MRA[5]:,.2f}, row {MRAROW}) stays: the MRA exclusion is struck through."),
 (8, "calculation", f"Operating costs ledger!F2:G{len(X.L)+1}", f"By category: O&M {gbp(g['om'])}, insurance {gbp(g['ins'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])} (summary tab shows {gbp(sum(r[5] for r in X.L))})."),
 (9, "lookup", "Debt service!C4:C8", f"Agent statement lists 5 receipts in 2026; the 02 Jan 2026 interest GBP {X.INT_PRIOR:,.2f} is the 31 Dec 2025 instalment (Facility 8.1 dates; 1.1 falling-due basis), so it is FY25 debt service and is left out."),
 (10, "calculation", "Debt service!C5:C8", f"CFADS {gbp(g['cfads'])}; debt service {gbp(g['ds'])}; DSCR {g['dscr']:.2f}x; covenant {g['covenant']}; headroom {g['headroom']:.2f}x."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"rows": [{"1": t[0], "2": t[1], "3": t[2], "4": {"sel": t[3]}, "5": {"sel": t[4]}, "6": t[5]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)

T = ["Certificate working: took the Meter log revenue as priced, the ledger amounts as they stand and the Terms wording as read (balancing charge deducted, MRA-funded costs left out) and the agent's statement total as debt service.\n", "Item | GBP"]
T += table(n)
T += ["", f"DSCR: {n['dscr']:.2f}x", f"DSCR covenant: {n['covenant']}", f"DSCR headroom: {n['headroom']:.2f}x"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")
print("parts written;", len(crit), "criteria;", len(TRAPS), "traps")
