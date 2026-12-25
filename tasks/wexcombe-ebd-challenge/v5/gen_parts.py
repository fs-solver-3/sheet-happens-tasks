"""Generate every task part except the prompt (the prompt is the user's own writing - see prompt_checklist.md)."""
import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g, n = X.golden, X.naive
m = lambda v: f"£{v:,.2f}"
SR = R["spell_rows"]; SPI = {s["id"]: s for s in X.SPELLS}
MF = [SPI[i] for i in R["mffd"]]; CC = X.CC_SPELLS; OT = X.OTHER_SPELLS
A = {T: X.solve((T,)) for T in X.ALL}
TR = R["tariff_rows"]

def d(s): return f"{s:%d %b %Y}"
TRAPS = [
 ("T1", f"Clause 5.5 on the Contract notes tab (local variation LV-2025-02: HN-chapter excess bed days paid at 115% of the EBD price) is struck through in every cell. CV-07 (clause 9.2, signed 27 Aug 2026) varied the local prices for activity discharged from 1 Sep 2026, and the clause was deleted. Only the strikethrough shows this: the trust still bills the five HN HRGs at 115% through the Local price factor column on the Tariff tab, which its schedule's EBD price formula multiplies in, and the month 5 challenge on the Challenges tab accepted the factor. All five HN HRGs are paid at 100%.",
  f"Keeps the 115% factor on HN HRGs: HN22B amount {m(A['T1'][0]['HN22B'][1])} instead of {m(g['HN22B'][1])}; total validated {m(A['T1'][1])} instead of {m(X.G_TOTAL)}.",
  f"Contract notes!C{R['strike_row']}", "superseded-content", "cell-value",
  "Kept the withdrawn local-variation clause in the transcribed terms with every cell struck through, left its 1.15 factor in the tariff lookup the trust's formulas use, and had last month's filed challenge accept it."),
 ("T2", "The signed data challenge outcome of 14 Oct 2026 (an uncaptioned picture pasted on the Challenges tab) agrees medically-fit-for-discharge dates for three spells; length of stay ends on that date. "
        + "; ".join(f"{s['id']} ({s['hrg']}) MFFD {d(s['mffd'])}, discharged {d(s['disch'])}" for s in MF) + ". No cell holds these dates.",
  f"Uses the discharge dates: FF31B {A['T2'][0]['FF31B'][0]} excess days instead of {g['FF31B'][0]}; HN22B {A['T2'][0]['HN22B'][0]} instead of {g['HN22B'][0]}; MA08B {A['T2'][0]['MA08B'][0]} instead of {g['MA08B'][0]}.",
  R["pic"], "non-cell-fact", "embedded-image",
  "Pasted a scan of the signed outcome letter on the Challenges tab beside last month's challenge table, with no caption and no cell repeating the dates."),
 ("T3", f"Clause 5.3 sets a minimum trim point of 5 days, but the Tariff tab holds elective trim points of 4 days for HN14C and 3 days for LB40C, and the trust's schedule looks them up raw with VLOOKUP. Worked through the rule, both trim points are 5.",
  f"Uses the raw trim points: HN14C {A['T3'][0]['HN14C'][0]} excess days instead of {g['HN14C'][0]}; LB40C {A['T3'][0]['LB40C'][0]} instead of {g['LB40C'][0]}.",
  f"Tariff!C{TR['LB40C']}", "formula-semantics", "cell-value",
  "Left two short elective trim points in the lookup table the schedule's own formulas use, below the contract's 5-day floor."),
 ("T4", "Clause 5.2 deducts critical care days from length of stay, but the trust's LoS column is discharge minus admission. Three charged spells have critical care periods on the Critical care tab: "
        + "; ".join(f"{s['id']} ({s['hrg']}) {s['cc']} days" for s in CC) + ".",
  f"Keeps the critical care days: HN12A {A['T4'][0]['HN12A'][0]} excess days instead of {g['HN12A'][0]}; FF31B {A['T4'][0]['FF31B'][0]} instead of {g['FF31B'][0]}.",
  f"Critical care!G{R['cc_rows'][CC[0]['id']]}", "excluded-candidate", "cell-value",
  "Kept critical care periods on a separate ACP extract keyed by spell ID, among periods for spells that carry no charge."),
 ("T5", "Clause 5.1 limits EBDs to patients registered with practices in Harrowfield & Tensbury ICB. Two charged spells carry practices that the Practices tab lists under North Avonmere ICB, although the schedule's commissioner column shows 15X for every row: "
        + "; ".join(f"{s['id']} ({s['hrg']}, practice {s['practice']})" for s in OT) + ".",
  f"Pays the out-of-area spells: EA14Z {A['T5'][0]['EA14Z'][0]} excess days instead of {g['EA14Z'][0]}; HN24C {A['T5'][0]['HN24C'][0]} instead of {g['HN24C'][0]}.",
  f"EBD schedule!D{SR[OT[0]['id']]}", "wrong-source", "cell-value",
  "Billed two spells for patients of neighbouring-ICB practices with the ICB's own commissioner code."),
]
MK = X.MISKEY; DC = X.DECOY
TRAPS += [
 ("T6", "Two critical care periods on the Critical care tab carry the spell IDs of charged spells but belong to other patients: their NHS numbers and dates match other, uncharged spells on the schedule. "
        + "; ".join(f"row keyed {t['id']} ({t['hrg']}) has NHS number {o['nhs']}, which is {o['id']}'s" for t, o in DC) + ". Nothing is deducted from the charged spells.",
  f"Deducts by spell ID: EA14Z {A['T6'][0]['EA14Z'][0]} excess days instead of {g['EA14Z'][0]}; MA08B {A['T6'][0]['MA08B'][0]} instead of {g['MA08B'][0]}.",
  f"Critical care!B{R['decoy_rows'][DC[0][0]['id']]}", "dirty-data", "cell-value",
  "Keyed two ACP periods under the spell IDs of charged spells while leaving the true patient's NHS number and in-spell dates on the row."),
 ("T7", "Two genuine critical care periods for charged spells were keyed in the ACP extract under transposed spell IDs that are not on the schedule; the NHS number and dates on each row are the charged spell's. "
        + "; ".join(f"{x['id']} ({x['hrg']}) {x['cc']} days, keyed as {next(a['spell'] for a in X.ACP if a['nhs'] == x['nhs'])}" for x in MK) + ".",
  f"Misses the mis-keyed periods: LB40C {A['T7'][0]['LB40C'][0]} excess days instead of {g['LB40C'][0]}; HN24C {A['T7'][0]['HN24C'][0]} instead of {g['HN24C'][0]}.",
  f"Critical care!A{R['miskey_rows'][MK[0]['id']]}", "hidden-member", "cell-value",
  "Swapped two adjacent digits in the spell ID of two ACP periods, among orphan rows for spells that are genuinely not on the schedule."),
]
TM = X.TIMED
TRAPS += [
 ("T8", "Admitted and Discharged on the EBD schedule hold date-times, but the dd/mm/yyyy number format shows only the date. Clause 5.2 counts changes of calendar day (the trust's own LoS formula uses INT). Five charged patients were admitted the evening before surgery and discharged in the morning, so subtracting the raw date-times loses one day on each: "
        + "; ".join(f"{x['id']} ({x['hrg']}) {x['adm_dt']:%d/%m %H:%M} to {x['dis_dt']:%d/%m %H:%M}" for x in TM) + ".",
  f"Subtracts the date-times: HN12A {A['T8'][0]['HN12A'][0]} excess days instead of {g['HN12A'][0]}; EA14Z {A['T8'][0]['EA14Z'][0]} instead of {g['EA14Z'][0]}; FF31B {A['T8'][0]['FF31B'][0]} instead of {g['FF31B'][0]}.",
  f"EBD schedule!G{R['timed_rows'][TM[0]['id']]}", "format-and-other", "number-format-masked",
  "Loaded admission and discharge as date-times from the SLAM extract under a date-only number format, with five evening admissions and morning discharges among daytime ones."),
]
RG = X.REGROUP
TRAPS += [
 ("T9", "The schedule has two HRG columns: HRG (the first episode's, which the trust's VLOOKUPs use) and Spell HRG beside it. Clause 5.3 takes the trim point for the spell's HRG, and the validated days belong to that HRG's row. Three multi-episode spells group to a different spell HRG: "
        + "; ".join(f"{x['id']} charged as {x['hrg']}, spell HRG {h}" for x, h in RG) + ".",
  f"Uses the charged HRG column: HN22B {A['T9'][0]['HN22B'][0]} excess days instead of {g['HN22B'][0]}; HN12A {A['T9'][0]['HN12A'][0]} instead of {g['HN12A'][0]}; HN14C {A['T9'][0]['HN14C'][0]} instead of {g['HN14C'][0]}.",
  f"EBD schedule!K{R['regroup_rows'][RG[0][0]['id']]}", "wrong-source", "cell-value",
  "Put the spell HRG in a column beside the first-episode HRG and pointed the schedule's own lookups at the first-episode column."),
]
fields = ["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]
with open(os.path.join(D, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(fields)
    for t in TRAPS: w.writerow(t[1:])
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TRAPS]},
          open(os.path.join(D, "traps_spec.json"), "w"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TRAPS)}

# ---------------- rubric ----------------
crit = []
def add(text, trap, tol): crit.append(dict(text=text, type="trap" if trap else "answer", trap=TN.get(trap), tol=tol))
DAYS = {"HN12A": "T8", "HN13B": "T4", "HN14C": "T9", "HN22B": "T2", "HN24C": "T5", "HC04B": None, "FF31B": "T2", "LB40C": "T3", "MA08B": "T2", "EA14Z": "T8"}
AMT = {"HN12A": "T1", "HN13B": "T9", "HN14C": "T1", "HN22B": "T1", "HN24C": "T1", "HC04B": None, "FF31B": "T4", "LB40C": "T7", "MA08B": "T6", "EA14Z": "T6"}
for h in X.HRGS:
    add(f"States {h}'s validated excess bed days as {g[h][0]}.", DAYS[h], "0")
    add(f"States {h}'s validated EBD amount as {m(g[h][1])}.", AMT[h], "1")
add(f"States the total validated EBD amount as {m(X.G_TOTAL)}.", "T1", "1")
add(f"States the challenge amount (the invoiced EBD amount minus the validated amount) as {m(X.G_CHAL)}.", None, "1")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference (golden) ----------------
rr = R["rule_rows"]
L = [f"Method. Worked from the trust's month 6 EBD schedule ('EBD schedule'!A{R['sched_first']}:Q{R['sched_last']}), taking the {len(X.HRGS)} HRGs with excess days charged, "
     f"and applied the contract rules on the Contract notes tab (C{rr['5.1']}:C{rr['5.6']}). Length of stay = discharge date minus admission date, less critical care days "
     f"('Critical care'!G2:G{len(X.ACP)+1}, matched to spells by NHS number and dates), ending at the agreed MFFD date where the data challenge outcome sets one (picture at Challenges!J4). "
     f"Trim point = the Tariff tab's elective trim point with a 5-day minimum (Tariff!C4:C{3+len(X.TARIFF)}). Excess days = length of stay minus trim point, not below zero, "
     f"paid at the Tariff tab's EBD unit price. Only patients of Harrowfield & Tensbury ICB practices are paid (Practices!A2:D{len(X.PRACTICES)+1}). "
     f"The invoiced amount is the schedule total ('EBD schedule'!Q{R['sched_total']}, Invoice!D9): {m(X.INVOICED)}.", "",
     f"- Clause 5.5 (LV-2025-02, HN EBDs at 115%) is struck through (Contract notes!A{R['strike_row']}:C{R['strike_row']}): it was withdrawn by CV-07 (Contract notes!C{R['cv_row']}) for discharges from 1 Sep 2026, so HN HRGs are paid at the EBD unit price without the 1.15 local price factor (Tariff!E{TR['HN12A']} and the other HN rows).",
     "- Data challenge outcome (picture at Challenges!J4): " + "; ".join(f"{s['id']} ({s['hrg']}) length of stay ends at MFFD {d(s['mffd'])} instead of discharge {d(s['disch'])}" for s in MF) + ".",
     f"- Trim point floor of 5 days: HN14C (Tariff!C{TR['HN14C']}, 4 days) and LB40C (Tariff!C{TR['LB40C']}, 3 days) are both taken as 5.",
     "- Critical care days deducted: " + "; ".join(f"{s['id']} ({s['hrg']}) {s['cc']} days ('Critical care'!G{R['cc_rows'][s['id']]})" for s in CC) + ".",
     "- Critical care matched by NHS number and dates (the ACP spell IDs are not reliable): " + "; ".join(f"{x['id']} ({x['hrg']}) {x['cc']} days ('Critical care'!G{R['miskey_rows'][x['id']]}, keyed under a transposed spell ID)" for x in MK)
     + "; the periods keyed under " + " and ".join(f"{t['id']} ('Critical care'!B{R['decoy_rows'][t['id']]}, NHS number {o['nhs']} = {o['id']})" for t, o in DC) + " belong to other patients and are not deducted.",
     "- Length of stay counts calendar days: the Admitted/Discharged cells hold date-times shown as dates, and " + "; ".join(f"{x['id']} ({x['hrg']}, 'EBD schedule'!G{R['timed_rows'][x['id']]}:H{R['timed_rows'][x['id']]})" for x in TM) + " run from an evening admission to a morning discharge, so each keeps its full calendar-day count.",
     "- Priced on the spell HRG (column K), not the first-episode HRG the trust charged (column J): " + "; ".join(f"{x['id']} charged {x['hrg']}, spell HRG {h} ('EBD schedule'!K{R['regroup_rows'][x['id']]})" for x, h in RG) + ".",
     "- Not payable (practice in North Avonmere ICB): " + "; ".join(f"{s['id']} ({s['hrg']}, practice {s['practice']}, 'EBD schedule'!D{SR[s['id']]}, Practices!D{p})" for s, (_, _, p) in zip(OT, R['other'])) + ".",
     "", "HRG | Validated excess bed days | Validated amount"]
for h in X.HRGS: L.append(f"{h} | {g[h][0]} | {m(g[h][1])}")
L += ["", f"Total validated EBD amount: {m(X.G_TOTAL)}", f"Invoiced EBD amount: {m(X.INVOICED)}", f"Challenge amount: {m(X.G_CHAL)}", ""]
for h in X.HRGS:
    L.append(f"{h}: {g[h][0]} validated excess bed days at {m(X.TAR[h]['price'])} = {m(g[h][1])}.")
L.append(f"The total validated EBD amount is {m(X.G_TOTAL)}, and the challenge amount is {m(X.INVOICED)} minus {m(X.G_TOTAL)} = {m(X.G_CHAL)}.")
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap test answer ----------------
T = ["Took the trust's schedule as billed: its length of stay, trim points, patients and prices, including the LV-2025-02 115% factor on HN HRGs that last month's challenge accepted.", "",
     "HRG | Validated excess bed days | Validated amount"]
for h in X.HRGS: T.append(f"{h} | {n[h][0]} | {m(n[h][1])}")
T += ["", f"Total validated EBD amount: {m(X.N_TOTAL)}", f"Invoiced EBD amount: {m(X.INVOICED)}", f"Challenge amount: {m(X.N_CHAL)}"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- steps ----------------
steps = [
 (1, "lookup", f"Contract notes!C{rr['5.1']}:C{rr['5.6']}", "EBD rules: ICB practices only; LoS less critical care days; excess = LoS - trim (5-day minimum trim); EBD unit price; data challenge outcomes apply."),
 (2, "lookup", f"Contract notes!A{R['strike_row']}:C{R['strike_row']}, Contract notes!C{R['cv_row']}", "Clause 5.5 (HN at 115%) is struck through; CV-07 varied local prices from 1 Sep 2026. The 1.15 factor on the Tariff tab no longer applies; HN paid at 100%."),
 (3, "lookup", f"EBD schedule!A{R['sched_first']}:Q{R['sched_last']}", f"{len(X.CHARGED)} spells carry excess days across {len(X.HRGS)} HRGs; invoiced {m(X.INVOICED)} (Q{R['sched_total']})."),
 (4, "lookup", f"Practices!A2:D{len(X.PRACTICES)+1}", "Two charged spells' practices belong to North Avonmere ICB: " + ", ".join(s['id'] for s in OT) + " - not payable."),
 (5, "lookup", f"Critical care!A2:G{len(X.ACP)+1}", "Match periods to spells by NHS number and dates: " + ", ".join(f"{s['id']} {s['cc']}" for s in CC + MK) + " days; rows keyed " + ", ".join(t['id'] for t, o in DC) + " are other patients'."),
 (6, "lookup", "Challenges!J4", "Picture: agreed MFFD dates for " + ", ".join(s['id'] for s in MF) + "; LoS ends at MFFD."),
 (7, "lookup", f"EBD schedule!J{R['sched_first']}:K{R['sched_last']}, Tariff!C4:E{3+len(X.TARIFF)}", "Trim points and EBD prices; HN14C (4) and LB40C (3) lifted to the 5-day minimum."),
 (8, "calculation", f"EBD schedule!G{R['sched_first']}:J{R['sched_last']}", "Per spell: LoS = calendar days from admission date to MFFD or discharge date (the cells hold date-times; count dates, as the trust's INT formula does), less critical care days; excess = max(0, LoS - trim)."),
 (9, "calculation", "Tariff!D4:D27", f"Validated amount per HRG = excess days x EBD price; total {m(X.G_TOTAL)}; challenge {m(X.INVOICED)} - {m(X.G_TOTAL)} = {m(X.G_CHAL)}."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"combos": {"Category": "Extract with rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
           "multi": {"Where the decisive fact lives": ["A picture in the sheet"]}, "time": 4.3,
           "aiuse": "DRAFT for you to edit: I chose the scenario and traps; an AI assistant helped build the workbook data and the scanned letter image, and drafted the golden answer, rubric, steps and trap test answer from that design. I checked the figures against the workbook."},
          open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
for T_ in X.ALL:
    a = A[T_][0]; lost = sum((a[h][0] != g[h][0]) + (abs(a[h][1] - g[h][1]) > 1) for h in X.HRGS) + (abs(A[T_][1] - X.G_TOTAL) > 1) + (abs(A[T_][2] - X.G_CHAL) > 1)
    print(T_, "miss costs", lost, "of", len(crit), "->", round(1 - lost / len(crit), 2))
na = sum((n[h][0] == g[h][0]) + (abs(n[h][1] - g[h][1]) <= 1) for h in X.HRGS)
print("trap test scores", na, "/", len(crit))
