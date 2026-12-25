"""Generate every text part of the task from design.py + refs.json (written by emit_xlsx.py), so figures, counts and
cell references cannot drift from the workbook."""
import os, json, csv, io
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "refs.json")))
G, T = X.GOLD, X.TRAP
S26 = R["stoprow26"]; S25 = R["stoprow25"]; TR = R["terms_rows"]; AX = R["ax_rows"]

def h(x): return "%.2f" % X.r2(x)
def a(x): return "%.2f" % X.r2(x * 100)
def gbp(d): return "{:,.2f}".format(X.money(d))
def row26(w, code, start=None):
    for e in X.EV26:
        if e["wtg"] == w and e["code"] == code and (start is None or e["start"] == start): return S26[e["id"]]
    raise KeyError((w, code))

# ------------------------------------------------------------- rubric (one line = one fact, in the answer table)
LINES = []   # (text, type, trap, mirror entry)
def tbl(w, col, val, trap):
    idx = {"Contractor hours": 0, "Excused hours": 1, "Availability (%)": 2}[col]
    shown = h(val) if col != "Availability (%)" else a(val)
    text = "The turbine table shows %s's %s as %s and no other figure for it." % (w, col, shown)
    skip = r"[^|\n]*\|\s*" * idx
    rx = r"(?im)^\|?\s*(?:\d+\s*\|\s*)?\**%s\**\s*\|\s*%s\**\s*([\d.,]+)" % (w, skip)
    LINES.append((text, "trap" if trap else "answer", trap, {"regex": rx, "value": float(shown), "tol": 0.01, "text": "%s %s %s" % (w, col, shown)}))

GW = G["wtg"]
tbl("WTG02", "Contractor hours", GW["WTG02"]["C"], "T1"); tbl("WTG02", "Availability (%)", GW["WTG02"]["A"], "T1")
tbl("WTG08", "Contractor hours", GW["WTG08"]["C"], "T1"); tbl("WTG08", "Availability (%)", GW["WTG08"]["A"], "T1")
tbl("WTG03", "Contractor hours", GW["WTG03"]["C"], "T2"); tbl("WTG03", "Excused hours", GW["WTG03"]["E"], "T2"); tbl("WTG03", "Availability (%)", GW["WTG03"]["A"], "T2")
tbl("WTG09", "Contractor hours", GW["WTG09"]["C"], "T2"); tbl("WTG09", "Availability (%)", GW["WTG09"]["A"], "T2")
tbl("WTG07", "Contractor hours", GW["WTG07"]["C"], "T3"); tbl("WTG07", "Availability (%)", GW["WTG07"]["A"], "T3")
tbl("WTG05", "Contractor hours", GW["WTG05"]["C"], "T4"); tbl("WTG05", "Availability (%)", GW["WTG05"]["A"], "T4")
tbl("WTG04", "Contractor hours", GW["WTG04"]["C"], "T5"); tbl("WTG04", "Excused hours", GW["WTG04"]["E"], "T5"); tbl("WTG04", "Availability (%)", GW["WTG04"]["A"], "T5")
tbl("WTG06", "Contractor hours", GW["WTG06"]["C"], "T5"); tbl("WTG06", "Availability (%)", GW["WTG06"]["A"], "T5")
tbl("WTG01", "Contractor hours", GW["WTG01"]["C"], "T6"); tbl("WTG10", "Contractor hours", GW["WTG10"]["C"], "T6")
NET = "{:,.3f}".format(G["net"])
LINES.append(("The answer shows annual net output as %s MWh and no other figure for it." % NET, "trap", "T7",
              {"regex": r"(?im)annual net output[^\n\d]*?([\d,]+\.\d+)", "value": G["net"], "tol": 0.001, "text": "Net output " + NET}))
LD = gbp(G["ld"])
LINES.append(("The final line shows availability LDs for the availability shortfall as GBP %s and no other figure for them." % LD, "answer", None,
              {"regex": r"(?im)availability LDs?[^\n\d]*?([\d,]+\.\d{2})", "value": float(X.money(G["ld"])), "tol": 0.01, "text": "LDs " + LD}))

# sanity: every line must fail on the all-traps-missed answer except the free ones
TW = T["wtg"]
for text, typ, trap, m in LINES:
    w = m["text"].split()[0]
    if trap is None or trap == "T7": continue
    if trap == "T6":   # met by a try that skips the log check; failed by one that checks the log in raw times
        alt = X.compute(X.ALL - {"T6"})["wtg"][w]
        assert abs(X.r2(alt["C"]) - m["value"]) > 0.011, ("T6 miss meets", text); continue
    col = m["text"].split(" ", 1)[1].rsplit(" ", 1)[0]
    tv = {"Contractor hours": X.r2(TW[w]["C"]), "Excused hours": X.r2(TW[w]["E"]), "Availability (%)": X.r2(TW[w]["A"] * 100)}[col]
    assert abs(tv - m["value"]) > 0.011, ("trap answer meets", text)
    # Halvard's statement must never meet a line either (it shows 1-dp availability only)
    if col == "Availability (%)": assert abs(X.r1(X.CANNUAL[w]["A"] * 100) - m["value"]) > 0.011, ("Halvard meets", text)

json.dump({"criteria": [l[0] for l in LINES]}, open(os.path.join(HERE, "rubric.json"), "w"), indent=1)
json.dump([dict(text=l[0], type=l[1], trap=(l[2][1:] if l[2] else None), tol="0.01") for l in LINES], open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1)
json.dump({"task": "Brannock Rigg 2026 availability LDs - %d lines" % len(LINES), "lines": [l[3] for l in LINES]},
          open(os.path.join(HERE, "mirror_score.json"), "w"), indent=1)

# ------------------------------------------------------------- golden + trap answer
def table(res):
    out = ["| WTG | Contractor hours | Excused hours | Availability (%) |", "|---|---|---|---|"]
    for w in X.WTGS:
        out.append("| %s | %s | %s | %s |" % (w, h(res[w]["C"]), h(res[w]["E"]), a(res[w]["A"])))
    return "\n".join(out)
gold = table(GW) + "\n\nContract availability: %s%%\n\nAnnual net output: %s MWh\n\nAvailability LDs: GBP %s\n" % (a(G["maa"]), NET, LD)
open(os.path.join(HERE, "reference.md"), "w").write(gold)
trap_ld = gbp(T["ld"]) if T["ld"] > 0 else "0.00"
trap = table(TW) + "\n\nContract availability: %s%%\n\nAnnual net output: %s MWh\n\nAvailability LDs: GBP %s\n" % (a(T["maa"]), "{:,.3f}".format(T["net"]), trap_ld)
open(os.path.join(HERE, "trap_answer.md"), "w").write(trap)
open(os.path.join(HERE, "golden_figures.json"), "w").write(json.dumps({"Availability LDs": float(X.money(G["ld"])), "Contract availability": X.r2(G["maa"] * 100)}))

# ------------------------------------------------------------- traps.csv
c601 = [e for e in X.EV26 if e["code"] == "C601"]
c601_h = {w: sum((e["end"] - e["start"]).total_seconds() / 3600 for e in c601 if e["wtg"] == w) for w in ("WTG02", "WTG08")}
t2 = [(w, c, s, e) for w, c, s, e in X.T2_EVENTS]
svc = {w: sum(hh + mm / 60 for _, hh, mm in X.SERVICE[w]) for w in ("WTG04", "WTG06")}
t3_25row = S25[[e for e in X.EV25 if e["code"] == X.T3_EVENT[1] and e["wtg"] == "WTG07" and e["start"] == X.T3_EVENT[2]][0]["id"]]
t3_h = (X.T3_EVENT[3] - X.Y0).total_seconds() / 3600
f530 = row26("WTG05", "F530"); g105 = row26("WTG05", "G105")
_g = [e for e in X.EV26 if e["wtg"] == "WTG05" and e["code"] == "G105"][0]
ov = (min(_g["end"], X.T4_FAULT[3]) - max(_g["start"], X.T4_FAULT[2])).total_seconds() / 3600
svc_rows = [S26[e["id"]] for e in X.EV26 if e["code"] == "M401" and e["wtg"] in ("WTG04", "WTG06")]
var2 = R["var2_row"]

def stop_cells(rows, col): return ["'Stop log 2026'!%s%d" % (col, r) for r in rows]
TRAPS = [
    dict(description=("Annex A lists code C601 (SCADA communication lost - turbine status unknown) as Excused, but the whole row "
                      "('Annex A codes' row %d) is struck through: Variation No. 2 revised Annex A from the 2026 Contract Year 'as marked up', "
                      "and the strike is that mark-up. With the row deleted, C601 is an unlisted code, which clause 4.2 allocates to the "
                      "Contractor. The live Allocation formula in the 2026 stop log still looks the code up in a range that includes the struck "
                      "row, so it shows Excused. C601 stops occur only on WTG02 (%s h) and WTG08 (%s h).") % (AX["C601"], h(c601_h["WTG02"]), h(c601_h["WTG08"])),
         wrong_answer="Treats C601 as Excused: WTG02 Contractor hours %s instead of %s, availability %s%% instead of %s%%; WTG08 Contractor hours %s instead of %s." % (
             h(X.compute(X.ALL - {"T1"})["wtg"]["WTG02"]["C"]), h(GW["WTG02"]["C"]), a(X.compute(X.ALL - {"T1"})["wtg"]["WTG02"]["A"]), a(GW["WTG02"]["A"]),
             h(X.compute(X.ALL - {"T1"})["wtg"]["WTG08"]["C"]), h(GW["WTG08"]["C"])),
         evidence_location="; ".join(["'Annex A codes'!C%d" % AX["C601"], "'Contract terms'!B%d" % TR["4.2"], "'Contract terms'!B%d" % var2]
                                     + stop_cells([S26[c601[0]["id"]]], "H")),
         trap_family="superseded-content", trap_answer_channel="cell-value",
         trap_plant_recipe="Kept the deleted C601 row in the Annex A table with its whole row struck through, and left the stop log's VLOOKUP range covering it."),
    dict(description=("Clause 4.4 makes a grid-coded stop Excused only where the grid operator's notifications record a disturbance at the Brannock Rigg "
                      "point of connection during the stop. Two grid-coded stops have no such notification: %s %s from %s (%s h) and %s %s from %s (%s h). "
                      "Each hit one turbine only while the other nine ran, and the only notifications near those dates are for other connection points "
                      "(Cairnhope, Lethen Burn). The work order register shows the actual causes: %s (%s) and %s (%s). Their hours are Contractor Hours. The genuine grid stops (14 March loss of mains, the 2 February and 30 June dips, "
                      "the 18 September frequency excursion) all match a Brannock notification.") % (
                          t2[0][0], t2[0][1], t2[0][2].strftime("%d %B %Y %H:%M"), h((t2[0][3] - t2[0][2]).total_seconds() / 3600),
                          t2[1][0], t2[1][1], t2[1][2].strftime("%d %B %Y %H:%M"), h((t2[1][3] - t2[1][2]).total_seconds() / 3600),
                          X.T2_WO["WTG03"][0], X.T2_WO["WTG03"][1].split(";")[0], X.T2_WO["WTG09"][0], X.T2_WO["WTG09"][1].split(";")[0]),
         wrong_answer="Excuses every grid code: WTG03 Contractor hours %s instead of %s and Excused hours %s instead of %s; WTG09 Contractor hours %s instead of %s." % (
             h(X.compute(X.ALL - {"T2"})["wtg"]["WTG03"]["C"]), h(GW["WTG03"]["C"]), h(X.compute(X.ALL - {"T2"})["wtg"]["WTG03"]["E"]), h(GW["WTG03"]["E"]),
             h(X.compute(X.ALL - {"T2"})["wtg"]["WTG09"]["C"]), h(GW["WTG09"]["C"])),
         evidence_location="; ".join(["'Contract terms'!B%d" % TR["4.4"], "'Stop log 2026'!C%d" % row26(t2[0][0], t2[0][1], t2[0][2]),
                                      "'Stop log 2026'!C%d" % row26(t2[1][0], t2[1][1], t2[1][2]),
                                      "'Work orders'!F%d" % R["worow"][X.T2_WO["WTG03"][0]], "'Work orders'!F%d" % R["worow"][X.T2_WO["WTG09"][0]]]),
         trap_family="either-or-rule", trap_answer_channel="cell-value",
         trap_plant_recipe="Logged two single-turbine stops under grid codes with no matching notification at the Brannock point of connection; put routine notifications for other connection points on the same dates."),
    dict(description=("WTG07's gearbox stop %s began on %s and ended on %s. It is in the 2025 stop log only, because the 2026 export lists stops "
                      "that start in 2026. Clause 4.6 counts the hours inside the Contract Year, so %s h from 00:00 on 1 January 2026 are Contractor Hours. "
                      "Halvard's own January figure for WTG07 is low for the same reason.") % (
                          X.T3_EVENT[1], X.T3_EVENT[2].strftime("%d %B %Y %H:%M"), X.T3_EVENT[3].strftime("%d %B %Y %H:%M"), h(t3_h)),
         wrong_answer="Uses the 2026 stop log only: WTG07 Contractor hours %s instead of %s, availability %s%% instead of %s%%." % (
             h(X.compute(X.ALL - {"T3"})["wtg"]["WTG07"]["C"]), h(GW["WTG07"]["C"]), a(X.compute(X.ALL - {"T3"})["wtg"]["WTG07"]["A"]), a(GW["WTG07"]["A"])),
         evidence_location="; ".join(["'Stop log 2025'!B%d" % t3_25row, "'Stop log 2025'!F%d" % t3_25row, "'Contract terms'!B%d" % TR["4.6"]]),
         trap_family="hidden-member", trap_answer_channel="cell-value",
         trap_plant_recipe="A stop that started in December 2025 and ran into January 2026 sits only in last year's export; the current year's export is filtered on start time."),
    dict(description=("WTG05's converter fault (F530, %s to %s) overlaps the site-wide loss of mains (G105, %s to %s), which the grid operator "
                      "notified, so the loss of mains is Excused. Clause 4.5 counts each hour once and gives the overlapping %s h to Excused. "
                      "Summing both durations counts the overlap twice, once as Contractor and once as Excused.") % (
                          X.T4_FAULT[2].strftime("%d %B %Y %H:%M"), X.T4_FAULT[3].strftime("%d %B %Y %H:%M"),
                          _g["start"].strftime("%d %B %Y %H:%M"), _g["end"].strftime("%H:%M"), h(ov)),
         wrong_answer="Adds both stops in full: WTG05 Contractor hours %s instead of %s, availability %s%% instead of %s%%." % (
             h(X.compute(X.ALL - {"T4"})["wtg"]["WTG05"]["C"]), h(GW["WTG05"]["C"]), a(X.compute(X.ALL - {"T4"})["wtg"]["WTG05"]["A"]), a(GW["WTG05"]["A"])),
         evidence_location="; ".join(["'Contract terms'!B%d" % TR["4.5"], "'Stop log 2026'!F%d" % f530, "'Stop log 2026'!E%d" % g105]),
         trap_family="aggregation", trap_answer_channel="cell-value",
         trap_plant_recipe="Let one turbine's fault run through a site-wide outage, as the SCADA export records overlapping stops separately."),
    dict(description=("Annex A allocates scheduled service (M401) as Excused, and the stop log's Allocation column shows Excused on every service, but "
                      "clause 4.3(b) excuses only 40 hours per WTG per Contract Year. WTG04's two services total %s h and WTG06's %s h; the hours over 40 "
                      "(%s and %s) are Contractor Hours. Every other turbine is under 40.") % (h(svc["WTG04"]), h(svc["WTG06"]), h(svc["WTG04"] - 40), h(svc["WTG06"] - 40)),
         wrong_answer="Excuses all scheduled service: WTG04 Contractor hours %s instead of %s and Excused hours %s instead of %s; WTG06 Contractor hours %s instead of %s." % (
             h(X.compute(X.ALL - {"T5"})["wtg"]["WTG04"]["C"]), h(GW["WTG04"]["C"]), h(X.compute(X.ALL - {"T5"})["wtg"]["WTG04"]["E"]), h(GW["WTG04"]["E"]),
             h(X.compute(X.ALL - {"T5"})["wtg"]["WTG06"]["C"]), h(GW["WTG06"]["C"])),
         evidence_location="; ".join(["'Contract terms'!B%d" % TR["4.3"]] + stop_cells(svc_rows[:2], "G")),
         trap_family="formula-semantics", trap_answer_channel="cell-value",
         trap_plant_recipe="The lookup table and the live Allocation formula show Excused for every service; only the clause caps it."),
]
GL_JUN = None
import sys; sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra")); import openpyxl
_wb = openpyxl.load_workbook(os.path.join(HERE, "workbook.xlsx"), read_only=True)
_gl = _wb["Grid operator log"]
for i, row in enumerate(_gl.iter_rows(min_row=5, values_only=True), 5):
    if row[1] == X.POC and row[3] == X.to_local(X.DIP_JUN[0]): GL_JUN = i
    if row[1] == X.POC and row[3] == X.to_local(X.FREQ_SEP[0]): GL_SEP = i
t6m = X.compute(X.ALL - {"T6"})["wtg"]
TRAPS.append(dict(
    description=("The SCADA stop logs are in UTC, but the grid operator log shows UK local time (its header says so), which is BST, one hour ahead, "
                 "from 29 March to 25 October 2026. The 30 June voltage dip shows as %s local (%s UTC) and the 18 September frequency "
                 "excursion as %s local (%s UTC). Compared in UTC they match the grid stops on WTG01, WTG10 (30 June) and WTG06 (18 September), so "
                 "those stops are Excused under clause 4.4. Checking clause 4.4 on the raw times finds no event and moves them to Contractor Hours.") % (
                     X.to_local(X.DIP_JUN[0]).strftime("%H:%M"), X.DIP_JUN[0].strftime("%H:%M"), X.to_local(X.FREQ_SEP[0]).strftime("%H:%M"), X.FREQ_SEP[0].strftime("%H:%M")),
    wrong_answer="Compares the grid log's local times with UTC stops: WTG01 availability %s%% instead of %s%%, WTG10 %s%% instead of %s%%, WTG06 Contractor hours %s instead of %s." % (
        a(t6m["WTG01"]["A"]), a(GW["WTG01"]["A"]), a(t6m["WTG10"]["A"]), a(GW["WTG10"]["A"]), h(t6m["WTG06"]["C"]), h(GW["WTG06"]["C"])),
    evidence_location="; ".join(["'Grid operator log'!A2", "'Grid operator log'!D%d" % GL_JUN, "'Grid operator log'!D%d" % GL_SEP]),
    trap_family="unit-or-basis", trap_answer_channel="cell-value",
    trap_plant_recipe="Kept the grid operator portal's local-time stamps (BST in summer) beside SCADA exports in UTC; only the tab headers state the time basis."))
mr = R["meter"]
re_rows = {k: v for k, v in mr.items() if k.count("-") == 2}
TRAPS.append(dict(
    description=("The revenue meter tab lists one row per month from the settlement agent's monthly reports, then three later settlement runs re-posted "
                 "at the end of 2026 (%s). Each later run restates the whole month's volumes and replaces the earlier run, so Annual Net Output uses the "
                 "latest run for each month: %s MWh. Adding every 2026 row counts those three months twice (%s MWh); Halvard's statement uses the earlier "
                 "runs (%s MWh).") % (", ".join("%s %s" % (k.split("-")[2], ["January","February","March","April","May","June","July","August","September","October","November","December"][int(k.split("-")[1]) - 1]) for k in re_rows),
                                     NET, "{:,.3f}".format(X.net_all_rows(2026)), "{:,.3f}".format(X.net_first(2026))),
    wrong_answer="Sums every 2026 meter row: annual net output %s MWh instead of %s; LDs GBP %s instead of %s." % (
        "{:,.3f}".format(X.net_all_rows(2026)), NET, gbp(X.compute(X.ALL - {"T7"})["ld"]), LD),
    evidence_location="; ".join(["'Revenue meter'!A3"] + ["'Revenue meter'!C%d" % v for v in re_rows.values()]),
    trap_family="decoy-value", trap_answer_channel="cell-value",
    trap_plant_recipe="Appended the reconciliation runs received after the monthly reports below December, with the run label as the only difference."))
buf = io.StringIO(); wcsv = csv.DictWriter(buf, fieldnames=list(TRAPS[0].keys()), quoting=csv.QUOTE_MINIMAL)
wcsv.writeheader(); [wcsv.writerow(t) for t in TRAPS]
open(os.path.join(HERE, "traps.csv"), "w").write(buf.getvalue())
n_ev = sum(len(t["evidence_location"].split("; ")) for t in TRAPS)
assert n_ev <= 25, n_ev

# ------------------------------------------------------------- steps (annotation)
STEPS = [
    ("lookup", "'Contract terms'!B%d" % TR["4.1"], "Availability per WTG = (8,760 - Contractor Hours - Excused Hours) / (8,760 - Excused Hours); Contract Availability = mean of the ten (4.7); guarantee 97.0%, LD rate GBP 55.00/MWh (4.8-4.10)."),
    ("lookup", "'Annex A codes'!A%d" % AX["C601"], "Annex A as revised by Variation No. 2: the C601 row is struck through (deleted), so C601 is unlisted and Contractor under 4.2."),
    ("calculation", "'Stop log 2026'!G5", "Classify every 2026 stop by Annex A (not the Allocation column, which still includes the struck row) and sum hours per WTG."),
    ("lookup", "'Grid operator log'!A2", "Grid log times are UK local time (BST from 29 March to 25 October); convert to UTC before comparing with the stop log."),
    ("lookup", "'Grid operator log'!B5", "Check each grid-coded stop against Brannock Rigg notifications (4.4): WTG03 7 August and WTG09 11 November have none, and their work orders show converter failures, so they are Contractor Hours. The 30 June and 18 September stops match once converted."),
    ("lookup", "'Stop log 2025'!F%d" % t3_25row, "WTG07's F520 stop from 18 December 2025 runs to 6 January 2026: %s h fall in the Contract Year (4.6)." % h(t3_h)),
    ("calculation", "'Stop log 2026'!E%d" % f530, "WTG05: the converter fault overlaps the 14 March loss of mains; the %s h overlap counts once, as Excused (4.5)." % h(ov)),
    ("calculation", "'Contract terms'!B%d" % TR["4.3"], "Scheduled service is Excused up to 40 h per WTG: WTG04 %s h and WTG06 %s h are over by %s and %s h, which become Contractor Hours." % (h(svc["WTG04"]), h(svc["WTG06"]), h(svc["WTG04"] - 40), h(svc["WTG06"] - 40))),
    ("calculation", "'Revenue meter'!F5", "Annual Net Output 2026 = latest settlement run per month (the three re-posted runs replace their months) = %s MWh." % NET),
    ("calculation", "'Contract terms'!B%d" % TR["4.9"], "Contract Availability %s%%; LDs = (97%% - CA) x 55.00 x %s / CA = GBP %s (below the 25%% cap)." % (a(G["maa"]), "{:,.3f}".format(G["net"]), LD)),
]
buf = io.StringIO(); ws = csv.writer(buf); ws.writerow(["step", "kind", "location", "detail"])
for i, s in enumerate(STEPS, 1): ws.writerow([i] + list(s))
open(os.path.join(HERE, "annotation.csv"), "w").write(buf.getvalue())

labels = {"title": "Brannock Rigg 2026 availability LDs", "domain": "energy",
          "combos": {"Category": "Extract with rules", "Workbook type": "System-Of-Record", "Kind of task": "Structured-Report", "Main ask": "Compute"},
          "multi": {"Where the decisive fact lives": ["A strikethrough or other formatting", "Cell-Value"]},
          "time": json.load(open(os.path.join(HERE, "labels_spec.json"))).get("time") if os.path.exists(os.path.join(HERE, "labels_spec.json")) else None,
          "aiuse": "DRAFT for you to edit: I used an AI assistant to research real wind availability disputes, design the traps, and generate the workbook, the golden answer, the rubric and the trap answer from one script."}
json.dump(labels, open(os.path.join(HERE, "labels_spec.json"), "w"), indent=1)
print("lines", len(LINES), "evidence refs", n_ev)
print(gold); print(trap)
