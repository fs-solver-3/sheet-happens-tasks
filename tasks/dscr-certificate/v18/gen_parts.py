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
SR = X.days.index(X.SHORT) + 2; LR = X.days.index(X.LONG) + 2
TRAPS = [
 (f"The Meter log prices July to December through VLOOKUP on the Tariff tab at {X.PRICE_H2_TABLE:.2f}/MWh, set up on 16 March 2026. PPA 4.2 (Terms) uses the calculation agent's indexed price. The agent's signed determination, pasted only as a picture on the Tariff tab, gives {X.PRICE_H2:.2f}/MWh from 1 July 2026.",
  f"Uses {X.PRICE_H2_TABLE:.2f} for July to December, giving total revenue of {gbp(F(False)['rev'])} and DSCR {F(False)['dscr']:.2f}x (breach) instead of {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Tariff!B10", "non-cell-fact", "embedded-image", "Leave an out-of-date strike price in the lookup table the revenue formulas use; put the agent's signed determination beside it as an uncaptioned picture."),
 (f"The Terms row for PPA 4.3 caps a reset at 3% (52.00 x 1.03 = {X.PRICE_H2_CAPPED:.2f}), but the whole row is struck through, so the cap was deleted and {X.PRICE_H2:.2f} stands.",
  f"Applies the deleted cap, giving total revenue {gbp(F('capped')['rev'])} and DSCR {F('capped')['dscr']:.2f}x (breach) instead of {gbp(g['rev'])} and {g['dscr']:.2f}x (pass).",
  "Terms!A7:C7", "superseded-content", "cell-value", "Keep a deleted contract clause on the Terms tab as a fully struck-through row."),
 (f"Facility 9.1 (Terms) excludes non-cash items. The ledger carries two non-cash journals: an obsolete-spares write-down (GBP {NC[0][5]:,.2f}) and a T11 blade provision (GBP {NC[1][5]:,.2f}), GBP {NCTOT:,.2f} in all.",
  f"Keeps the non-cash journals, giving total operating costs of {gbp(F(cash_ok=False)['opex'])} instead of {gbp(g['opex'])}.",
  f"Operating costs ledger!G{NCROWS[1]}", "excluded-candidate", "cell-value", "Mix two non-cash journals with genuine cash journals in a nominal ledger listing."),
 (f"The agent's statement lists payments received in 2026. Its first row, GBP {X.INT_PRIOR:,.2f} value-dated 02 Jan 2026, is the 31 December 2025 instalment settled late: interest falls due only on 30 June and 31 December (Facility 8.1) and debt service is what falls due in the year (Facility 1.1).",
  f"Uses the statement total of GBP {gbp(X.DS + X.INT_PRIOR)}, giving DSCR {F(ds_ok=False)['dscr']:.2f}x (breach) instead of {gbp(g['ds'])} and {g['dscr']:.2f}x (pass).",
  "Debt service!C4", "decoy-value", "cell-value", "Use a cash statement that includes the prior year's last instalment settled late."),
 (f"The Meter log turns average MW into MWh with x 24 on every row. The UK settlement day of 29 March 2026 has 23 hours (46 half-hours) and 25 October 2026 has 25 (50). Anyone who works with UK settlement data applies this; the file never states it. Generation is {g['gen']:,.2f} MWh, not {sum(X.gen24):,.2f}. The output-linked charges move with it.",
  f"Keeps x 24 on both days, giving generation of {sum(X.gen24):,.0f} MWh, total revenue of {gbp(F(clock_ok=False)['rev'])} and total operating costs of {gbp(F(clock_ok=False)['opex'])} instead of {g['gen']:,.0f} MWh, {gbp(g['rev'])} and {gbp(g['opex'])}.",
  f"Meter log!C{LR}", "unit-or-basis", "cell-value", "Give average MW per UK settlement day and a x 24 conversion on every row, so the two clock-change days come out an hour wrong."),
]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

crit = []
def add(t, ty, tol, tr=None): crit.append(dict(text=t, type=ty, tol=tol, trap=tr))
add(f"States total generation as {g['gen']:,.0f} MWh.", "trap", "0", "5")
add(f"States revenue for July to December as GBP {gbp(g['rev_h2'])}.", "trap", "2", "1")
add(f"States revenue for October to December as GBP {gbp(g['rev_q4'])}.", "trap", "2", "5")
add(f"States December revenue as GBP {gbp(g['rev_dec'])}.", "trap", "2", "1")
add(f"States total revenue as GBP {gbp(g['rev'])}.", "trap", "2", "5")
add(f"States O&M costs as GBP {gbp(g['om'])}.", "trap", "2", "5")
add(f"States insurance costs as GBP {gbp(g['ins'])}.", "answer", "2")
add(f"States spares costs as GBP {gbp(g['spares'])}.", "trap", "2", "3")
add(f"States administration costs as GBP {gbp(g['admin'])}.", "trap", "2", "5")
add(f"States total operating costs as GBP {gbp(g['opex'])}.", "trap", "2", "3")
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer", "2")
add(f"States total debt service as GBP {gbp(g['ds'])}.", "trap", "0", "4")
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer", "0")
add(f"States the DSCR covenant result as {g['covenant']}.", "trap", "0", "2")
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer", "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = ["gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds"]
LABELS = ["Total generation (MWh)", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue for the year",
          "O&M costs", "Insurance costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,.0f}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

R = [f"Method: I turned each settlement day's average MW into MWh with the hours in that day: 24, but 23 on 29 March and 25 on 25 October when the clocks change. I priced it at 52.00 for January to June and {X.PRICE_H2:.2f} from July, from the calculation agent's letter on the Tariff tab. The 3% cap on the Terms tab is crossed out, so I did not apply it.", f"I left out two non-cash entries totalling {gbp(NCTOT)}. Total operating costs also include land lease of 126,000 and grid charges of {gbp(g['grid'])}. I left out the 351,480 interest received on 2 January 2026 because it was due on 31 December 2025.", "", "Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x"]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")  # v16 draft; user owns the platform text

steps = [
 (1, "lookup", "Terms!A4:C15", "Export settled by settlement day; reset price = agent's indexed price; the 4.3 cap row is struck through; output charges per MWh; CFADS excludes non-cash items; debt service is what falls due; minimum 1.20x."),
 (2, "lookup", "Tariff!D2", f"Picture: {X.PRICE_H2:.2f} from 1 July 2026; the table's {X.PRICE_H2_TABLE:.2f} is out of date."),
 (3, "lookup", f"Meter log!C{SR}", f"29 March is a 23-hour settlement day: {X.mw[SR-2]:.2f} MW x 23 = {X.gen_day[SR-2]:,.2f} MWh."),
 (4, "lookup", f"Meter log!C{LR}", f"25 October is a 25-hour settlement day: {X.mw[LR-2]:.2f} MW x 25 = {X.gen_day[LR-2]:,.2f} MWh."),
 (5, "calculation", "Meter log!H2:H366", f"Generation {g['gen']:,.2f} MWh; revenue H2 {gbp(g['rev_h2'])}, Q4 {gbp(g['rev_q4'])}, Dec {gbp(g['rev_dec'])}; total {gbp(g['rev'])}."),
 (6, "calculation", "Output charges!D4:E5", f"Availability fee {X.outchg('O&M'):,.2f} (O&M); community benefit {X.outchg('Administration'):,.2f} (Administration)."),
 (7, "lookup", f"Operating costs ledger!B{NCROWS[0]}:G{NCROWS[1]}", f"Non-cash spares write-down GBP {NC[0][5]:,.2f} and T11 provision GBP {NC[1][5]:,.2f}; exclude."),
 (8, "calculation", f"Operating costs ledger!F2:G{len(X.L)+1}", f"O&M {gbp(g['om'])}, insurance {gbp(g['ins'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])}."),
 (9, "lookup", "Debt service!C4", f"Interest GBP {X.INT_PRIOR:,.2f} of 02 Jan 2026 fell due 31 Dec 2025; exclude."),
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
