"""Generate every text part of the task from design.py + refs.json (written by emit_xlsx.py), so figures, counts and
cell references cannot drift from the workbook."""
import os, json, csv, io
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, "refs.json")))
G, T = X.GOLD, X.compute(X.ALL - {"T1", "T8", "T13"})   # trap test: right on the easy traps, falls for the hard ones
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
for _w in ("WTG02", "WTG08", "WTG12"):
    tbl(_w, "Contractor hours", GW[_w]["C"], "T1"); tbl(_w, "Excused hours", GW[_w]["E"], "T1"); tbl(_w, "Availability (%)", GW[_w]["A"], "T1")
tbl("WTG07", "Excused hours", GW["WTG07"]["E"], "T1"); tbl("WTG07", "Availability (%)", GW["WTG07"]["A"], "T1")
tbl("WTG03", "Contractor hours", GW["WTG03"]["C"], "T2")
tbl("WTG07", "Contractor hours", GW["WTG07"]["C"], "T3")
tbl("WTG05", "Contractor hours", GW["WTG05"]["C"], "T4"); tbl("WTG05", "Excused hours", GW["WTG05"]["E"], "T8"); tbl("WTG05", "Availability (%)", GW["WTG05"]["A"], "T8")
tbl("WTG09", "Excused hours", GW["WTG09"]["E"], "T8"); tbl("WTG09", "Availability (%)", GW["WTG09"]["A"], "T8")
tbl("WTG04", "Contractor hours", GW["WTG04"]["C"], "T5")
tbl("WTG06", "Contractor hours", GW["WTG06"]["C"], "T10")
tbl("WTG01", "Contractor hours", GW["WTG01"]["C"], "T6")
tbl("WTG10", "Contractor hours", GW["WTG10"]["C"], "T8"); tbl("WTG10", "Excused hours", GW["WTG10"]["E"], "T8"); tbl("WTG10", "Availability (%)", GW["WTG10"]["A"], "T8")
tbl("WTG11", "Contractor hours", GW["WTG11"]["C"], "T9")
tbl("WTG04", "Excused hours", GW["WTG04"]["E"], "T12")
tbl("WTG06", "Excused hours", GW["WTG06"]["E"], "T12")
for _w in ("WTG01", "WTG03"): tbl(_w, "Excused hours", GW[_w]["E"], "T13"); tbl(_w, "Availability (%)", GW[_w]["A"], "T13")
NET = "{:,.3f}".format(G["net"])
LINES.append(("The answer shows annual net output as %s MWh and no other figure for it." % NET, "trap", "T7",
              {"regex": r"(?im)annual net output[^\n\d]*?([\d,]+\.\d+)", "value": G["net"], "tol": 0.001, "text": "Net output " + NET}))
CA = a(G["maa"])
LINES.append(("The answer shows contract availability as %s%% and no other figure for it." % CA, "answer", None,
              {"regex": r"(?im)contract availability[^\n\d]*?([\d.]+)\s*%", "value": float(CA), "tol": 0.01, "text": "Contract availability " + CA}))
LD = gbp(G["ld"])
LINES.append(("The final line shows availability LDs for the availability shortfall as GBP %s and no other figure for them." % LD, "answer", None,
              {"regex": r"(?im)availability LDs?[^\n\d]*?([\d,]+\.\d{2})", "value": float(X.money(G["ld"])), "tol": 0.01, "text": "LDs " + LD}))

TW = T["wtg"]
# sanity: missing a line's own trap must fail that line; Halvard's figures must never meet a line
for text, typ, trap, m in LINES:
    if trap is None or trap == "T7": continue
    w = m["text"].split()[0]; col = m["text"].split(" ", 1)[1].rsplit(" ", 1)[0]
    alt = X.compute(X.ALL - {trap})["wtg"][w]
    tv = {"Contractor hours": X.r2(alt["C"]), "Excused hours": X.r2(alt["E"]), "Availability (%)": X.r2(alt["A"] * 100)}[col]
    assert abs(tv - m["value"]) > 0.011, ("missing %s still meets" % trap, text)
    if col == "Availability (%)": assert abs(X.r1(X.CANNUAL[w]["A"] * 100) - m["value"]) > 0.011, ("Halvard meets", text)
for t in sorted(X.ALL):
    c = X.compute(X.ALL - {t}); lost = []
    for text, typ, trap, m in LINES:
        w = m["text"].split()[0]
        if w in X.WTGS:
            col = m["text"].split(" ", 1)[1].rsplit(" ", 1)[0]
            v = {"Contractor hours": X.r2(c["wtg"][w]["C"]), "Excused hours": X.r2(c["wtg"][w]["E"]), "Availability (%)": X.r2(c["wtg"][w]["A"] * 100)}[col]
        elif w == "Net": v = c["net"]
        elif w == "Contract": v = X.r2(c["maa"] * 100)
        else: v = float(X.money(c["ld"]))
        if abs(v - m["value"]) > m["tol"] + 1e-9: lost.append(LINES.index((text, typ, trap, m)) + 1)
    print("miss only %s loses lines %s (%d of %d)" % (t, lost, len(lost), len(LINES)))

json.dump({"criteria": [l[0] for l in LINES]}, open(os.path.join(HERE, "rubric.json"), "w"), indent=1)
json.dump([dict(text=l[0], type=l[1], trap=({"T12": "11", "T13": "12"}.get(l[2], l[2][1:]) if l[2] else None), tol=("0.001" if l[2] == "T7" else "0.01")) for l in LINES], open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1)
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
c601_h = {w: sum((e["end"] - e["start"]).total_seconds() / 3600 for e in c601 if e["wtg"] == w) for w in ("WTG02", "WTG08", "WTG12", "WTG07")}
t2 = [(w, c, s, e) for w, c, s, e in X.T2_EVENTS]
svc = {w: sum(hh + mm / 60 for _, hh, mm in X.SERVICE[w]) for w in X.WTGS}
AL = int(X.ALLOW_M401); OVER = [w for w in X.WTGS if svc[w] > AL + 1e-9]
OVER_TXT = ", ".join("%s %s h (%s h over)" % (w, h(svc[w]), h(svc[w] - AL)) for w in OVER)
VAR4_ROW = R["var2_row"] + 2; HS_COL_ROW = 5 + X.WTGS.index("WTG04")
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
                      "row, so it shows Excused. C601 stops occur only on WTG02 (%s h), WTG08 (%s h), WTG12 (%s h) and WTG07 (%s h).") % (AX["C601"], h(c601_h["WTG02"]), h(c601_h["WTG08"]), h(c601_h["WTG12"]), h(c601_h["WTG07"])),
         wrong_answer="Treats C601 as Excused: WTG02 Contractor hours %s instead of %s, availability %s%% instead of %s%%; WTG08 Contractor hours %s instead of %s." % (
             h(X.compute(X.ALL - {"T1"})["wtg"]["WTG02"]["C"]), h(GW["WTG02"]["C"]), a(X.compute(X.ALL - {"T1"})["wtg"]["WTG02"]["A"]), a(GW["WTG02"]["A"]),
             h(X.compute(X.ALL - {"T1"})["wtg"]["WTG08"]["C"]), h(GW["WTG08"]["C"])),
         evidence_location="; ".join(["'Annex A codes'!C%d" % AX["C601"], "'Contract terms'!B%d" % var2]),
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
         evidence_location="; ".join(["'Stop log 2026'!C%d" % row26(t2[0][0], t2[0][1], t2[0][2]),
                                      "'Work orders'!F%d" % R["worow"][X.T2_WO["WTG03"][0]]]),
         trap_family="either-or-rule", trap_answer_channel="cell-value",
         trap_plant_recipe="Logged two single-turbine stops under grid codes with no matching notification at the Brannock point of connection; put routine notifications for other connection points on the same dates."),
    dict(description=("WTG07's gearbox stop %s began on %s and ended on %s. It is in the 2025 stop log only, because the 2026 export lists stops "
                      "that start in 2026. Clause 4.6 counts the hours inside the Contract Year, so %s h from 00:00 on 1 January 2026 are Contractor Hours. "
                      "Halvard's own January figure for WTG07 is low for the same reason.") % (
                          X.T3_EVENT[1], X.T3_EVENT[2].strftime("%d %B %Y %H:%M"), X.T3_EVENT[3].strftime("%d %B %Y %H:%M"), h(t3_h)),
         wrong_answer="Uses the 2026 stop log only: WTG07 Contractor hours %s instead of %s, availability %s%% instead of %s%%." % (
             h(X.compute(X.ALL - {"T3"})["wtg"]["WTG07"]["C"]), h(GW["WTG07"]["C"]), a(X.compute(X.ALL - {"T3"})["wtg"]["WTG07"]["A"]), a(GW["WTG07"]["A"])),
         evidence_location="; ".join(["'Stop log 2025'!B%d" % t3_25row, "'Stop log 2025'!F%d" % t3_25row]),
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
                      "clause 4.3(b) caps excused service per WTG per Contract Year (%d hours as varied). WTG04's two services total %s h, so %s h are Contractor Hours.") % (AL, h(svc["WTG04"]), h(svc["WTG04"] - AL)),
         wrong_answer="Excuses all scheduled service: WTG04 Contractor hours %s instead of %s and Excused hours %s instead of %s." % (
             h(X.compute(X.ALL - {"T5"})["wtg"]["WTG04"]["C"]), h(GW["WTG04"]["C"]), h(X.compute(X.ALL - {"T5"})["wtg"]["WTG04"]["E"]), h(GW["WTG04"]["E"])),
         evidence_location="; ".join(["'Contract terms'!B%d" % TR["4.3"]] + stop_cells(svc_rows[:1], "G")),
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
    if row[1] == X.POC and row[3] == X.to_local(X.DIP_AUG[0]): GL_AUG = i
    if row[1] == X.POC and row[3] == X.to_local(X.DIP_JUN2[0]): GL_JUN2 = i
t6m = X.compute(X.ALL - {"T6"})["wtg"]
TRAPS.append(dict(
    description=("The SCADA stop logs are in UTC, but the grid operator log shows UK local time (its header says so), which is BST, one hour ahead, "
                 "from 29 March to 25 October 2026. WTG01 tripped on three summer grid events: the 30 June voltage dip (shown %s local, %s UTC), the "
                 "19 August dip (shown %s, %s UTC) and the 18 September frequency excursion (shown %s, %s UTC). Each WTG01 stop ends before the "
                 "local-time stamp, so a check of clause 4.4 on the raw times finds no event and moves them to Contractor Hours; in UTC they match and are Excused.") % (
                     X.to_local(X.DIP_JUN[0]).strftime("%H:%M"), X.DIP_JUN[0].strftime("%H:%M"), X.to_local(X.DIP_AUG[0]).strftime("%H:%M"), X.DIP_AUG[0].strftime("%H:%M"),
                     X.to_local(X.FREQ_SEP[0]).strftime("%H:%M"), X.FREQ_SEP[0].strftime("%H:%M")),
    wrong_answer="Compares the grid log's local times with UTC stops: WTG01 Contractor hours %s instead of %s, Excused hours %s instead of %s, availability %s%% instead of %s%%." % (
        h(t6m["WTG01"]["C"]), h(GW["WTG01"]["C"]), h(t6m["WTG01"]["E"]), h(GW["WTG01"]["E"]), a(t6m["WTG01"]["A"]), a(GW["WTG01"]["A"])),
    evidence_location="; ".join(["'Grid operator log'!A2", "'Grid operator log'!D%d" % GL_JUN]),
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
    evidence_location="; ".join(["'Revenue meter'!C%d" % v for v in list(re_rows.values())[:2]]),
    trap_family="decoy-value", trap_answer_channel="cell-value",
    trap_plant_recipe="Appended the reconciliation runs received after the monthly reports below December, with the run label as the only difference."))
t8s = [e for e in X.EV26 if "shown" in e]; t8m = X.compute(X.ALL - {"T8"})["wtg"]
for i, row in enumerate(_gl.iter_rows(min_row=5, values_only=True), 5):
    if row[1] == X.POC and row[3] == X.to_local(X.DIP_JUL3[0]): GL_JUL3 = i
def _sw(e): return "%s (%s, G101) is shown as %s to %s but is really %s to %s UTC" % (e["id"], e["wtg"], e["shown"][0].strftime("%d %B %Y %H:%M"), e["shown"][1].strftime("%H:%M"), e["start"].strftime("%d %B %Y %H:%M"), e["end"].strftime("%H:%M"))
TRAPS.append(dict(
    description=("Three grid-coded stops were exported with day and month swapped on both timestamps, so their durations still look right: %s. "
                 "Each has a CMMS site reset after a grid voltage dip on the same turbine dated with day and month the other way round, and the grid operator log records a voltage dip at "
                 "Brannock Rigg at each real start (%s). Nothing is logged at Brannock on the written dates. Corrected, all three match a dip and are Excused "
                 "under clause 4.4; read as written, none has an event and all become Contractor Hours.") % (
                     "; ".join(_sw(e) for e in sorted(t8s, key=lambda e: e["start"])),
                     ", ".join("%s %s local = %s UTC" % (d[0].strftime("%d %B"), X.to_local(d[0]).strftime("%H:%M"), d[0].strftime("%H:%M")) for d in (X.DIP_APR9, X.DIP_JUN2, X.DIP_JUL3))),
    wrong_answer="Reads the three stops at their written dates: WTG10 Contractor hours %s instead of %s, Excused hours %s instead of %s, availability %s%% instead of %s%%; WTG05 Excused hours %s instead of %s; WTG09 Excused hours %s instead of %s." % (
        h(t8m["WTG10"]["C"]), h(GW["WTG10"]["C"]), h(t8m["WTG10"]["E"]), h(GW["WTG10"]["E"]), a(t8m["WTG10"]["A"]), a(GW["WTG10"]["A"]), h(t8m["WTG05"]["E"]), h(GW["WTG05"]["E"]), h(t8m["WTG09"]["E"]), h(GW["WTG09"]["E"])),
    evidence_location="; ".join(["'Stop log 2026'!E%d" % S26[e["id"]] for e in t8s if e["wtg"] == "WTG10"] + ["'Grid operator log'!D%d" % GL_JUN2]),
    trap_family="dirty-data", trap_answer_channel="cell-value",
    trap_plant_recipe="Swapped day and month on both timestamps of two grid stops, so their durations still agree; the event ID order and the grid log prove the real dates."))
t9m = X.compute(X.ALL - {"T9"})["wtg"]["WTG11"]; t9h = (X.T9_STOP[3] - X.T9_STOP[2]).total_seconds() / 3600
TRAPS.append(dict(
    description=("Work order %s on WTG11 (main bearing replaced using a mobile crane) ran from %s to %s; a main bearing cannot be changed with the "
                 "rotor turning, so the WTG was out of service throughout. The 2026 stop log has no row for it: SCADA did not record the stop. Clause 4.2 counts a period in which the "
                 "WTG was not available to generate whether or not SCADA recorded it, and a main bearing exchange is a Contractor cause, so its %s h are "
                 "Contractor Hours. Halvard's statement leaves it out, like the stop log.") % (
                     X.T9_WO[0], X.T9_STOP[2].strftime("%d %B %Y %H:%M"), X.T9_STOP[3].strftime("%d %B %Y %H:%M"), h(t9h)),
    wrong_answer="Uses the stop log only: WTG11 Contractor hours %s instead of %s, availability %s%% instead of %s%%." % (
        h(t9m["C"]), h(GW["WTG11"]["C"]), a(t9m["A"]), a(GW["WTG11"]["A"])),
    evidence_location="; ".join(["'Work orders'!F%d" % R["worow"][X.T9_WO[0]], "'Contract terms'!B%d" % TR["4.2"]]),
    trap_family="withheld-figure", trap_answer_channel="cell-value",
    trap_plant_recipe="Left a long corrective job out of the SCADA stop export, as happens when the turbine's communications are down; only the work-order register records it."))
t10m = X.compute(X.ALL - {"T10"})["wtg"]["WTG06"]; t10 = [e for e in X.EV26 if e["wtg"] == "WTG06" and e["code"] == "O301" and e["start"] == X.T10_STOP[2]][0]
req = [q for q in X.OWNER_REQ if q[0] == "OR-26-011"][0]
TRAPS.append(dict(
    description=("Clause 4.3(c) excuses an Owner-requested stop (O301) only for the period of the Owner's written request. WTG06's O301 stop %s runs from %s to %s "
                 "(%s h), but the only written request for WTG06, %s (%s), covers %s to %s. The requests are on the 'Owner requests' sheet, which is hidden. "
                 "So %s h are Excused and the other %s h are Contractor Hours. The other O301 stops (the 9 June substation outage, WTG09 on 24 March, WTG12 on "
                 "8 September) fall inside their requests.") % (
                     t10["id"], t10["start"].strftime("%d %B %Y %H:%M"), t10["end"].strftime("%d %B %Y %H:%M"), h((t10["end"] - t10["start"]).total_seconds() / 3600),
                     req[0], req[5], req[2].strftime("%d %B %Y %H:%M"), req[3].strftime("%H:%M"), h((req[3] - req[2]).total_seconds() / 3600),
                     h((t10["end"] - t10["start"]).total_seconds() / 3600 - (req[3] - req[2]).total_seconds() / 3600)),
    wrong_answer="Excuses the whole O301 stop: WTG06 Contractor hours %s instead of %s, Excused hours %s instead of %s, availability %s%% instead of %s%%." % (
        h(t10m["C"]), h(GW["WTG06"]["C"]), h(t10m["E"]), h(GW["WTG06"]["E"]), a(t10m["A"]), a(GW["WTG06"]["A"])),
    evidence_location="; ".join(["'Stop log 2026'!F%d" % S26[t10["id"]], "'Owner requests'!D%d" % R["orrow"][req[0]], "'Contract terms'!B%d" % TR["4.3"]]),
    trap_family="hidden-state", trap_answer_channel="hidden-sheet",
    trap_plant_recipe="Kept the owner's written stop requests on a hidden sheet that the tab guide does not list; one O301 stop runs three days past its request."))
t12m = X.compute(X.ALL - {"T12"})["wtg"]
TRAPS.append(dict(
    description="T12 placeholder",
    wrong_answer="Applies the transcribed 40-hour allowance: WTG04 Contractor hours %s instead of %s and Excused hours %s instead of %s; WTG06 Excused hours %s instead of %s; WTG09 Contractor hours %s instead of %s." % (
        h(t12m["WTG04"]["C"]), h(GW["WTG04"]["C"]), h(t12m["WTG04"]["E"]), h(GW["WTG04"]["E"]), h(t12m["WTG06"]["E"]), h(GW["WTG06"]["E"]), h(t12m["WTG09"]["C"]), h(GW["WTG09"]["C"])),
    evidence_location="'Contract terms'!B%d" % VAR4_ROW,
    trap_family="wrong-source", trap_answer_channel="cell-comment",
    trap_plant_recipe="placeholder"))
t13m = X.compute(X.ALL - {"T13"})["wtg"]
_t13 = [e for e in X.EV26 if e.get("t13")]
_t13fix = {w: R["worow"][X.T13_FIX[w][0]] for w in ("WTG01", "WTG03")}
def _t13h(w): return sum((e["end"] - e["start"]).total_seconds() / 3600 for e in _t13 if e["wtg"] == w)
TRAPS.append(dict(
    description="T13 placeholder",
    wrong_answer="Excuses the single-turbine high-wind stops: WTG01 Excused hours %s instead of %s, availability %s%% instead of %s%%; WTG03 Excused hours %s instead of %s, availability %s%% instead of %s%%." % (
        h(t13m["WTG01"]["E"]), h(GW["WTG01"]["E"]), a(t13m["WTG01"]["A"]), a(GW["WTG01"]["A"]), h(t13m["WTG03"]["E"]), h(GW["WTG03"]["E"]), a(t13m["WTG03"]["A"]), a(GW["WTG03"]["A"])),
    evidence_location="; ".join(["'Stop log 2026'!C%d" % S26[[e for e in _t13 if e["wtg"] == "WTG03"][0]["id"]], "'Work orders'!F%d" % _t13fix["WTG03"]]),
    trap_family="excluded-candidate", trap_answer_channel="cell-value",
    trap_plant_recipe="placeholder"))
buf = io.StringIO(); wcsv = csv.DictWriter(buf, fieldnames=list(TRAPS[0].keys()), quoting=csv.QUOTE_MINIMAL)
wcsv.writeheader(); [wcsv.writerow(t) for t in TRAPS]
open(os.path.join(HERE, "traps.csv"), "w").write(buf.getvalue())
n_ev = sum(len(t["evidence_location"].split("; ")) for t in TRAPS)
assert n_ev <= 25, n_ev

# ------------------------------------------------------------- steps (annotation)
STEPS = [
    ("lookup", "'Contract terms'!B%d" % TR["4.1"], "Availability per WTG = (8,760 - Contractor Hours - Excused Hours) / (8,760 - Excused Hours); Contract Availability = mean of the twelve WTG availabilities, unrounded (4.7); guarantee 97.0%, LD rate GBP 55.00/MWh (4.8-4.10)."),
    ("lookup", "'Annex A codes'!A%d" % AX["C601"], "Annex A as revised by Variation No. 2: the C601 row is struck through (deleted), so C601 is unlisted and Contractor under 4.2."),
    ("calculation", "'Stop log 2026'!G5", "Classify every 2026 stop by Annex A (not the Allocation column, which still includes the struck row) and sum hours per WTG."),
    ("lookup", "'Grid operator log'!A2", "Grid log times are UK local time (BST from 29 March to 25 October); convert to UTC before comparing with the stop log."),
    ("lookup", "'Work orders'!F%d" % R["worow"][[e for e in X.EV26 if "shown" in e][0]["reset_wo"]], "Three G101 stops have no Brannock grid event on their written dates. For each, a CMMS site reset after a grid voltage dip on the same turbine and the grid log's Brannock dip share the same time on a date with day and month the other way round (9 April, 2 June, 3 July). Clause 4.2 corrects the mis-entered timestamps, so the stops are Excused."),
    ("lookup", "'Grid operator log'!B5", "Check each grid-coded stop against Brannock Rigg notifications (4.4): WTG03 7 August and WTG09 11 November have none, and their work orders show converter failures, so they are Contractor Hours. WTG01's 30 June, 19 August and 18 September stops match once converted."),
    ("lookup", "'Stop log 2025'!F%d" % t3_25row, "WTG07's F520 stop from 18 December 2025 runs to 6 January 2026: %s h fall in the Contract Year (4.6)." % h(t3_h)),
    ("calculation", "'Stop log 2026'!E%d" % f530, "WTG05: the converter fault overlaps the 14 March loss of mains; the %s h overlap counts once, as Excused (4.5)." % h(ov)),
    ("lookup", "'Work orders'!F%d" % R["worow"][X.T9_WO[0]], "WTG11's main bearing exchange (%s), %s to %s, has no stop-log row; clause 4.2 counts it: %s Contractor hours." % (X.T9_WO[0], X.T9_STOP[2].strftime("%d/%m %H:%M"), X.T9_STOP[3].strftime("%d/%m %H:%M"), h((X.T9_STOP[3] - X.T9_STOP[2]).total_seconds() / 3600))),
    ("lookup", "'Owner requests'!A5", "The hidden 'Owner requests' sheet holds the written requests behind O301 stops (4.3(c)). WTG06's O301 stop runs 11-14 August but request OR-26-011 covers 11 August 07:00-17:00 only; the rest is Contractor Hours."),
    ("calculation", "'Contract terms'!B%d" % VAR4_ROW, "Variation No. 4 amended clause 4.3(b) from 2026, but the transcribed 4.3(b) has no amendment mark (4.8 and 4.12 have theirs), so it still shows the old 40 h. The comment on the Variation No. 4 row gives the signed wording: '40 hours' becomes '%d hours' (Halvard's 'Service excused (h)' column also stops at %d.00, 'Halvard statement'!O%d). Over the allowance: %s; those hours are Contractor Hours." % (AL, AL, HS_COL_ROW, OVER_TXT)),
    ("lookup", "'Work orders'!F%d" % _t13fix["WTG03"], "Check every E201 high-wind stop against the site: the genuine ones stop all twelve WTGs together. WTG03 (5 and 12-13 March, %s h) and WTG01 (3, 9 and 17 November, %s h) stopped alone under E201 while the other eleven ran, and each WTG then had its nacelle anemometer replaced for reading high (%s, %s). Those stops were caused by the faulty sensor, so under clause 4.2 they count by their actual cause, as Contractor Hours." % (h(_t13h("WTG03")), h(_t13h("WTG01")), X.T13_FIX["WTG03"][0], X.T13_FIX["WTG01"][0])),
    ("calculation", "'Revenue meter'!F5", "Annual Net Output 2026 = latest settlement run per month (the three re-posted runs replace their months) = %s MWh." % NET),
    ("calculation", "'Contract terms'!B%d" % TR["4.9"], "Contract Availability %s%% (unrounded %.4f%%, as clause 4.7 requires); LDs = (97%% - CA) x 55.00 x %s / CA = GBP %s (below the 25%% cap)." % (a(G["maa"]), G["maa"] * 100, "{:,.3f}".format(G["net"]), LD)),
]
buf = io.StringIO(); ws = csv.writer(buf); ws.writerow(["step", "kind", "location", "detail"])
for i, s in enumerate(STEPS, 1): ws.writerow([i] + list(s))
open(os.path.join(HERE, "annotation.csv"), "w").write(buf.getvalue())

labels = {"title": "Brannock Rigg wind farm – checking Halvard's 2026 availability LDs", "domain": "energy",
          "combos": {"Category": "Extract with rules", "Workbook type": "System of record", "Kind of task": "Structured report", "Main ask": "Compute"},
          "multi": {"Where the decisive fact lives": ["A cell value"]},
          "time": json.load(open(os.path.join(HERE, "labels_spec.json"))).get("time") if os.path.exists(os.path.join(HERE, "labels_spec.json")) else None,
          "aiuse": open(os.path.join(HERE, "aiuse.md")).read().strip()}
json.dump(labels, open(os.path.join(HERE, "labels_spec.json"), "w"), indent=1)
print("lines", len(LINES), "evidence refs", n_ev)
print(gold); print(trap)

# ------------------------------------------------------------- golden: short method with cell references (for the Desk's trace check)
def _glrow(d):
    for i, row in enumerate(_gl.iter_rows(min_row=5, values_only=True), 5):
        if row[1] == X.POC and row[3] == X.to_local(d): return i
_c601_rows = ", ".join(str(S26[e["id"]]) for e in c601)
_t2_rows = ", ".join("%s row %d" % (w, row26(w, c, st)) for w, c, st, en in X.T2_EVENTS)
_sw_rows = ", ".join("%s row %d" % (e["wtg"], S26[e["id"]]) for e in sorted(t8s, key=lambda e: e["start"]))
_req = [q for q in X.OWNER_REQ if q[0] == "OR-26-011"][0]
_m = R["meter"]
METHOD = [
    "Rules: Schedule 4 on 'Contract terms' rows %d-%d (availability formula 4.1, allocation 4.2-4.5, Contract Year 4.6, mean of the twelve WTGs 4.7, 97.0%% guarantee, LD formula and GBP 55.00/MWh rate 4.8-4.10)." % (TR["4.1"], TR["4.10"]),
    "C601 (SCADA communication lost) is struck through on 'Annex A codes' row %d, so it is unlisted and its stops count as Contractor Hours ('Stop log 2026' rows %s)." % (AX["C601"], _c601_rows),
    "Grid-coded stops are Excused only where 'Grid operator log' shows a Brannock Rigg event; that log is in UK local time ('Grid operator log'!A2), so it is compared in UTC. No event matches %s; their work orders ('Work orders'!F%d, F%d) show converter failures." % (_t2_rows, R["worow"][X.T2_WO["WTG03"][0]], R["worow"][X.T2_WO["WTG09"][0]]),
    "Three G101 stops have no Brannock event on their written dates, but each turbine has a site reset after a grid voltage dip on the day-month-swapped date ('Work orders' rows %s) and the grid log has a Brannock dip at the same time ('Grid operator log' rows %d, %d and %d). Clause 4.2 corrects the timestamps, so they are Excused." % (", ".join(str(R["worow"][e["reset_wo"]]) for e in sorted(t8s, key=lambda e: e["start"])), _glrow(X.DIP_APR9[0]), _glrow(X.DIP_JUN2[0]), _glrow(X.DIP_JUL3[0])),
    "WTG07's F520 stop on 'Stop log 2025' row %d runs to 6 January 2026; its %s h in 2026 are Contractor Hours." % (t3_25row, h((X.T3_EVENT[3] - X.Y0).total_seconds() / 3600)),
    "WTG05's converter fault ('Stop log 2026' row %d) overlaps the 14 March loss of mains (row %d); the overlap counts once, as Excused." % (f530, g105),
    "Scheduled service is Excused up to %d h per WTG: Variation No. 4 ('Contract terms' row %d) amended clause 4.3(b) from 2026, and the comment on that row gives the signed wording ('40 hours' replaced by '%d hours'; Halvard's 'Service excused (h)' column also stops there, 'Halvard statement'!O%d); the transcribed 4.3(b) still shows the old 40 h without an amendment mark. Over the allowance: %s; those hours are Contractor Hours." % (AL, VAR4_ROW, AL, HS_COL_ROW, OVER_TXT),
    "WTG06's owner-requested stop ('Stop log 2026' row %d) is Excused only within request %s on the hidden 'Owner requests' sheet (row %d, 11 August 07:00-17:00); the rest is Contractor Hours." % (S26[t10["id"]], _req[0], R["orrow"][_req[0]]),
    "WTG11's main bearing exchange is only in 'Work orders' row %d (13-17 October, no stop-log row); it counts as Contractor Hours." % R["worow"][X.T9_WO[0]],
    "High-wind stops (E201) are genuine when the whole site stops; WTG03's two and WTG01's three E201 stops hit one turbine while the other eleven ran, and each turbine then had its nacelle anemometer replaced for reading high ('Work orders' rows %d and %d). Clause 4.2 counts a stop by its actual cause, so those %s h and %s h are Contractor Hours, not Excused." % (_t13fix["WTG03"], _t13fix["WTG01"], h(_t13h("WTG03")), h(_t13h("WTG01"))),
    "Annual net output uses the latest settlement run per month on 'Revenue meter' (the re-posted runs in rows %s replace their months)." % ", ".join(str(v) for v in re_rows.values()),
    "Contract availability is the mean of the twelve unrounded availabilities; LDs = (97% - CA) x 55.00 x net output / CA.",
]
gold = gold.rstrip("\n") + "\n\nHow I got there:\n\n" + "\n".join("- " + m for m in METHOD) + "\n"
open(os.path.join(HERE, "reference.md"), "w").write(gold)

# ------------------------------------------------------------- site-specific trap wording (Check everything held the generic wording as too close to another task)
_RECIPES = ["Variation No. 2 took the SCADA comms-loss code C601 out of Schedule 4 Annex A; the Annex A tab keeps the old C601 line with a line through it, and the stop log's Allocation lookup still reads it.", "Two turbine-side converter failures were logged by the SCADA under grid codes G104 and G101; Brannock Rigg's own grid notifications for those days show nothing, and the CMMS work orders name the converter parts replaced.", "WTG07's HSS bearing stop began before Christmas 2025, so the 2026 SCADA export (filtered on stop start) leaves it out; the 2025 export kept from last year's review holds it, running to 6 January 2026.", "WTG05's converter trip on 13 March was still open when the 33 kV breaker at Kelloch GSP tripped the whole site on 14 March; SCADA logs both stops in full on the same turbine.", "Schedule 4 clause 4.3(b) caps the excused service time a turbine a year, while Annex A and the stop log's Allocation column just say Excused for every M401 service; WTG04's two services run to 47.42 h.", 'The grid operator portal stamps its notifications in UK clock time, so summer entries sit one hour ahead of the UTC SCADA stops on WTG01.', "The settlement agent's later reconciliation runs (R1-R3) for three 2026 months were added below December as they arrived, beside the earlier monthly-report rows for the same months.", "Three single-turbine grid trips came out of the SCADA export with the day and month read the wrong way round on both timestamps and sit at their written dates; the CMMS site resets and Brannock's grid notifications give the true dates.", "WTG11's main bearing exchange was done with a mobile crane while the SCADA link was down, so there is a CMMS work order but no stop in the 2026 SCADA export.", "Owner stop requests e-mailed to Halvard's site supervisor are kept on a hidden 'Owner requests' sheet; WTG06's O301 stop runs three days past the one-day drone inspection it was requested for.", "Variation No. 4 changed three Schedule 4 clauses for 2026; whoever keyed the contract tab added the new wording and an amendment mark to 4.8 and 4.12 but left 4.3(b) as it was. The signed wording of Variation No. 4 ('40 hours' replaced by '35 hours') sits only in the filing comment on the variation row, among routine filing comments on the other variations; Halvard's statement applies the same 35 h.", "A worn nacelle anemometer that reads high stops one turbine under the high-wind code while the rest of the site runs; the SCADA logs the stop as an excused high-wind stop, and the only record of the fault is the later sensor replacement in the CMMS."]
_REPL = [('Annex A lists code C601 (SCADA communication lost - turbine status unknown) as Excused, but the whole row ', 'Under Variation No. 2 the SCADA comms-loss code C601 no longer belongs in Schedule 4 Annex A: the C601 line on the Annex A tab '), ("is struck through: Variation No. 2 revised Annex A from the 2026 Contract Year 'as marked up', and the strike is that mark-up.", 'has a line through it.'), ('Three grid-coded stops were exported with day and month swapped on both timestamps, so their durations still look right: ', 'Three single-turbine G101 grid trips came out of the SCADA export with day and month read the wrong way round on both timestamps, so their durations still look right: '), ("WTG05's converter fault (F530, ", "WTG05's converter trip (F530, "), ("The revenue meter tab lists one row per month from the settlement agent's monthly reports, then three later settlement runs re-posted at the end of 2026", "Brannock Rigg's revenue meter tab lists one settlement row per month, then the agent's later reconciliation runs for three 2026 months, added below December")]
_rows = list(csv.DictReader(open(os.path.join(HERE, "traps.csv"))))
for _r, _rec in zip(_rows, _RECIPES):
    _r["trap_plant_recipe"] = _rec
    for _a, _b in _REPL: _r["description"] = _r["description"].replace(_a, _b)
_buf = io.StringIO(); _w = csv.DictWriter(_buf, fieldnames=list(_rows[0].keys())); _w.writeheader(); [_w.writerow(_r) for _r in _rows]
open(os.path.join(HERE, "traps.csv"), "w").write(_buf.getvalue())
json.dump({"rows": [{"1": t["description"], "2": t["wrong_answer"], "3": t["evidence_location"], "4": {"sel": t["trap_family"]}, "5": {"sel": t["trap_answer_channel"]}, "6": t["trap_plant_recipe"]} for t in _rows]}, open(os.path.join(HERE, "traps_spec.json"), "w"), indent=1)
_an = list(csv.DictReader(open(os.path.join(HERE, "annotation.csv"))))
json.dump({"rows": [{"1": a_["step"], "2": a_["kind"], "3": a_["location"], "4": a_["detail"]} for a_ in _an]}, open(os.path.join(HERE, "annotation_spec.json"), "w"), indent=1)

# ------------------------------------------------------------- v9b: full rewrite of trap descriptions (similarity hold), same facts
_sw = sorted(t8s, key=lambda e: e["start"])
_D = [
    "Annex A row %d (C601, SCADA comms lost) has a line through it: Variation No. 2 dropped the code. Clause 4.2 puts any code not in Annex A on Halvard, so the C601 stops on WTG02 (%s h), WTG07 (%s h), WTG08 (%s h) and WTG12 (%s h) are Contractor Hours. The Allocation column on the stop log still looks the code up in a range that takes in the old line." % (AX["C601"], h(c601_h["WTG02"]), h(c601_h["WTG07"]), h(c601_h["WTG08"]), h(c601_h["WTG12"])),
    "Clause 4.4 only excuses a grid code when Brannock Rigg's grid notifications show an event during the stop. WTG03's G104 stop on %s (%s h) and WTG09's G101 stop on %s (%s h) have none; work orders %s and %s record a failed IGBT module and a failed DC-link capacitor bank. Both stops are Contractor Hours." % (t2[0][2].strftime("%d %B"), h((t2[0][3] - t2[0][2]).total_seconds() / 3600), t2[1][2].strftime("%d %B"), h((t2[1][3] - t2[1][2]).total_seconds() / 3600), X.T2_WO["WTG03"][0], X.T2_WO["WTG09"][0]),
    "WTG07 was already down on 1 January: its F520 HSS bearing stop starts on 18 December 2025 and is only in the 2025 export ('Stop log 2025' row %d), ending 6 January 2026 10:15. Clause 4.6 counts the %s h from 1 January as Contractor Hours." % (t3_25row, h(t3_h)),
    "On 14 March WTG05 was already stopped for a converter fault (F530, 13 March 22:05 to 15 March 09:35) when the Kelloch breaker trip took the whole site off. Clause 4.5 counts the %s shared hours once, as Excused, so they come off WTG05's Contractor Hours." % h(ov),
    "Clause 4.3(b) limits the excused service hours a turbine a year, and Annex A and the Allocation column still say Excused for every M401 service. WTG04's two services add up to %s h, %s h more than the %d h allowed for 2026, and those hours are Contractor Hours." % (h(svc["WTG04"]), h(svc["WTG04"] - AL), AL),
    "The grid operator portal shows UK clock time, which is UTC+1 from 29 March to 25 October 2026; the SCADA stops are in UTC. WTG01's grid stops on 30 June, 19 August and 18 September each end before the portal's clock-time stamp, so they only line up with Brannock's events after converting to UTC. Matched, they are Excused.",
    "Settlement volumes on 'Revenue meter' follow the agent's monthly reports, and later reconciliation runs (R3 March, R2 June, R1 September) were added below December. Each later run replaces its month, so net output is %s MWh. Counting every row gives %s MWh; Halvard used the first runs (%s MWh)." % (NET, "{:,.3f}".format(X.net_all_rows(2026)), "{:,.3f}".format(X.net_first(2026))),
    "Three single-turbine G101 trips have day and month the wrong way round in the export: %s. The CMMS has a site reset after a grid voltage dip on each of these turbines on the day-month-swapped date, and Brannock's grid notifications show a dip at that time and nothing on the written dates. Clause 4.2 corrects a mis-entered timestamp, so the stops are Excused." % "; ".join("%s (%s) dated %s, really %s" % (e["id"], e["wtg"], e["shown"][0].strftime("%d %B"), e["start"].strftime("%d %B")) for e in _sw),
    "WTG11's main bearing was changed with a mobile crane from %s to %s (work order %s), but the 2026 SCADA export has no stop for it. Clause 4.2 counts unavailable time whether or not SCADA recorded it, so the %s h are Contractor Hours." % (X.T9_STOP[2].strftime("%d %B %H:%M"), X.T9_STOP[3].strftime("%d %B %H:%M"), X.T9_WO[0], h((X.T9_STOP[3] - X.T9_STOP[2]).total_seconds() / 3600)),
    "Clause 4.3(c) excuses an O301 owner stop only for the period the owner asked for in writing. WTG06's O301 stop runs from 11 August 06:30 to 14 August 17:45, but the request on the hidden 'Owner requests' sheet (%s) covers 11 August 07:00 to 17:00. 10.00 h are Excused and the rest is Contractor Hours." % _req[0],
    "Variation No. 4 (16 March 2026) amended clauses 4.3(b), 4.8 and 4.12 from the 2026 Contract Year. On the contract tab, 4.8 and 4.12 carry the new wording with an amendment note, but 4.3(b) still reads 40 hours with no note, so its varied text was never keyed in. The signed wording is in the filing comment on the Variation No. 4 row ('Contract terms'!B%d): '40 hours' is replaced by '%d hours'. Halvard's statement applies the same figure: its 'Service excused (h)' column shows exactly %d.00 for every turbine whose services total more. Over the %d h allowance: %s; all are Contractor Hours." % (VAR4_ROW, AL, AL, AL, OVER_TXT),
    "WTG03 (5 and 12-13 March) and WTG01 (3, 9 and 17 November) each stopped alone under E201, the high-wind code Annex A excuses, while the other eleven turbines kept running; the site's genuine high-wind stops take all twelve down together. Each turbine then had its nacelle anemometer replaced for reading high (%s, %s), so the stops were false trips from a faulty sensor. Clause 4.2 counts a stop logged under a code that had another cause by its actual cause, so these %s h (WTG03) and %s h (WTG01) are Contractor Hours." % (X.T13_FIX["WTG03"][0], X.T13_FIX["WTG01"][0], h(_t13h("WTG03")), h(_t13h("WTG01"))),
]
_rows = list(csv.DictReader(open(os.path.join(HERE, "traps.csv"))))
assert len(_rows) == len(_D) == 12
for _r, _d in zip(_rows, _D): _r["description"] = _d
_buf = io.StringIO(); _w = csv.DictWriter(_buf, fieldnames=list(_rows[0].keys())); _w.writeheader(); [_w.writerow(_r) for _r in _rows]
open(os.path.join(HERE, "traps.csv"), "w").write(_buf.getvalue())
json.dump({"rows": [{"1": t["description"], "2": t["wrong_answer"], "3": t["evidence_location"], "4": {"sel": t["trap_family"]}, "5": {"sel": t["trap_answer_channel"]}, "6": t["trap_plant_recipe"]} for t in _rows]}, open(os.path.join(HERE, "traps_spec.json"), "w"), indent=1)
