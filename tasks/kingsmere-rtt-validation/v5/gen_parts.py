"""Generate every task part except the prompt (the prompt is the user's own writing - see prompt_checklist.md)."""
import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(D, "refs.json")))
g, n = X.golden, X.naive
d = lambda x: f"{x:%d %b %Y}"
NM = X.SPN
A = {T: X.solve((T,)) for T in X.ALL}
rr = R["rule_rows"]
T1c = [p for p in X.T1 if p not in X.T6]

TRAPS = [
 ("T1", "After the 1 July 2026 PAS migration re-issued pathway IDs, some clock-stopping outcomes were keyed under the old Lorenzo pathway IDs (L-...), which are not on the PTL. Matched on NHS number and treatment function, they close these open pathways before the census: "
        + "; ".join(f"{p['id']} ({p['spec']}, outcome {p['stop_code']} on {d(p['stop_date'])})" for p in T1c) + ". Legacy outcomes for the same patients in other treatment functions belong to other referrals.",
  f"Matches outcomes on pathway ID only: Trauma & Orthopaedics {A['T1'][0]['110'][0]} incomplete pathways instead of {g['110'][0]}; total incomplete {A['T1'][1]} instead of {X.G_N}.",
  f"Outcomes!A{R['t1'][T1c[0]['id']][1]}", "hidden-member", "cell-value",
  "Keyed post-migration clock stops under the pre-migration pathway IDs, among hundreds of genuine legacy outcomes for closed pathways and four legacy outcomes for the same patients in other treatment functions."),
 ("T2", "Policy 6.3: a first-appointment DNA nullifies the original clock and a new clock starts on the date the patient contacts the trust to rebook. The Rebooking log (keyed by NHS number and treatment function, no pathway ID) gives new clock starts that take these pathways below 52 weeks: "
        + "; ".join(f"{p['id']} ({p['spec']}) rebooked {d(p['rebook'])}" for p in X.T2) + ".",
  f"Keeps the original clock starts: Trauma & Orthopaedics {A['T2'][0]['110'][1]} waiters at 52+ weeks instead of {g['110'][1]}; total 52+ {A['T2'][2]} instead of {X.G_52}.",
  f"Rebooking log!E{R['t2'][X.T2[0]['id']][1]}", "either-or-rule", "cell-value",
  "Kept the rebooking contact date only in the booking centre log, keyed by NHS number and treatment function."),
 ("T3", "Policy 7.2 (PC-flagged pathways excluded from the 52-week figure) is struck through in every cell on the Access policy tab: it no longer applies (9.1: withdrawn text is struck through; 7.1: Board figures follow the national RTT return), so the PC-flagged long waiters still count. The draft Board summary's COUNTIFS still leave them out and a footnote reports them separately.",
  f"Excludes the PC-flagged pathways: total 52+ week waiters {A['T3'][2]} instead of {X.G_52}; Trauma & Orthopaedics {A['T3'][0]['110'][1]} instead of {g['110'][1]}.",
  f"Access policy!C{R['strike_row']}", "superseded-content", "cell-value",
  "Kept the withdrawn exclusion in the transcribed policy with every cell struck through, and left the draft Board summary's formulas and footnote applying it."),
 ("T4", "The signed week-39 validation sign-off, pasted as a picture on the Validation tab with no caption, records first definitive treatment at an independent sector provider for three open pathways whose PAS outcome has not been keyed: "
        + "; ".join(f"{p['id']} ({p['spec']}) treated {d(p['isp_date'])}" for p in X.T4) + ". Policy 5.4 stops the clock on the treatment date.",
  f"Leaves them open: Ophthalmology {A['T4'][0]['130'][0]} incomplete pathways instead of {g['130'][0]}; total incomplete {A['T4'][1]} instead of {X.G_N}.",
  R["pic"], "non-cell-fact", "embedded-image",
  "Pasted a scan of the signed sign-off on the Validation tab beside routine validation notes, with no cell repeating the pathways."),
 ("T5", "Three pathways appear twice on the PTL: a USER row and a MIGRATION row with the same NHS number, treatment function and clock start. Policy 6.5 counts one pathway per referral: "
        + "; ".join(f"{p['id']} and {dd['id']} ({p['spec']})" for p, dd in zip(X.T5, X.DUPS)) + ".",
  f"Counts both rows: ENT {A['T5'][0]['120'][0]} incomplete pathways instead of {g['120'][0]}; total incomplete {A['T5'][1]} instead of {X.G_N}.",
  f"PTL!A{R['t5'][X.T5[0]['id']][1]}", "dirty-data", "cell-value",
  "Let the PAS migration create a second pathway row for three referrals, with a different pathway ID and Created by = MIGRATION."),
 ("T6", "Two of the legacy-ID treatment outcomes carry a cell comment from the RTT Validation Lead (29/09/2026): keyed in error, the patient cancelled on the day and was not treated, clock still running. These pathways stay open: "
        + "; ".join(f"{p['id']} ({p['spec']})" for p in X.T6) + ".",
  f"Closes them on the outcome code: Ophthalmology {A['T6'][0]['130'][0]} incomplete pathways instead of {g['130'][0]}; Dermatology {A['T6'][0]['330'][1]} waiters at 52+ weeks instead of {g['330'][1]}.",
  f"Outcomes!E{R['t6'][X.T6[0]['id']][1]}", "decoy-value", "cell-comment",
  "Put the reversal only in a cell comment on the outcome code, with the code left as 30."),
]
TRAPS += [
 ("T7", "The Rebooking log lists a missed first appointment for three pathways, but PAS shows outcome 10 (first activity) attended before the missed date. The missed appointment was a later one, and policy 6.4 leaves the clock unchanged: "
        + "; ".join(f"{p['id']} ({p['spec']}) attended {d(p['attended'])}, missed {d(p['fdna'])}" for p in X.T7) + ".",
  f"Restarts these clocks: Urology {A['T7'][0]['101'][1]} waiters at 52+ weeks instead of {g['101'][1]}; total 52+ {A['T7'][2]} instead of {X.G_52}.",
  f"Outcomes!D{R['t7'][X.T7[0]['id']][1]}", "excluded-candidate", "cell-value",
  "Put three later DNAs in the booking centre's first-appointment log, with the earlier attended first activity only in the PAS outcome extract."),
 ("T8", "Four clock stops were keyed with two NHS number digits swapped, so they match no pathway on NHS number. Two proofs identify each one: the number fails its check digit, and patient, treatment function and clock start match exactly one open pathway whose NHS number has the same digits: "
        + "; ".join(f"{p['id']} ({p['spec']}) keyed as {p['bad_nhs']}" for p in X.T8) + ".",
  f"Leaves them open: Cardiology {A['T8'][0]['320'][0]} incomplete pathways instead of {g['320'][0]}; total incomplete {A['T8'][1]} instead of {X.G_N}.",
  f"Outcomes!B{R['t8'][X.T8[0]['id']][1]}", "format-and-other", "cell-value",
  "Swapped two neighbouring NHS number digits on four old-ID clock stops and left patient, treatment function and clock start correct."),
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
INC = {"110": "T8", "120": "T5", "130": "T4", "101": "T8", "330": "T6", "320": "T8", "502": "T4", "100": "T4"}
W52 = {"110": "T3", "120": "T3", "130": "T3", "101": "T7", "330": "T7", "320": "T3", "502": "T7", "100": "T2"}
for sc, nm in X.SPECS:
    add(f"States {nm} ({sc}) incomplete pathways as {g[sc][0]}.", INC[sc], "0")
    add(f"States {nm} ({sc}) waiters at 52 or more weeks as {g[sc][1]}.", W52[sc], "0")
add(f"States the total number of incomplete pathways as {X.G_N}.", "T1", "0")
add(f"States the total number of waiters at 52 or more weeks as {X.G_52}.", "T3", "0")
add(f"States the percentage of pathways waiting under 18 weeks as {X.G_18:.1f}%.", None, "0.05")
json.dump({"criteria": [c["text"] for c in crit]}, open(os.path.join(D, "rubric.json"), "w"), indent=2)
json.dump([{"text": c["text"], "type": c["type"], **({"trap": c["trap"]} if c["trap"] else {}), "tol": c["tol"]} for c in crit],
          open(os.path.join(D, "rubric_spec.json"), "w"), indent=0)

# ---------------- reference (golden) ----------------
under = sum(g[sc][2] for sc, _ in X.SPECS)
L = [f"Method. Started from the 948 open pathways on the PTL (PTL!A2:J{R['ptl_last']}) at the 30/09/2026 census ('Read me'!B4) and applied the access policy ('Access policy'!C{rr['4.1']}:C{rr['8.1']}). "
     "Waiting time is completed weeks from the clock start to the census (5.2). A clock stops on outcome 30, 32, 34, 35 or 36 dated on or before the census (5.3), matched to the PTL on NHS number and treatment function because the 1 July PAS migration re-issued pathway IDs. "
     "Treatment at an independent sector provider stops the clock (5.4). A first-appointment DNA restarts the clock on the rebooking contact date (6.3). Duplicates are counted once (6.5).", "",
     "- Clock stops keyed under old pathway IDs close " + "; ".join(f"{p['id']} ({p['spec']}, Outcomes!A{R['t1'][p['id']][1]}, outcome {p['stop_code']} on {d(p['stop_date'])})" for p in T1c) + ".",
     "- Not closed: the outcomes at " + " and ".join(f"Outcomes!E{R['t6'][p['id']][1]} ({p['id']}, {p['spec']})" for p in X.T6) + " carry the Validation Lead's comment that they were keyed in error and the clock is still running.",
     "- Closed by the signed sign-off (picture at Validation!E2): " + "; ".join(f"{p['id']} ({p['spec']}, treated {d(p['isp_date'])})" for p in X.T4) + ".",
     "- Duplicates counted once: " + "; ".join(f"{p['id']} and {dd['id']} ({p['spec']}, PTL!A{R['t5'][p['id']][0]} and PTL!A{R['t5'][p['id']][1]})" for p, dd in zip(X.T5, X.DUPS)) + ".",
     "- New clock starts from the Rebooking log take these below 52 weeks: " + "; ".join(f"{p['id']} ({p['spec']}, rebooked {d(p['rebook'])}, 'Rebooking log'!E{R['t2'][p['id']][1]})" for p in X.T2) + ".",
     f"- Policy 7.2 is struck through ('Access policy'!A{R['strike_row']}:C{R['strike_row']}), so the PC-flagged pathways at 52+ weeks are counted: " + ", ".join(p["id"] for p in X.T3 if X.weeks(p["start"]) >= 52) + ". Policy 9.1 says struck-through text is withdrawn, and 7.1 follows the national RTT return.",
     "- Clock stops keyed with swapped NHS digits also close " + "; ".join(f"{p['id']} ({p['spec']}, Outcomes!B{R['t8'][p['id']][1]} keyed as {p['bad_nhs']}, outcome {p['t8_code']} on {d(p['t8_date'])})" for p in X.T8) + ": patient, treatment function and clock start match one open pathway.",
     "- Clocks not restarted (6.4): " + "; ".join(f"{p['id']} ({p['spec']}) attended its first appointment on {d(p['attended'])} (Outcomes!D{R['t7'][p['id']][1]}), before the missed appointment on {d(p['fdna'])} ('Rebooking log'!D{R['t7'][p['id']][2]})" for p in X.T7) + ".",
     "", "Treatment function | Incomplete pathways | 52+ week waiters"]
for sc, nm in X.SPECS: L.append(f"{sc} {nm} | {g[sc][0]} | {g[sc][1]}")
L += ["", f"Total incomplete pathways: {X.G_N}", f"Total 52+ week waiters: {X.G_52}", f"Waiting under 18 weeks: {X.G_18:.1f}%", ""]
for sc, nm in X.SPECS: L.append(f"{nm} ({sc}) has {g[sc][0]} incomplete pathways and {g[sc][1]} waiters at 52 or more weeks.")
L.append(f"In total there are {X.G_N} incomplete pathways and {X.G_52} waiters at 52 or more weeks; {under} of the {X.G_N} pathways are under 18 weeks, which is {X.G_18:.1f}%.")
open(os.path.join(D, "reference.md"), "w").write("\n".join(L) + "\n")

# ---------------- trap test answer ----------------
T = ["Counted the PTL as extracted, matching outcomes on pathway ID, and left PC-flagged pathways out of the 52-week figure (policy 7.2), as the draft Board summary does.", "",
     "Treatment function | Incomplete pathways | 52+ week waiters"]
for sc, nm in X.SPECS: T.append(f"{sc} {nm} | {n[sc][0]} | {n[sc][1]}")
T += ["", f"Total incomplete pathways: {X.N_N}", f"Total 52+ week waiters: {X.N_52}", f"Waiting under 18 weeks: {X.N_18:.1f}%"]
open(os.path.join(D, "trap_answer.md"), "w").write("\n".join(T) + "\n")

# ---------------- steps ----------------
steps = [
 (1, "lookup", f"Access policy!C{rr['4.1']}:C{rr['8.1']}", "Counting rules: completed weeks to census; stop codes 30/32/34/35/36; ISP treatment stops the clock; DNA rebook restarts it; duplicates once."),
 (2, "lookup", f"Access policy!A{R['strike_row']}:C{R['strike_row']}", "Policy 7.2 (PC exclusion) is struck through - PC-flagged pathways count in the 52-week figure (9.1 explains struck text; 7.1 follows the national return)."),
 (3, "lookup", f"PTL!A2:J{R['ptl_last']}", "948 open pathways at census; Created by shows USER/MIGRATION; three migration duplicates."),
 (4, "lookup", f"Outcomes!A2:H{len(X.OUTC)+1}", "Clock stops on or before census, matched on NHS number + treatment function (legacy L- IDs after the 1 July migration); four have swapped NHS digits and match on patient, function and clock start."),
 (5, "lookup", f"Outcomes!E{R['t6'][X.T6[0]['id']][1]}, Outcomes!E{R['t6'][X.T6[1]['id']][1]}", "Comments: two legacy treatment outcomes keyed in error - pathways stay open."),
 (6, "lookup", "Validation!E2", "Picture: signed sign-off - three pathways treated at Harlow Vale before census; clocks stopped."),
 (7, "lookup", f"Rebooking log!A2:E{len(X.REBOOK)+1}", "First-appointment DNAs: new clock start = rebooking contact date (matched on NHS number + treatment function); three had already attended (outcome 10), so 6.4 applies and the clock is unchanged."),
 (8, "calculation", f"PTL!G2:H{R['ptl_last']}", f"Per treatment function: incomplete pathways and 52+ week waiters; totals {X.G_N} and {X.G_52}; under 18 weeks {under} / {X.G_N} = {X.G_18:.1f}%."),
]
with open(os.path.join(D, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows(steps)
json.dump({"rows": [{"1": str(s[0]), "2": s[1], "3": s[2], "4": s[3]} for s in steps]}, open(os.path.join(D, "annotation_spec.json"), "w"), indent=0)
json.dump({"combos": {"Category": "Extract with rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
           "multi": {"Where the decisive fact lives": ["A picture in the sheet"]}, "time": 4.4,
           "aiuse": "DRAFT for you to edit: I chose the scenario and traps; an AI assistant helped build the workbook data and the scanned sign-off image, and drafted the golden answer, rubric, steps and trap test answer from that design. I checked the figures against the workbook."},
          open(os.path.join(D, "labels_spec.json"), "w"), indent=1)
print("parts:", len(crit), "rubric lines,", len(TRAPS), "traps,", len(steps), "steps")
