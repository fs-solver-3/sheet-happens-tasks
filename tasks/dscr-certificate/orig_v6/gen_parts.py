import design as X, emit_xlsx as E, json, csv, os
D = os.path.dirname(os.path.abspath(__file__)); g = X.golden; n = X.naive
def gbp(v): return f"{v:,.0f}"
EUR_TOT = sum(r[5] for r in X.L if r[6]); EUR_GBP_TOT = round(EUR_TOT * X.EUR_GBP, 2)
RCH = X.RECHARGE[5]; INSA = X.INSURED[5]; INSROW = X.L.index(X.INSURED) + 2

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
 (f"The Meter log prices July to December through VLOOKUP on the Tariff tab at {X.PRICE_H2_TABLE:.2f}/MWh. Terms PPA 4.2 says the reset price is the one the offtaker notifies in writing; the offtaker's signed notice of 9 June 2026, pasted only as a picture on the Tariff tab, sets {X.PRICE_H2:.2f}/MWh from 1 July 2026.",
  f"Uses the Tariff tab's {X.PRICE_H2_TABLE:.2f} for July to December, giving total revenue of {gbp(n['rev'])} instead of {gbp(g['rev'])}.",
  "Tariff!B10", "non-cell-fact", "embedded-image",
  "Leave a stale strike price in the lookup table the revenue formulas use; put the offtaker's signed reset notice as an uncaptioned picture beside the table; Terms says the notified price applies."),
 (f"Seven invoices on the ledger (EUR {EUR_TOT:,.2f} in all) are in euros, shown only by a euro number format on the amount cell, inside a 613-line ledger whose other amounts are pounds; the summary SUMIFs them as GBP.",
  f"Counts the euro invoices as pounds, giving total operating costs of {gbp(X.opex(None, False, True))} (all else right) instead of converting EUR {EUR_TOT:,.0f} to GBP {EUR_GBP_TOT:,.0f}.",
  f"Operating costs ledger!F{E.EURROWS[0]}", "unit-or-basis", "number-format-masked",
  "Give a handful of normal-sized ledger lines a euro number format deep in a long ledger; put the EUR rate on Terms."),
 (f"Terms 9.1 excludes a cost that is recharged to another company OR recovered under the project insurances. Branch 1: a GBP {RCH:,.2f} Burges Salmon legal invoice (Administration) was recharged to Fellgate Solar Ltd, shown only by the comment on its amount among 58 routine comments. Branch 2: the GBP {INSA:,.2f} T07 main bearing repair (O&M, ledger row {INSROW}) was settled by the insurer, shown only by the receipts section of the Remittances tab.",
  f"Applies only the recharge branch and keeps the insured repair, giving O&M costs of {gbp(X.opex('O&M', True, True, False))} instead of {gbp(g['om'])} and total operating costs of {gbp(X.opex(None, True, True, False))} instead of {gbp(g['opex'])}.",
  f"Remittances!E{E.INSREM}", "either-or-rule", "cell-value",
  "Write an either/or exclusion rule on Terms; make the first branch a search of many ledger comments and the second a quick check of a receipts list on another tab, with one cost qualifying only through the second branch."),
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
add(f"States O&M costs as GBP {gbp(g['om'])}.", "trap", "2", "2")
add(f"States insurance costs as GBP {gbp(g['ins'])}.", "trap", "2", "2")
add(f"States spares costs as GBP {gbp(g['spares'])}.", "trap", "2", "2")
add(f"States administration costs as GBP {gbp(g['admin'])}.", "trap", "2", "3")
add(f"States total operating costs as GBP {gbp(g['opex'])}.", "trap", "2", "3")
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer", "2")
add(f"States total debt service as GBP {gbp(g['ds'])}.", "answer", "0")
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer", "0")
add(f"States the DSCR covenant result as {g['covenant']}.", "trap", "0", "1")
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer", "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = ["gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds"]
LABELS = ["Total generation (MWh)", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue",
          "O&M costs", "Insurance costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

R = [(f"Method. Revenue is metered MWh times the strike price for the month: GBP {X.PRICE_H1:.2f}/MWh for January to June and "
      f"GBP {X.PRICE_H2:.2f}/MWh from 1 July 2026, the price in the offtaker's signed notice of 9 June 2026 (the picture on the Tariff tab), "
      f"which PPA 4.2 makes the reset price. The Tariff table and the Meter log formulas still use {X.PRICE_H2_TABLE:.2f}, so July to December is repriced. "
      f"Seven ledger invoices carry a euro number format (EUR {EUR_TOT:,.2f}); they are translated at 0.85 to GBP {EUR_GBP_TOT:,.2f}. "
      f"The GBP {RCH:,.2f} Burges Salmon legal invoice (ledger row {E.RCHROW}) was recharged in full to Fellgate Solar Ltd and repaid, per the "
      f"comment on that cell, and the GBP {INSA:,.2f} T07 main bearing repair (ledger row {INSROW}) was settled by the insurer (claim FW-26-07, receipts section of the Remittances tab), "
      "so under Terms 9.1 neither is one of the company's own operating costs and both are left out. "
      "CFADS = total revenue less total operating costs; DSCR = CFADS / total debt service.\n"), "Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x", "",
      f"In words: total generation is {g['gen']:,} MWh; revenue is GBP {gbp(g['rev_h1'])} for January to June, GBP {gbp(g['rev_h2'])} for July to December "
      f"(October to December GBP {gbp(g['rev_q4'])}; December GBP {gbp(g['rev_dec'])}) and GBP {gbp(g['rev'])} in total. Operating costs are O&M GBP {gbp(g['om'])}, insurance GBP {gbp(g['ins'])}, "
      f"spares GBP {gbp(g['spares'])} and administration GBP {gbp(g['admin'])}, with land lease and grid charges making GBP {gbp(g['opex'])} in total. "
      f"CFADS is GBP {gbp(g['cfads'])} against total debt service of GBP {gbp(g['ds'])}, so the DSCR is {g['dscr']:.2f}x, "
      f"the covenant result is {g['covenant']} and the headroom is {g['headroom']:.2f}x."]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")

steps = [
 (1, "lookup", "Terms!B4:B10", "PPA 4.2: reset price is the one the offtaker notifies; EUR->GBP 0.85; CFADS uses the company's own operating costs; covenant minimum 1.20x."),
 (2, "lookup", "Tariff!B4:B15", f"Strike {X.PRICE_H1:.2f} Jan-Jun; table shows {X.PRICE_H2_TABLE:.2f} Jul-Dec, which the Meter log VLOOKUPs."),
 (3, "lookup", "Tariff!D2", f"Picture beside the table: offtaker's signed notice of 9 June 2026 sets {X.PRICE_H2:.2f}/MWh from 1 July 2026; per PPA 4.2 it overrides the table."),
 (4, "calculation", "Meter log!C2:C366", f"Generation {g['gen']:,} MWh; revenue H1 {gbp(g['rev_h1'])} at 52.00, H2 {gbp(g['rev_h2'])} at {X.PRICE_H2:.2f} (Dec {gbp(g['rev_dec'])}); total {gbp(g['rev'])}."),
 (5, "lookup", f"Operating costs ledger!F{E.EURROWS[0]}", f"Seven lines are euro-formatted (EUR {EUR_TOT:,.2f}); translate at 0.85 to GBP {EUR_GBP_TOT:,.2f}."),
 (6, "lookup", f"Operating costs ledger!F{E.RCHROW}", f"Branch 1 of Terms 9.1: comment says GBP {RCH:,.2f} legal fees were recharged to Fellgate Solar; exclude."),
 (7, "lookup", f"Remittances!E{E.INSREM}", f"Branch 2 of Terms 9.1: insurer settled claim FW-26-07 for the GBP {INSA:,.2f} T07 main bearing repair (ledger row {INSROW}); exclude."),
 (8, "calculation", f"Operating costs ledger!E2:F{len(X.L)+1}", f"By category: O&M {gbp(g['om'])}, insurance {gbp(g['ins'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])} (summary tab shows {gbp(sum(r[5] for r in X.L))})."),
 (9, "calculation", "Debt service!B2:B5", f"CFADS {gbp(g['cfads'])}; debt service {gbp(g['ds'])}; DSCR {g['dscr']:.2f}x; covenant {g['covenant']}; headroom {g['headroom']:.2f}x."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"rows": [{"1": t[0], "2": t[1], "3": t[2], "4": {"sel": t[3]}, "5": {"sel": t[4]}, "6": t[5]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)

T = ["Certificate working: took the Meter log revenue as priced and the ledger amounts as they stand.\n", "Item | GBP"]
T += table(n)
T += ["", f"DSCR: {n['dscr']:.2f}x", f"DSCR covenant: {n['covenant']}", f"DSCR headroom: {n['headroom']:.2f}x"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")
print("parts written;", len(crit), "criteria;", len(TRAPS), "traps")
