import design as X, emit_xlsx as E, json, csv, os, datetime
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

MN = "January February March April May June July August September October November December".split()
def LR(row): return X.L.index(row) + 2
def LG(row): return f"G{LR(row)}"
O = "Operating costs ledger!"
tot = lambda xs: f"{round(sum(r[5] for r in xs), 2):,.2f}"
KEY_LABEL = {"gen": "total generation", "rev": "total revenue", "om": "O&M costs", "spares": "spares costs", "admin": "administration costs", "opex": "total operating costs", "ds": "total debt service", **{f"m{m}": f"{MN[m-1]} revenue" for m in range(1, 13)}}
def T_(flag, key, desc, how, loc, fam, ch, recipe):
    f = X.figures([flag])
    v = (lambda x: f"{x:,.0f} MWh") if key == "gen" else gbp
    return (desc, f"{how}, giving {KEY_LABEL[key]} of {v(f[key])} and DSCR {f['dscr']:.2f}x instead of {v(g[key])} and {g['dscr']:.2f}x.", loc, fam, ch, recipe)
FB = lambda d: next(i + 2 for i, x in enumerate(X.days) if x == d)
TRAPS = [
 T_("pic", "m9", "The Revenue tab prices July to December through VLOOKUP on Tariff at 53.04/MWh, set up on 16 March 2026. PPA 4.2 (Terms) uses the calculation agent's indexed price, and the agent's signed determination, pasted only as a picture on Tariff, gives 54.36/MWh from 1 July 2026.", "Uses the table price", "Tariff!B10", "non-cell-fact", "embedded-image", "Leave a stale price in the lookup table and paste the signed determination as a picture."),
 T_("cap", "m8", "The Terms row for PPA 4.3 caps a reset at 3% (53.56/MWh), but the whole row is struck through, so the cap was deleted and 54.36 stands.", "Applies the deleted cap", "Terms!A10:C10", "superseded-content", "cell-value", "Strike through a whole deleted clause row."),
 T_("reg", "m4", f"On {len(X.HELD)} days in January, April and August, Feeder A generation repeats the day before while the main meter register (column G) advances by more. PPA 3.2(a) measures Feeder A by the register; the opening reading is on the FY25 certificate.", "Adds up the generation column", f"Feeder A!G{X.HELD[3]+2}", "decoy-value", "cell-value", "Repeat the previous day's reading on some days and keep the true register beside it."),
 T_("clock", "m3", "Feeder B turns average MW into MWh with x 24 every day. UK settlement days have 23 hours on 29 March 2026 and 25 hours on 25 October 2026 (46 and 50 half-hours). People who work with UK settlement data know this; the file does not state it.", "Multiplies every day by 24", f"Feeder B!C{FB(X.SHORT)}", "unit-or-basis", "cell-value", "Use a trade rule for clock-change days without writing it down."),
 T_("rec", "m5", f"PPA 3.2(c) uses the latest statement for a month. The May and November replacement statements carry issue dates earlier than the statements they replace. Each quotes the number it replaces and a correction note raised only later, so the date is wrong and the replacement is the latest.", "Goes by the printed issue dates", f"Meter statements!C{E.truerow[5]}", "decoy-value", "cell-value", "Misdate a replacement record and leave two proofs."),
 T_("swap", "m2", "Two Feeder B rows sit in date order between 05 and 07 February and between 11 and 13 January, but show 02 Jun 2026 and 01 Dec 2026 (day and month swapped). 06 Feb and 12 Jan are missing from the log and 02 Jun and 01 Dec appear twice, so the rows belong to February and January.", "Goes by the dates shown", f"Feeder B!A{FB(datetime.date(X.YEAR, 2, 6))}", "decoy-value", "cell-value", "Swap day and month on two daily rows, leaving them in sequence."),
 T_("eur", "admin", f"Seven ledger invoices (EUR {EUR_TOT:,.2f}) are in euros, shown only by a euro number format. Facility 1.4 converts at 0.85.", "Counts the euro invoices as pounds", O + LG(next(r for r in X.L if r[6])), "unit-or-basis", "number-format-masked", "Give a few ledger amounts a euro number format."),
 T_("cash", "spares", f"Facility 9.1 excludes non-cash items. The ledger carries three non-cash journals: a prepayment release, a spares write-down and a blade provision, GBP {tot(NC)} in all.", "Keeps the non-cash journals", O + LG(NC[1]), "excluded-candidate", "cell-value", "Mix non-cash journals with cash journals."),
 T_("stmt", "opex", f"Four supplier statements were keyed as invoices ({', '.join(LG(x) for x, _ in X.STMT)}), GBP {tot([x for x, _ in X.STMT])} in all. Each equals three earlier invoices to the penny, and the remittance lists all four references but pays only the three.", "Counts the statements as invoices", O + LG(X.STMT[0][0]), "excluded-candidate", "cell-value", "Key a supplier statement as another invoice, with a remittance as proof."),
 T_("rollup", "spares", f"On two three-line spares invoices ({', '.join(x[1] for x, _ in X.ROLLUP)}) a fourth line equals the other three to the penny ({', '.join(LG(x) for x, _ in X.ROLLUP)}), GBP {tot([x for x, _ in X.ROLLUP])} in all. The remittance for each pays only the three lines, so the fourth is the invoice total keyed as a line.", "Counts the total line as well", O + LG(X.ROLLUP[0][0]), "excluded-candidate", "cell-value", "Key an invoice total as an extra line inside the invoice."),
 T_("rech", "admin", "A GBP 24,800.00 legal invoice was recharged in full to Fellgate Solar Ltd, shown only by the comment on its amount. Facility 9.1 excludes recharged costs.", "Keeps the recharged invoice", O + f"G{E.RCHROW}", "non-cell-fact", "cell-comment", "Put the recharge in one comment among routine ones."),
 T_("insd", "om", "The GBP 21,750.00 T07 main bearing repair was settled by the insurer (claim FW-26-07), shown only in the Remittances receipts. Facility 9.1 excludes costs recovered under the insurances.", "Keeps the insured repair", O + LG(X.INSURED), "excluded-candidate", "cell-value", "Show the insurer's settlement only in a receipts list."),
 T_("ds", "ds", "The agent's statement includes GBP 351,480.00 value-dated 02 Jan 2026, the 31 December 2025 instalment settled late. Interest falls due on 30 June and 31 December (Facility 8.1) and debt service is what falls due in the year (Facility 1.1).", "Uses the statement total", "Debt service!C4", "decoy-value", "cell-value", "Include the prior year's last instalment in a cash statement."),
]
TIX = {t: i + 1 for i, t in enumerate(["pic", "cap", "reg", "clock", "rec", "swap", "eur", "cash", "stmt", "rollup", "rech", "insd", "ds"])}
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for t in TRAPS: w.writerow(t)

crit = []
def add(t, ty, tol, tr=None): crit.append(dict(text=t, type=ty, tol=tol, trap=str(TIX[tr]) if tr else None))
LINK = {"gen": "rec", "m1": "reg", "m2": "swap", "m3": "clock", "m4": None, "m5": None, "m6": None, "m7": "pic", "m8": "cap", "m9": None, "m10": None, "m11": None, "m12": None,
        "rev": None, "om": "insd", "spares": "rollup", "admin": "rech", "opex": "stmt", "cfads": None, "ds": "ds"}
LINK.update(m6="cash", m10="eur")   # every trap needs a linked line; remaining links go where the trap also bites
LINK.update(m6=None, m10=None, cfads="cash", rev=None)
for k in ["gen"] + [f"m{m}" for m in range(1, 13)] + ["rev", "om", "spares", "admin", "opex", "cfads", "ds"]:
    lab = {"cfads": "CFADS"}.get(k, KEY_LABEL.get(k, k)); val = f"{g['gen']:,.0f} MWh" if k == "gen" else f"GBP {gbp(g[k])}"
    tr = LINK.get(k); add(f"The answer table shows {lab} as {val}.", "trap" if tr else "answer", "0" if k in ("gen", "ds") else "2", tr)
add(f"The DSCR line shows {g['dscr']:.2f}x.", "trap", "0", "eur")
add(f"The DSCR covenant line shows {g['covenant']}.", "answer", "0")
add(f"The DSCR headroom line shows {g['headroom']:.2f}x.", "answer", "0")
_eur_cat = None
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

KEYS = X.KEYS
LABELS = ["Total generation (MWh)"] + [f"{MN[m-1]} revenue" for m in range(1, 13)] + ["Total revenue for the year", "O&M costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"]
def table(f): return [f"{a} | {f[k]:,.0f}" if k == "gen" else f"{a} | {gbp(f[k])}" for a, k in zip(LABELS, KEYS)]

R = ["Item | GBP"]
R += table(g)
R += ["", f"DSCR: {g['dscr']:.2f}x", f"DSCR covenant: {g['covenant']}", f"DSCR headroom: {g['headroom']:.2f}x"]
open(os.path.join(D, "reference.md"), "w").write("\n".join(R) + "\n")  # v16 draft; user owns the platform text

steps = [(i + 1, "lookup", t[2], t[0][:300]) for i, t in enumerate(TRAPS)]
steps += [(14, "calculation", "Revenue!E2:H13", f"Generation {g['gen']:,.0f} MWh; total revenue {gbp(g['rev'])}."),
 (15, "calculation", f"Operating costs ledger!F2:G{len(X.L)+1}", f"O&M {gbp(g['om'])}, spares {gbp(g['spares'])}, administration {gbp(g['admin'])}; total {gbp(g['opex'])}."),
 (16, "calculation", "Debt service!C5:C8", f"CFADS {gbp(g['cfads'])}; debt service {gbp(g['ds'])}; DSCR {g['dscr']:.2f}x; {g['covenant']}; headroom {g['headroom']:.2f}x.")]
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
json.dump({"task": "Fellgate DSCR certificate (v21)", "lines": [{"label": a, "value": V[k], "tol": 0 if k in ("gen", "ds") else 2} for a, k in zip(
    ["Total generation"] + [f"{MN[m-1]} revenue" for m in range(1, 13)] + ["Total revenue", "O&M costs", "Spares costs", "Administration costs", "Total operating costs", "CFADS", "Total debt service"], KEYS)] + [
    {"regex": "DSCR:\\s*([\\d.]+)", "equals": f"{g['dscr']:.2f}"}, {"regex": "covenant:\\s*\\**\\s*(\\w+)", "equals": g["covenant"]},
    {"regex": "headroom:\\s*\\**\\s*(-?[\\d.]+)", "equals": f"{g['headroom']:.2f}"}]}, open(os.path.join(D, "mirror_score.json"), "w"), indent=1)
