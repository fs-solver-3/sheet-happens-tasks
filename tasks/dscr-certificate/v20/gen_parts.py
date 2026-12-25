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

W = lambda t, k: gbp(X.figures([t])[k])
def LR(row): return X.L.index(row) + 2
def LG(row): return f"G{LR(row)}"
O = "Operating costs ledger!"
tot = lambda xs: f"{round(sum(r[5] for r in xs), 2):,.2f}"
def T_(flag, key, label, desc, how, loc, fam, ch, recipe):
    f = X.figures([flag])
    return (desc, f"{how}, giving {label} of {gbp(f[key])} and DSCR {f['dscr']:.2f}x ({f['covenant']}) instead of {gbp(g[key])} and {g['dscr']:.2f}x ({g['covenant']}).", loc, fam, ch, recipe)
REMROW = lambda d, p: next(i + 1 for i, r in enumerate(E.rem) if r[0] == E.fd(d) and r[1] == p)
TRAPS = [
 T_("pic", "rev", "total revenue", "The Revenue tab prices July to December through VLOOKUP on Tariff at 53.04/MWh, set up on 16 March 2026. PPA 4.2 (Terms) uses the calculation agent's indexed price, and the agent's signed determination, pasted only as a picture on Tariff, gives 54.36/MWh from 1 July 2026.", "Uses the table price", "Tariff!B10", "non-cell-fact", "embedded-image", "Leave a stale price in the lookup table and paste the signed determination as a picture."),
 T_("cap", "rev", "total revenue", "The Terms row for PPA 4.3 caps a reset at 3% (53.56/MWh), but the whole row is struck through, so the cap was deleted and 54.36 stands.", "Applies the deleted cap", "Terms!A10:C10", "superseded-content", "cell-value", "Strike through a whole deleted clause row."),
 T_("bal", "rev", "total revenue", "PPA 4.1 on Terms deducts a balancing charge of GBP 1.20 per MWh, but those words are struck through inside the cell (deleted), so nothing is deducted.", "Deducts the deleted charge", "Terms!B8", "superseded-content", "cell-value", "Strike through a deduction inside a live clause."),
 T_("shape", "rev_q4", "October to December revenue", "The Q4 row of the shape adjustment table (Tariff D7:E7, -1.10/MWh) is struck through, so it was withdrawn, but the Revenue formulas still look it up. PPA 4.4 says the strike price then applies on its own.", "Applies the withdrawn adjustment", "Tariff!D7:E7", "superseded-content", "cell-value", "Strike through one row of a lookup table, with a written fallback."),
 T_("reg", "gen", "generation", f"On ten days Feeder A generation repeats the day before, while the main meter register (column G) advances by more. PPA 3.2(a) measures export by the register. The opening reading is on the FY25 certificate. The last of the ten days is Feeder A!C{X.HELD[-1]+2}.", "Adds up the generation column", f"Feeder A!G{X.HELD[-1]+2}", "decoy-value", "cell-value", "Repeat the previous day's reading on some days and keep the true register beside it."),
 T_("clock", "rev_q4", "October to December revenue", "Feeder B turns average MW into MWh with x 24 every day. UK settlement days have 23 hours on 29 March 2026 and 25 hours on 25 October 2026 (46 and 50 half-hours). People who work with UK settlement data know this; the file does not state it.", "Multiplies every day by 24", "Feeder B!C299", "unit-or-basis", "cell-value", "Use a trade rule for clock-change days without writing it down."),
 T_("rec", "gen", "generation", "PPA 3.2(c) uses the latest statement for a month. The May and November replacement statements carry issue dates earlier than the statements they replace. Each quotes the number it replaces and a correction note raised only later, so the date is wrong and the replacement is the latest.", "Goes by the printed issue dates", f"Meter statements!C{E.truerow[11]}", "decoy-value", "cell-value", "Misdate a replacement record and leave two proofs."),
 T_("shortsum", "rev", "total revenue", "The total on the Revenue tab is =SUM(H2:H12), which leaves out December (H13).", "Copies the total cell", "Revenue!H14", "stale-formula", "formula-text", "Leave the last month out of a total formula."),
 T_("eur", "opex", "total operating costs", f"Seven ledger invoices (EUR {EUR_TOT:,.2f}) are in euros, shown only by a euro number format. Facility 1.4 converts at 0.85.", "Counts the euro invoices as pounds", O + LG(next(r for r in X.L if r[6])), "unit-or-basis", "number-format-masked", "Give a few ledger amounts a euro number format."),
 T_("cash", "opex", "total operating costs", f"Facility 9.1 excludes non-cash items. The ledger carries three non-cash journals: a prepayment release, a spares write-down and a blade provision, GBP {tot(NC)} in all.", "Keeps the non-cash journals", O + LG(NC[2]), "excluded-candidate", "cell-value", "Mix non-cash journals with cash journals."),
 T_("mra", "om", "O&M costs", "Facility 9.1 once excluded costs met from the Maintenance Reserve Account, but those words are struck through inside the cell (deleted). The GBP 20,940.00 T07 gearbox therefore stays in.", "Leaves out the gearbox", "Terms!B16", "superseded-content", "cell-value", "Strike through a deleted exclusion inside a live clause."),
 T_("stmt", "opex", "total operating costs", f"Four supplier statements were keyed as invoices ({', '.join(LG(x) for x, _ in X.STMT)}), GBP {tot([x for x, _ in X.STMT])} in all. Each equals three earlier invoices to the penny, and the remittance lists all four references but pays only the three.", "Counts the statements as invoices", O + LG(X.STMT[0][0]), "excluded-candidate", "cell-value", "Key a supplier statement as another invoice, with a remittance as proof."),
 T_("dup", "opex", "total operating costs", f"The Q3 DUoS invoice {X.DUP_REF} is posted as three charge lines and again as one total (GBP {X.DUP_TOTAL:,.2f}, {LG(X.DUP)}). Remittances shows one payment of that total.", "Counts the total as well as its parts", O + LG(X.DUP), "excluded-candidate", "cell-value", "Re-post an invoice total beside its parts."),
 T_("prior", "opex", "total operating costs", f"Eight ledger lines, GBP {tot(X.PRIOR)} in all ({', '.join(sorted((LG(r) for r in X.PRIOR), key=lambda z: int(z[1:])))}), are for goods or services received in late 2025, shown only by a delivery date, month or week later in the year than the invoice. Facility 1.1 counts costs received in the year.", "Keeps the 2025 costs", O + "E" + str(LR(X.PRIOR[0])), "excluded-candidate", "cell-value", "Show the service date only in mixed narrative wording."),
 T_("hall", "om", "O&M costs", f"Four O&M lines, GBP {tot(X.HALL)} in all, are for T15, T16, T18 or Hallside. Facility 1.1 defines the Project as T01 to T14.", "Keeps the other site's costs", O + "E" + str(LR(X.HALL[0])), "excluded-candidate", "cell-value", "Mix another site's costs into the ledger."),
 T_("rech", "admin", "administration costs", "A GBP 24,800.00 legal invoice was recharged in full to Fellgate Solar Ltd, shown only by the comment on its amount. Facility 9.1 excludes recharged costs.", "Keeps the recharged invoice", O + f"G{E.RCHROW}", "non-cell-fact", "cell-comment", "Put the recharge in one comment among routine ones."),
 T_("insd", "om", "O&M costs", "The GBP 21,750.00 T07 main bearing repair was settled by the insurer (claim FW-26-07), shown only in the Remittances receipts. Facility 9.1 excludes costs recovered under the insurances.", "Keeps the insured repair", O + LG(X.INSURED), "excluded-candidate", "cell-value", "Show the insurer's settlement only in a receipts list."),
 T_("endorse", "ins", "insurance costs", "A signed Marsh endorsement, pasted only as a picture on Remittances, replaces the GBP 41,280.00 all risks premium with GBP 38,940.00. The GBP 2,340.00 return premium is in the receipts.", "Keeps the original premium", "Remittances!E18", "non-cell-fact", "embedded-image", "Paste a signed endorsement beside the receipts."),
 T_("ds", "ds", "total debt service", "The agent's statement includes GBP 351,480.00 value-dated 02 Jan 2026, the 31 December 2025 instalment settled late. Interest falls due on 30 June and 31 December (Facility 8.1) and debt service is what falls due in the year (Facility 1.1).", "Uses the statement total", "Debt service!C4", "decoy-value", "cell-value", "Include the prior year's last instalment in a cash statement."),
]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

crit = []
def add(t, ty, tol, tr=None): crit.append(dict(text=t, type=ty, tol=tol, trap=tr))
add(f"States total generation as {g['gen']:,.0f} MWh.", "trap", "0", "5")
add(f"States revenue for July to December as GBP {gbp(g['rev_h2'])}.", "trap", "2", "1")
add(f"States revenue for October to December as GBP {gbp(g['rev_q4'])}.", "trap", "2", "4")
add(f"States December revenue as GBP {gbp(g['rev_dec'])}.", "trap", "2", "3")
add(f"States total revenue as GBP {gbp(g['rev'])}.", "trap", "2", "2")
add(f"States O&M costs as GBP {gbp(g['om'])}.", "trap", "2", "15")
add(f"States insurance costs as GBP {gbp(g['ins'])}.", "trap", "2", "18")
add(f"States spares costs as GBP {gbp(g['spares'])}.", "trap", "2", "14")
add(f"States administration costs as GBP {gbp(g['admin'])}.", "trap", "2", "16")
add(f"States total operating costs as GBP {gbp(g['opex'])}.", "trap", "2", "12")
add(f"States CFADS as GBP {gbp(g['cfads'])}.", "answer", "2")
add(f"States total debt service as GBP {gbp(g['ds'])}.", "trap", "0", "19")
add(f"States the DSCR as {g['dscr']:.2f}x.", "answer", "0")
add(f"States the DSCR covenant result as {g['covenant']}.", "answer", "0")
add(f"States the DSCR headroom as {g['headroom']:.2f}x.", "answer", "0")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = ["gen", "rev_h2", "rev_q4", "rev_dec", "rev", "om", "ins", "spares", "admin", "opex", "cfads", "ds"]
LABELS = ["Total generation (MWh)", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue for the year",
          "O&M costs", "Insurance costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,.0f}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

R = ["Method: Feeder A is the main meter register. Feeder B is average MW times the hours in each settlement day, with 23 hours on 29 March and 25 on 25 October. Feeder C is the latest statement for each month, which is the replacement for May and November because their printed dates are wrong. I priced export at 52.00 to June and 54.36 from July (the calculation agent's letter) plus the quarter's shape adjustment, with none for October to December. The crossed-out cap, balancing charge and reserve account words were not applied, so the T07 gearbox stays in O&M.",
 f"From costs I left out three non-cash entries ({tot(NC)}), four supplier statements ({tot([x for x, _ in X.STMT])}), the repeated Q3 DUoS total ({X.DUP_TOTAL:,.2f}), 2025 costs ({tot(X.PRIOR)}), costs outside T01 to T14 ({tot(X.HALL)}), the recharged legal fee (24,800.00) and the insured bearing repair (21,750.00). Seven euro invoices ({EUR_TOT:,.2f}) are converted at 0.85, and the all risks premium is 38,940. Total operating costs also include land lease of 126,000 and grid charges of {gbp(g['grid'])}. I left out the 351,480 interest of 2 January 2026 because it was due on 31 December 2025.", "", "Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x"]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")  # v16 draft; user owns the platform text

steps = [(i + 1, "lookup", t[2], t[0][:300]) for i, t in enumerate(TRAPS)]
steps += [(20, "calculation", "Revenue!E2:H13", f"Generation {g['gen']:,.0f} MWh; revenue H2 {gbp(g['rev_h2'])}, Q4 {gbp(g['rev_q4'])}, Dec {gbp(g['rev_dec'])}; total {gbp(g['rev'])}."),
 (21, "calculation", f"Operating costs ledger!F2:G{len(X.L)+1}", f"O&M {gbp(g['om'])}, insurance {gbp(g['ins'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])}."),
 (22, "calculation", "Debt service!C5:C8", f"CFADS {gbp(g['cfads'])}; debt service {gbp(g['ds'])}; DSCR {g['dscr']:.2f}x; {g['covenant']}; headroom {g['headroom']:.2f}x.")]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"rows": [{"1": t[0], "2": t[1], "3": t[2], "4": {"sel": t[3]}, "5": {"sel": t[4]}, "6": t[5]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)

T = ["Certificate working: took the workbook generation and revenue as they stand, every ledger line by category, and the principal and interest due in the year as debt service.\n", "Item | GBP"]
T += table(n)
T += ["", f"DSCR: {n['dscr']:.2f}x", f"DSCR covenant: {n['covenant']}", f"DSCR headroom: {n['headroom']:.2f}x"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")
print("parts written;", len(crit), "criteria;", len(TRAPS), "traps")

V = {k: int(Decimal(str(g[k])).quantize(Decimal("1"), rounding=ROUND_HALF_UP)) for k in KEYS}
json.dump({"task": "Fellgate DSCR certificate (v20)", "lines": [{"label": a, "value": V[k], "tol": 0 if k in ("gen", "ds") else 2} for a, k in zip(
    ["Total generation", "Revenue July to December", "Revenue October to December", "December revenue", "Total revenue"] + LABELS[5:], KEYS)] + [
    {"regex": "DSCR:\\s*([\\d.]+)", "equals": f"{g['dscr']:.2f}"}, {"regex": "covenant:\\s*\\**\\s*(\\w+)", "equals": g["covenant"]},
    {"regex": "headroom:\\s*\\**\\s*(-?[\\d.]+)", "equals": f"{g['headroom']:.2f}"}]}, open(os.path.join(D, "mirror_score.json"), "w"), indent=1)
