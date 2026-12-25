"""Emit workbook.xlsx for the Brannock Rigg 2026 availability check. openpyxl for cells/styles/formulas, then a zip
post-pass that bakes cached values into formula cells (the platform's recalculation check compares them)."""
import os, re, sys, zipfile, shutil, html, json, random, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
DTF = "dd/mm/yyyy hh:mm"; DF = "dd/mm/yyyy"; H2 = "0.00"; MWH = "#,##0.000"; GBP = '"£"#,##0.00'; PCT1 = "0.0"
HFONT = Font(name="Calibri", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F4E5A")
TFONT = Font(name="Calibri", bold=True, size=13); NOTE = Font(name="Arial", italic=True, size=9, color="595959")
CACHE = {}
rng = random.Random(77)
wb = openpyxl.Workbook(); wb.remove(wb.active)

def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font = HFONT; cell.fill = HFILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w

def put(ws, r, c, v, fmt=None, cached=None, font=None):
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if font: cell.font = font
    if isinstance(v, str) and v.startswith("="): CACHE[(ws.title, cell.coordinate)] = cached
    return cell

def excel_serial(d):
    return (d - dt.datetime(1899, 12, 30)).total_seconds() / 86400

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
rm.column_dimensions["A"].width = 26; rm.column_dimensions["B"].width = 96
rm["A1"] = "Brannock Rigg Wind Farm - 2026 availability review pack"; rm["A1"].font = Font(bold=True, size=14)
rm["A2"] = "Brannock Rigg Wind Ltd  |  Service and Availability Agreement SAA-BR-2021 with Halvard Wind Services Ltd"
rm["A2"].font = NOTE
rows = [
    ("Purpose", "Owner's working pack for checking Halvard's 2026 Availability Statement and the availability liquidated damages under Schedule 4."),
    ("Site", "12 x 3.0 MW wind turbine generators (WTG01-WTG12), 36 MW export capacity, connected at the Brannock Rigg 33 kV point of connection."),
    ("Contract Year", "1 January 2026 to 31 December 2026."),
    ("Times", "SCADA stop exports are in UTC."),
    ("", ""),
    ("Tabs", ""),
    ("Contract terms", "Schedule 4 (Availability) clauses and the variation history, transcribed from the signed agreement."),
    ("Annex A codes", "Schedule 4 Annex A - stop code allocation table, as revised."),
    ("Stop log 2026", "SCADA stop export from Halvard's portal, Contract Year 2026."),
    ("Stop log 2025", "SCADA stop export from Halvard's portal, Contract Year 2025 (kept from last year's review)."),
    ("Grid operator log", "Network event notifications from the grid operator portal for the connection points we follow."),
    ("Work orders", "Halvard work order register for Brannock Rigg, 2026 (from the CMMS export)."),
    ("Revenue meter", "Monthly export and import at the revenue meter, from the settlement agent's monthly reports and later notices."),
    ("Halvard statement", "Halvard's 2026 Availability Statement as received, re-keyed from their PDF."),
    ("WTG register", "Turbine register."),
    ("", ""),
    ("Version log", ""),
    ("12/01/2027", "Stop log 2026 and revenue meter data loaded (A. Moffat)."),
    ("15/01/2027", "Halvard statement re-keyed; grid operator log refreshed to 31/12/2026 (A. Moffat)."),
    ("16/01/2027", "Annex A tab updated for Variation No. 2; work order register added (R. Kerr)."),
]
for i, (a, b) in enumerate(rows, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=a in ("Tabs", "Version log", "Purpose"))
    rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)

# ======================= Contract terms =======================
ct = wb.create_sheet("Contract terms")
ct.column_dimensions["A"].width = 10; ct.column_dimensions["B"].width = 120
ct["A1"] = "SAA-BR-2021 - Schedule 4: Availability"; ct["A1"].font = TFONT
ct["A2"] = "Transcribed from the executed agreement dated 3 August 2021 and the signed variations on file. Where this transcription and a signed variation differ, the variation governs."; ct["A2"].font = NOTE
header(ct, 3, ["Clause", "Text"])
TERMS = [
    ("4.1", "Availability of each WTG for a Contract Year = (Calendar Hours - Contractor Hours - Excused Hours) / (Calendar Hours - Excused Hours) x 100%. Calendar Hours are the hours in the Contract Year (8,760 for 2026)."),
    ("4.2", "Each entry in the Stop log is a period in which the WTG was not available to generate. Its hours are Contractor Hours unless Annex A allocates its stop code as Excused. A stop code not listed in Annex A is allocated to the Contractor. A period in which a WTG was not available to generate counts whether or not the SCADA system recorded it as a stop. A stop-log timestamp entered in error is corrected to what the other records show. A stop logged under a code that had another cause counts according to its actual cause."),
    ("4.3", "(a) Excused Hours are the hours of stops whose code Annex A allocates as Excused, subject to clauses 4.3(b) and 4.4. (b) Scheduled service (code M401) is Excused up to 40 hours per WTG in each Contract Year; scheduled service hours beyond 40 in a Contract Year are Contractor Hours. (c) An Owner-requested stop (code O301) is Excused only for the period of the Owner's written request; any part of the stop outside that period is Contractor Hours."),
    ("4.4", "A stop with a grid code (G101-G105) is Excused only where the Grid Operator's event notifications record a disturbance or outage at the Brannock Rigg point of connection during the stop. A stop logged under a grid code that had another cause counts according to its actual cause."),
    ("4.5", "Where two or more stops on the same WTG overlap, each hour is counted once. An hour that falls within both an Excused stop and a Contractor stop is an Excused Hour."),
    ("4.6", "Only hours within the Contract Year are counted."),
    ("4.7", "Contract Availability for a Contract Year is the arithmetic mean of the Availability of the twelve WTGs. Availability and Contract Availability are calculated without rounding."),
    ("4.8", "Guaranteed Availability: 97.0% in each Contract Year. [As amended by Variation No. 4 with effect from the 2026 Contract Year; previously 96.5%.]"),
    ("4.9", "If Contract Availability is below Guaranteed Availability, the Contractor shall pay availability liquidated damages = (Guaranteed Availability - Contract Availability) x LD Rate x Annual Net Output / Contract Availability, where Annual Net Output is the net export (export less import) in MWh measured at the revenue meter in the Contract Year."),
    ("4.10", "LD Rate: GBP 55.00 per MWh."),
    ("4.11", "If Contract Availability exceeds 98.5%, the Owner shall pay an availability bonus = (Contract Availability - 98.5%) x 50% of the LD Rate x Annual Net Output / Contract Availability."),
    ("4.12", "Availability liquidated damages in any Contract Year shall not exceed 25% of the Annual Service Fee for that Contract Year (2026: GBP 1,236,400.00). [As amended by Variation No. 4 with effect from the 2026 Contract Year; previously 20%.]"),
    ("4.13", "The Contractor shall issue its Availability Statement within 15 days after the end of each Contract Year. The Owner may dispute the statement within 30 days of receipt; amounts due are settled by credit against the next Service Fee invoice."),
    ("4.14", "Availability liquidated damages are the Owner's sole remedy for the Contractor's failure to achieve Guaranteed Availability."),
]
for i, (c, t) in enumerate(TERMS, 4):
    ct.cell(row=i, column=1, value=c); ct.cell(row=i, column=2, value=t).alignment = Alignment(wrap_text=True, vertical="top")
vr = 4 + len(TERMS) + 1
ct.cell(row=vr, column=1, value="Variations").font = TFONT
header(ct, vr + 1, ["No.", "Text"])
VARS = [
    ("1", "Variation No. 1 dated 14 March 2023: clause 6.2 (Service Fee indexation) - index changed from RPI to CPI from the 2023 Contract Year."),
    ("2", "Variation No. 2 dated 27 November 2025: Annex A (stop code allocation) revised with effect from the 2026 Contract Year for the pitch accumulator retrofit (codes F512 and F513)."),
    ("3", "Variation No. 3 dated 9 February 2026: clause 7.3 (spare parts stock) - minimum site stock list replaced by Appendix 7B rev. C."),
    ("4", "Variation No. 4 dated 16 March 2026: Schedule 4 clauses 4.3(b), 4.8 and 4.12 amended with effect from the 2026 Contract Year (2026 fee and performance review)."),
]
for i, (n, t) in enumerate(VARS, vr + 2):
    ct.cell(row=i, column=1, value=n); ct.cell(row=i, column=2, value=t).alignment = Alignment(wrap_text=True, vertical="top")
from openpyxl.comments import Comment
VAR_NOTES = {  # routine filing notes, plus the signed wording of Variation No. 4 (T12)
    "1": "Signed copy filed: Contracts > SAA-BR-2021 > Variations. CPI indexation first applied to the 2023 invoice run.",
    "2": "Signed copy filed: Contracts > SAA-BR-2021 > Variations. Annex A tab updated 16/01/2027.",
    "3": "Signed copy filed: Contracts > SAA-BR-2021 > Variations. Appendix 7B rev. C held by Halvard site office.",
    "4": "Signed copy filed: Contracts > SAA-BR-2021 > Variations. Clause 2 of the variation: in Schedule 4 clause 4.3(b) '40 hours' is replaced by '35 hours' and 'beyond 40' by 'beyond 35'; clause 4.8 previously 96.5%; clause 4.12 previously 20%.",
}
for i, (n, t) in enumerate(VARS, vr + 2):
    cm = Comment(VAR_NOTES[n], "R. Kerr"); cm.width = 320; cm.height = 110
    ct.cell(row=i, column=2).comment = cm

# ======================= Annex A codes =======================
ax = wb.create_sheet("Annex A codes")
ax["A1"] = "Schedule 4, Annex A - Stop code allocation"; ax["A1"].font = TFONT
ax["A2"] = "Allocation: Contractor = counts as Contractor Hours; Excused = counts as Excused Hours (clause 4.3)."; ax["A2"].font = NOTE
ax["A3"] = "Rev. 2026 (Variation No. 2)"; ax["A3"].font = NOTE
header(ax, 5, ["Code", "Description", "Allocation"], [9, 52, 13])
AXROW = {}
STRIKE = Font(name="Calibri", strike=True)
for i, (code, desc, alloc, struck) in enumerate(X.CODES, 6):
    AXROW[code] = i
    for j, v in enumerate((code, desc, alloc), 1):
        c = ax.cell(row=i, column=j, value=v)
        if struck: c.font = STRIKE
AX_FIRST, AX_LAST = 6, 5 + len(X.CODES)
RANGE = "'Annex A codes'!$A$%d:$C$%d" % (AX_FIRST, AX_LAST)

# ======================= Stop logs =======================
ROUTINE = {"F590": ["Auto reset", "Remote reset"], "F580": ["Reset after inspection", "Remote reset"],
           "F560": ["Sensor replaced", "Heater cleaned"], "F561": ["Vane replaced"], "F530": ["IGBT module replaced", "Remote reset", "Reset after inspection"],
           "F510": ["Pitch encoder replaced", "Remote reset"], "F540": ["Yaw motor brake adjusted"], "F550": ["Hydraulic hose replaced"],
           "C602": ["Slip ring cleaned", "Hub PLC restarted"], "M402": ["Component exchange", "Parts on order"], "F570": ["Main bearing regreased", "Bearing inspection"],
           "F505": ["Oil cooler fan replaced"], "F526": ["Generator inspected, restarted"], "F531": ["Coolant topped up"]}
STOPROW26, STOPROW25 = {}, {}
def stop_sheet(name, events, title, rowmap):
    ws = wb.create_sheet(name)
    ws["A1"] = title; ws["A1"].font = TFONT
    ws["A2"] = "Source: Halvard SCADA portal, stop export. Times UTC."; ws["A2"].font = NOTE
    header(ws, 4, ["Event ID", "WTG", "Code", "Description", "Stop start", "Stop end", "Duration (h)", "Allocation", "Work order", "Remarks"],
           [12, 8, 7, 44, 17, 17, 11, 12, 12, 30])
    for i, e in enumerate(events, 5):
        rowmap[e["id"]] = i
        put(ws, i, 1, e["id"]); put(ws, i, 2, e["wtg"]); put(ws, i, 3, e["code"]); put(ws, i, 4, X.CODE[e["code"]][1])
        st, en = e.get("shown", (e["start"], e["end"]))
        put(ws, i, 5, st, DTF); put(ws, i, 6, en, DTF)
        put(ws, i, 7, "=(F%d-E%d)*24" % (i, i), H2, cached=(excel_serial(en) - excel_serial(st)) * 24)
        put(ws, i, 8, '=IFERROR(VLOOKUP(C%d,%s,3,FALSE),"Contractor")' % (i, RANGE), cached=X.TABLE_ALLOC.get(e["code"], "Contractor"))
        put(ws, i, 9, e["wo"] or None)
        rem = e["remark"]
        if not rem and e["code"] in ROUTINE and rng.random() < 0.35: rem = rng.choice(ROUTINE[e["code"]])
        if e["code"] == "C601": rem = "Comms restored on site visit; turbine found stopped"
        put(ws, i, 10, rem or None)
    ws.freeze_panes = "A5"
    return ws
s26 = stop_sheet("Stop log 2026", X.EV26, "Brannock Rigg - stops starting 01/01/2026 00:00 to 31/12/2026 23:59", STOPROW26)
s25 = stop_sheet("Stop log 2025", X.EV25, "Brannock Rigg - stops starting 01/01/2025 00:00 to 31/12/2025 23:59", STOPROW25)

# ======================= Grid operator log =======================
gl = wb.create_sheet("Grid operator log")
gl["A1"] = "Grid operator event notifications - connection points followed by Brannock Rigg Wind Ltd"; gl["A1"].font = TFONT
gl["A2"] = "Downloaded from the grid operator customer portal, 05/01/2027. Times are UK local time as shown on the portal."; gl["A2"].font = NOTE
header(gl, 4, ["Ref", "Connection point", "Event type", "Start", "End", "Description"], [11, 26, 20, 17, 17, 80])
EVTS = list(X.GRID)
# system-wide frequency events are notified at every connection point
for g in list(EVTS):
    if g["type"] == "Frequency excursion":
        for p in X.OTHER_POCS:
            EVTS.append(dict(g, poc=p))
# routine events at the other connection points (two of them on the dates of the unlogged Brannock grid stops)
EVTS.append(dict(start=dt.datetime(2026, 8, 7, 8, 30), end=dt.datetime(2026, 8, 7, 16, 0), poc="Cairnhope 33 kV POC", type="Planned outage", desc="Circuit breaker maintenance, Cairnhope 33 kV bay 2"))
EVTS.append(dict(start=dt.datetime(2026, 11, 11, 17, 42), end=dt.datetime(2026, 11, 11, 17, 43), poc="Lethen Burn 132 kV POC", type="Voltage dip", desc="Retained voltage 0.78 pu for 100 ms, 132 kV line auto-reclose"))
TYPES = [("Voltage dip", "Retained voltage %.2f pu for %d ms"), ("Unplanned outage", "Feeder fault, restored after switching"),
         ("Planned outage", "Planned maintenance on %s"), ("Voltage step", "Tap change step at grid supply point")]
for _ in range(34):
    yr = rng.choice((2025, 2026)); s = dt.datetime(yr, 1, 1) + dt.timedelta(minutes=rng.randint(0, 364 * 1440))
    p = rng.choice(X.OTHER_POCS); t, d = rng.choice(TYPES)
    if t == "Voltage dip": d = d % (rng.uniform(0.55, 0.85), rng.choice((80, 100, 120, 160, 200))); e = s + dt.timedelta(minutes=1)
    elif t == "Planned outage": d = d % rng.choice(("33 kV switchgear", "protection relays", "transformer T1", "overhead line")); e = s + dt.timedelta(hours=rng.randint(4, 10))
    elif t == "Unplanned outage": e = s + dt.timedelta(minutes=rng.randint(40, 300))
    else: e = s + dt.timedelta(minutes=1)
    EVTS.append(dict(start=s, end=e, poc=p, type=t, desc=d))
EVTS.sort(key=lambda g: (g["start"], g["poc"]))
for i, g in enumerate(EVTS, 5):
    put(gl, i, 1, "GO-%d-%03d" % (g["start"].year, i - 4)); put(gl, i, 2, g["poc"]); put(gl, i, 3, g["type"])
    put(gl, i, 4, X.to_local(g["start"]), DTF); put(gl, i, 5, X.to_local(g["end"]), DTF); put(gl, i, 6, g["desc"])
gl.freeze_panes = "A5"
# guard: the only Brannock grid notifications are the genuine ones
for w, c, s, e in X.T2_EVENTS:
    assert not any(g["poc"] == X.POC and g["start"] < e and s <= g["end"] for g in EVTS), (w, c)

# ======================= Revenue meter =======================
mt = wb.create_sheet("Revenue meter")
mt["A1"] = "Brannock Rigg revenue meter - monthly settlement volumes"; mt["A1"].font = TFONT
mt["A2"] = "Meter BRR-RM-01 (export/import, MWh). Source: settlement agent monthly reports."; mt["A2"].font = NOTE
header(mt, 4, ["Year", "Month", "Settlement run", "Export (MWh)", "Import (MWh)", "Net export (MWh)"], [8, 12, 14, 15, 15, 17])
mt["A3"] = "Settlement run: SF = initial settlement; R1, R2, R3 = reconciliation runs; RF = final reconciliation."; mt["A3"].font = NOTE
r = 5; MROW = {}
MON = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
def meter_row(r, yr, m, run, exp, imp):
    put(mt, r, 1, yr); put(mt, r, 2, MON[m - 1]); put(mt, r, 3, run); put(mt, r, 4, exp, MWH); put(mt, r, 5, imp, MWH)
    put(mt, r, 6, "=D%d-E%d" % (r, r), MWH, cached=round(exp - imp, 3))
for yr in (2025, 2026):
    for m in range(1, 13):
        exp, imp = X.METER[(yr, m)]
        meter_row(r, yr, m, X.RUN_FIRST[(yr, m)], exp, imp); MROW["%d-%d" % (yr, m)] = r; r += 1
    if yr == 2026:
        for k in sorted(X.METER_RE, key=lambda k: {"R3": 0, "R2": 1, "R1": 2}[X.METER_RE[k][0]]):
            run, exp, imp = X.METER_RE[k]
            meter_row(r, k[0], k[1], run, exp, imp); MROW["%d-%d-%s" % (k[0], k[1], run)] = r; r += 1
    r += 1
assert abs(X.net_latest(2026) - X.GOLD["net"]) < 1e-6

# ======================= Halvard statement =======================
hs = wb.create_sheet("Halvard statement")
hs["A1"] = "Halvard Wind Services - Availability Statement, Contract Year 2026"; hs["A1"].font = TFONT
hs["A2"] = "Brannock Rigg (SAA-BR-2021). Issued 14/01/2027. Availability per WTG (%), as calculated by Halvard."; hs["A2"].font = NOTE
header(hs, 4, ["WTG"] + [m[:3] for m in MON] + ["Year", "Service excused (h)"], [8] + [7] * 12 + [8, 12])
for i, w in enumerate(X.WTGS, 5):
    put(hs, i, 1, w)
    for m in range(1, 13): put(hs, i, 1 + m, X.r1(X.CREPORT[(w, m)] * 100), PCT1)
    put(hs, i, 14, X.r1(X.CANNUAL[w]["A"] * 100), PCT1)
    put(hs, i, 15, X.r2(X.SVC_EXC[w]), "0.00")
ar = 5 + len(X.WTGS)
put(hs, ar + 1, 1, "Contract Availability (%)", font=Font(bold=True))
put(hs, ar + 1, 14, "=AVERAGE(N5:N%d)" % (ar - 1), "0.00", cached=X.C_MAA * 100)
put(hs, ar + 2, 1, "Annual Net Output (MWh)", font=Font(bold=True)); put(hs, ar + 2, 14, X.C_NET, MWH)
put(hs, ar + 3, 1, "Availability LDs (GBP)", font=Font(bold=True)); put(hs, ar + 3, 14, float(X.money(X.C_LD)), GBP)
hs.column_dimensions["A"].width = 24
put(hs, ar + 5, 1, "Halvard note: availability per Halvard calculation method HWS-AV-03. Stops under 10 minutes are auto-resets and are not counted.", font=NOTE)

# ======================= Work orders =======================
wo = wb.create_sheet("Work orders")
wo["A1"] = "Halvard CMMS - work orders, Brannock Rigg, 2026"; wo["A1"].font = TFONT
wo["A2"] = "Export 06/01/2027. Times UTC."; wo["A2"].font = NOTE
header(wo, 4, ["Work order", "WTG", "Opened", "Closed", "Type", "Work done"], [12, 8, 17, 17, 14, 90])
WODESC = {"M401": ("Preventive", ["Semi-annual service per HW-136 maintenance manual rev. 7", "Annual service per HW-136 maintenance manual rev. 7; blade inspection, torque check"]),
          "M402": ("Corrective", ["Component exchange; gearbox lubrication pump replaced", "Pitch bearing seal replaced", "Yaw gear motor replaced"]),
          "F570": ("Corrective", ["Main bearing grease purge and regrease; temperature sensor replaced"]),
          "F505": ("Corrective", ["Gearbox bearing temperature: oil cooler fan motor replaced"]),
          "F526": ("Corrective", ["Generator winding temperature: cooling fan replaced, insulation test passed"]),
          "F531": ("Corrective", ["Converter coolant leak repaired, coolant topped up"]),
          "F530": ("Corrective", ["Converter fault: grid-side inverter module replaced"])}
rows_wo = []
for e in X.EV26:
    if not e["wo"]: continue
    if e["wtg"] in X.T2_WO and e["wo"] == X.T2_WO[e["wtg"]][0]: typ, txt = "Corrective", X.T2_WO[e["wtg"]][1]
    elif e["wtg"] in X.T13_FIX and e["wo"] == X.T13_FIX[e["wtg"]][0]: typ, txt = "Corrective", X.T13_FIX[e["wtg"]][3]
    else:
        typ, opts = WODESC.get(e["code"], ("Corrective", ["Fault investigated and rectified"]))
        txt = opts[1] if e["code"] == "M401" and e["start"].month >= 9 else rng.choice(opts) if e["code"] != "M401" else opts[0]
    rows_wo.append((e["wo"], e["wtg"], e["start"], e["end"], typ, txt))
rows_wo.append((X.T9_WO[0], X.T9_STOP[0], X.T9_STOP[2], X.T9_STOP[3], "Corrective", X.T9_WO[1]))
for e in X.EV26:   # site resets after grid dips: dated as they happened, not linked from the stop log
    if "reset_wo" in e:
        rows_wo.append((e["reset_wo"], e["wtg"], e["start"] + dt.timedelta(minutes=40), e["end"], "Corrective", "Turbine would not auto-restart after grid voltage dip; site reset, no fault found"))
_insp_ids = rng.sample(range(1500, 2000), 38)
for _k in range(38):   # inspections and minor jobs without a stop
    w = rng.choice(X.WTGS); st = dt.datetime(2026, 1, 1) + dt.timedelta(minutes=rng.randint(0, 364 * 1440))
    rows_wo.append(("WO-26-%04d" % _insp_ids[_k], w, st, st + dt.timedelta(minutes=rng.randint(40, 240)), "Inspection",
                    rng.choice(["Tower ladder and fall-arrest inspection", "Fire extinguisher check", "Visual blade inspection from ground", "Nacelle crane LOLER inspection", "Transformer oil sample taken"])))
assert len({r_[0] for r_ in rows_wo}) == len(rows_wo), "duplicate work order numbers"
rows_wo.sort(key=lambda x: x[2]); WOROW = {}
for i, rw in enumerate(rows_wo, 5):
    for j, v in enumerate(rw, 1): put(wo, i, j, v, DTF if j in (3, 4) else None)
    WOROW[rw[0]] = i
wo.freeze_panes = "A5"

# ======================= Owner requests (hidden) =======================
orq = wb.create_sheet("Owner requests")
orq["A1"] = "Owner stop requests issued to Halvard - Brannock Rigg"; orq["A1"].font = TFONT
orq["A2"] = "Written requests sent by email to the Halvard site supervisor. Times UTC."; orq["A2"].font = NOTE
header(orq, 4, ["Request", "WTG", "From", "To", "Requested by", "Reason"], [11, 26, 17, 17, 15, 52])
ORROW = {}
REQS = list(X.OWNER_REQ) + [
    ("OR-25-004", ["WTG02"], dt.datetime(2025, 5, 13, 8, 0), dt.datetime(2025, 5, 13, 14, 0), "Site manager", "Owner's insurer inspection"),
    ("OR-25-009", ["WTG07", "WTG08"], dt.datetime(2025, 9, 2, 9, 30), dt.datetime(2025, 9, 2, 16, 0), "Asset manager", "Shadow flicker survey")]
REQS.sort(key=lambda q: q[2])
for i, (ref, ws_, a_, b_, by, why) in enumerate(REQS, 5):
    vals = [ref, "All WTGs" if len(ws_) == len(X.WTGS) else ", ".join(ws_), a_, b_, by, why]
    for j, v in enumerate(vals, 1): put(orq, i, j, v, DTF if j in (3, 4) else None)
    ORROW[ref] = i
orq.sheet_state = "hidden"

# ======================= WTG register =======================
wr = wb.create_sheet("WTG register")
wr["A1"] = "Brannock Rigg - turbine register"; wr["A1"].font = TFONT
header(wr, 3, ["WTG", "Serial no.", "Model", "Rated power (MW)", "Hub height (m)", "Feeder", "Commissioned", "Easting", "Northing"], [8, 12, 16, 15, 14, 8, 13, 10, 10])
for i, w in enumerate(X.WTGS, 4):
    n = i - 3
    vals = [w, "HW3-%05d" % (21840 + n * 7), "HW-136 3.0", 3.0, 105 if n <= 6 else 95, "A" if n <= 5 else "B",
            dt.datetime(2021, 10, 4) + dt.timedelta(days=3 * n), 268400 + n * 410 + rng.randint(-90, 90), 615200 + rng.randint(-600, 600)]
    for j, v in enumerate(vals, 1): put(wr, i, j, v, DF if j == 7 else None)

wb.save(OUT)

# ======================= post-pass: bake cached values =======================
def sheet_paths(z):
    wbx = z.read("xl/workbook.xml").decode(); rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rmap = {}
    for m in re.finditer(r'<Relationship [^>]*>', rels):
        t = m.group(0); i = re.search(r'Id="([^"]+)"', t).group(1); tg = re.search(r'Target="/?(?:xl/)?([^"]+)"', t).group(1); rmap[i] = tg
    return {html.unescape(n): "xl/" + rmap[r] for n, r in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx)}

def bake(xml, sheet):
    def rep(m):
        attrs, ref, f = m.group(1), m.group(2), m.group(4)
        v = CACHE.get((sheet, ref))
        if v is None: return m.group(0)
        attrs = re.sub(r' t="[^"]*"', "", attrs)
        if isinstance(v, str): return f'<c{attrs} t="str"><f>{f}</f><v>{html.escape(v)}</v></c>'
        return f'<c{attrs}><f>{f}</f><v>{repr(float(v))}</v></c>'
    return re.sub(r'<c((?: [a-z]+="[^"]*")*? r="([A-Z]+\d+)"((?: [a-z]+="[^"]*")*))><f>(.*?)</f>(?:<v\s*/>|<v></v>|<v>[^<]*</v>)?</c>', rep, xml)

tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    rev = {v: k for k, v in sheet_paths(zin).items()}
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev: data = bake(data.decode(), rev[item.filename]).encode()
        if item.filename == "xl/workbook.xml": data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()
        zout.writestr(item, data)
shutil.move(tmp, OUT)

REFS = dict(strike_row=AXROW["C601"], ax_rows=AXROW, stoprow26=STOPROW26, stoprow25=STOPROW25, meter=MROW,
            terms_rows={c: 4 + i for i, (c, _) in enumerate(TERMS)}, var2_row=vr + 3, halvard_rows={w: 5 + i for i, w in enumerate(X.WTGS)}, n_cached=len(CACHE), worow=WOROW, orrow=ORROW)
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, "cached formulas:", len(CACHE))
