import design as X, emit_xlsx as E, json, csv, os
D = os.path.dirname(os.path.abspath(__file__)); g = X.golden; n = X.naive
from decimal import Decimal, ROUND_HALF_UP
def gbp(v): return f"{int(Decimal(str(v)).quantize(Decimal('1'), rounding=ROUND_HALF_UP)):,}"
EUR_TOT = sum(r[5] for r in X.L if r[6]); EUR_GBP_TOT = round(EUR_TOT * X.EUR_GBP, 2)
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

F = X.figures
LROW = lambda row: X.L.index(row) + 2
IL = sum(X.lit_m.values())
TRAPS = [
 (f"The Q4 row of the small shape adjustment table on Tariff (D7:E7, -1.10/MWh) is struck through, so it was withdrawn, but the Revenue formulas still look it up. PPA 4.4 (Terms) says that where no adjustment is in force the strike price applies on its own, so October to December are priced at {X.PRICE_H2:.2f}.",
  f"Applies the withdrawn adjustment, giving October to December revenue of {gbp(F(shape_ok=False)['rev_q4'])}, total revenue {gbp(F(shape_ok=False)['rev'])} and DSCR {F(shape_ok=False)['dscr']:.2f}x (breach) instead of {gbp(g['rev_q4'])}, {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Tariff!D7:E7", "superseded-content", "cell-value", "Strike through one whole row of a small lookup table that live formulas use, and write the fallback on Terms."),
 (f"PPA 3.2 uses the meter operator's latest statement for a month. For May and November the replacement statement carries an issue date earlier than the statement it replaces. Two facts prove that date wrong: it quotes the number of the statement it replaces, and the correction note it quotes was raised only after that date. The replacements are the latest, so generation is {g['gen']:,} MWh, not {IL:,}.",
  f"Goes by the printed issue date, giving generation of {IL:,} MWh, total revenue {gbp(F(rec_ok=False)['rev'])} and DSCR {F(rec_ok=False)['dscr']:.2f}x (breach) instead of {g['gen']:,} MWh, {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  f"Meter statements!C{E.truerow[11]}", "decoy-value", "cell-value", "Let a written latest-statement rule point to a record that its own references and a dated correction note prove is not the latest."),
 (f"Facility 9.1 (Terms) excludes non-cash items. The ledger carries an obsolete-spares write-down (GBP {NC[0][5]:,.2f}) and a T11 blade provision (GBP {NC[1][5]:,.2f}), GBP {NCTOT:,.2f} in all.",
  f"Keeps the non-cash journals, giving total operating costs of {gbp(F(cash_ok=False)['opex'])} instead of {gbp(g['opex'])}.",
  f"Operating costs ledger!G{NCROWS[1]}", "excluded-candidate", "cell-value", "Mix two non-cash journals with genuine cash journals in a nominal ledger listing."),
 (f"The agent's statement includes GBP {X.INT_PRIOR:,.2f} value-dated 02 Jan 2026, which is the 31 December 2025 instalment settled late. Interest falls due only on 30 June and 31 December (Facility 8.1) and debt service is what falls due in the year (Facility 1.1).",
  f"Uses the statement total of GBP {gbp(X.DS + X.INT_PRIOR)}, giving DSCR {F(ds_ok=False)['dscr']:.2f}x (breach) instead of {gbp(g['ds'])} and {g['dscr']:.2f}x (pass).",
  "Debt service!C4", "decoy-value", "cell-value", "Use a cash statement that includes the prior year's last instalment settled late."),
 (f"A signed Marsh endorsement, pasted only as a picture on Remittances, replaces the 2026 operational all risks premium of GBP {X.INS_OLD:,.2f} with GBP {X.INS_NEW:,.2f}. The GBP 2,340.00 return premium is in the Receipts list.",
  f"Keeps the original premium, giving insurance of {gbp(F(pic_ok=False)['ins'])} instead of {gbp(g['ins'])}.",
  "Remittances!E18", "non-cell-fact", "embedded-image", "Paste a signed endorsement beside the receipts with nothing pointing to it."),
]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

crit = []
def add(t, ty, tol, tr=None): crit.append(dict(text=t, type=ty, tol=tol, trap=tr))
add(f"States total generation as {g['gen']:,} MWh.", "trap", "0", "2")
add(f"States revenue for July to December as GBP {gbp(g['rev_h2'])}.", "trap", "2", "1")
add(f"States revenue for October to December as GBP {gbp(g['rev_q4'])}.", "trap", "2", "1")
add(f"States December revenue as GBP {gbp(g['rev_dec'])}.", "trap", "2", "1")
add(f"States total revenue as GBP {gbp(g['rev'])}.", "trap", "2", "2")
add(f"States O&M costs as GBP {gbp(g['om'])}.", "trap", "2", "2")
add(f"States insurance costs as GBP {gbp(g['ins'])}.", "trap", "2", "5")
add(f"States spares costs as GBP {gbp(g['spares'])}.", "trap", "2", "3")
add(f"States administration costs as GBP {gbp(g['admin'])}.", "answer", "2")
add(f"States total operating costs as GBP {gbp(g['opex'])}.", "trap", "2", "3")
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer", "2")
add(f"States total debt service as GBP {gbp(g['ds'])}.", "trap", "0", "4")
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer", "0")
add(f"States the DSCR covenant result as {g['covenant']}.", "trap", "0", "1")
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer", "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = ["gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds"]
LABELS = ["Total generation (MWh)", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue for the year",
          "O&M costs", "Insurance costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,.0f}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

R = [f"Method: I used the latest meter statement for each month. For May and November that is the replacement, because its printed date is before the statement and the correction note it quotes. I priced it at 52.00 to June and {X.PRICE_H2:.2f} from July plus the quarter's shape adjustment, with none for October to December because that row is crossed out.", f"I left out two non-cash entries totalling {gbp(NCTOT)} and used the revised 38,940 insurance premium from the Marsh letter. Total operating costs also include land lease of 126,000 and grid charges of {gbp(g['grid'])}. I left out the 351,480 interest received on 2 January 2026 because it was due on 31 December 2025.", "", "Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x"]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")  # v16 draft; user owns the platform text

steps = [
 (1, "lookup", "Terms!A4:C15", "Latest statement per month; strike price plus shape adjustment in force, else strike price alone; availability fee 1.60/MWh; CFADS excludes non-cash items; debt service is what falls due; minimum 1.20x."),
 (2, "lookup", "Tariff!D7:E7", "Q4 shape adjustment row is struck through (withdrawn), so none applies in October to December."),
 (3, "lookup", f"Meter statements!A{E.truerow[5]}:E{E.truerow[5]}", "May replacement: dated before the statement it replaces and before its correction note, so the date is wrong and it is the latest."),
 (4, "lookup", f"Meter statements!A{E.truerow[11]}:E{E.truerow[11]}", "November replacement: same two proofs."),
 (5, "calculation", "Meter statements!D2:D17", f"Generation {g['gen']:,} MWh; revenue H2 {gbp(g['rev_h2'])}, Q4 {gbp(g['rev_q4'])}, Dec {gbp(g['rev_dec'])}; total {gbp(g['rev'])}."),
 (6, "lookup", "Remittances!G3", f"Picture: OAR premium {X.INS_NEW:,.2f} replaces {X.INS_OLD:,.2f}."),
 (7, "lookup", f"Operating costs ledger!B{NCROWS[0]}:G{NCROWS[1]}", "Two non-cash journals; exclude."),
 (8, "calculation", f"Operating costs ledger!F2:G{len(X.L)+1}", f"O&M {gbp(g['om'])}, insurance {gbp(g['ins'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])}."),
 (9, "lookup", "Debt service!C4", "Interest of 02 Jan 2026 fell due 31 Dec 2025; exclude."),
 (10, "calculation", "Debt service!C5:C8", f"CFADS {gbp(g['cfads'])}; debt service {gbp(g['ds'])}; DSCR {g['dscr']:.2f}x; {g['covenant']}; headroom {g['headroom']:.2f}x."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"rows": [{"1": t[0], "2": t[1], "3": t[2], "4": {"sel": t[3]}, "5": {"sel": t[4]}, "6": t[5]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)

T = ["Certificate working: took the Meter log generation and revenue as they stand, every ledger line by category, and the agent's statement total as debt service.\n", "Item | GBP"]
T += table(n)
T += ["", f"DSCR: {n['dscr']:.2f}x", f"DSCR covenant: {n['covenant']}", f"DSCR headroom: {n['headroom']:.2f}x"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")
print("parts written;", len(crit), "criteria;", len(TRAPS), "traps")
