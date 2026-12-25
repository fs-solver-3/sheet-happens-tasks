"""v7 workbook emitter: openpyxl for cells/formats/comment/hidden sheet, then a zip post-pass that embeds
the lab withdrawal letter (lab_letter.png) as an uncaptioned picture on the HbA1c results tab.
Writes workbook.xlsx + refs.json (row numbers of every trap row, for traps.csv)."""
import os, sys, json, random, zipfile, shutil, re, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill
from openpyxl.comments import Comment
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
DATE = "dd mmm yyyy"
HF = Font(name="Arial", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F4E78")
TF = Font(name="Arial", bold=True, size=13)

wb = openpyxl.Workbook(); wb.remove(wb.active)

def sheet(name, rows, header_row=1, widths=None, title_rows=()):
    ws = wb.create_sheet(name)
    for r, row in enumerate(rows, 1):
        for c, v in enumerate(row, 1):
            cell = ws.cell(r, c, v if v != "" else None)
            if isinstance(v, dt.date): cell.number_format = DATE
            if r == header_row: cell.font = HF; cell.fill = HFILL
            if r in title_rows and c == 1: cell.font = TF
    for i, w in enumerate(widths or [], 1):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i)].width = w
    ws.freeze_panes = ws.cell(header_row + 1, 1) if header_row else None
    return ws

CONTENTS = [
 ["Millbrook Health Centre — diabetes monitoring coverage audit (Q3 2026)", ""],
 ["As at 30 September 2026. Counts of patients. HbA1c in mmol/mol.", ""],
 ["", ""],
 ["Tab", "What it holds"],
 ["Definitions", "Reporting date and the audit definitions"],
 ["Register", "One row per patient; registration and status"],
 ["HbA1c lab export", "Raw HbA1c export from the lab system (all dates, values only); comment column for lab notes"],
 ["Reviews", "Review log (annual and other review types)"],
 ["Equipment", "Clinical equipment calibration register"],
 ["Staff", "Clinical staff list (staff IDs used in the review log)"],
 ["Draft summary", "Draft coverage figures the audit clerk worked out last week (check before use)"],
]
DEFN = [
 ["Audit definitions", ""], ["", ""],
 ["Reporting date", "The audit position is taken as at 30 September 2026."],
 ["Active register", "Patients currently registered with the practice at the reporting date."],
 ["HbA1c monitoring", "A patient's HbA1c is up to date if they have a valid HbA1c result in the 12 months to the reporting date."],
 ["Annual review", "A patient's review is up to date if their annual diabetes review was completed in the 12 months to the reporting date."],
 ["Coverage", "Coverage % = patients meeting the measure / active registered patients, to one decimal place."],
 ["Point-of-care tests", "HbA1c results from the practice's point-of-care analyser are not accepted for the audit; only laboratory results count."],
 ["Telephone reviews", "An annual review carried out by telephone does not count; the review must be face to face."],
]
STRUCK_DEFN = ("Point-of-care tests", "Telephone reviews")
sheet("Contents", CONTENTS, header_row=4, widths=[22, 70], title_rows=(1,))
dws = sheet("Definitions", DEFN, header_row=0, widths=[20, 110], title_rows=(1,))
for r, row in enumerate(DEFN, 1):
    if row[0] in STRUCK_DEFN:                       # deleted rules: whole row struck through
        for c in (1, 2): dws.cell(r, c).font = Font(strike=True)

reg = [["patient_id", "surname", "forename", "dob", "sex", "dx_code", "registration_date", "status", "deregistration_date"]]
REGROW = {}
for p in sorted(X.patients):
    pt = X.patients[p]
    reg.append([pt["id"], pt["surname"], pt["forename"], pt["dob"], pt["sex"], pt["dx"], pt["reg"], pt["status"], pt["dereg"] or ""])
    REGROW[p] = len(reg)
ws = sheet("Register", reg, widths=[11, 12, 11, 13, 5, 8, 16, 13, 18])
for p in X.LEFT_BY_COMMENT:
    c = Comment(X.patients[p]["left_comment"], "Reception"); c.width = 260; c.height = 70
    ws.cell(REGROW[p], 8).comment = c

hb = [["patient_id", "patient_name", "dob", "sample_no", "test_date", "result_mmol_mol", "comment"]]
HBROW = {}
for (pid, name, dob, d, res, com, smp) in X.hba1c:
    hb.append([pid, name, dob, smp, d, res, com]); HBROW.setdefault(pid, []).append((len(hb), d, smp))
hbs = sheet("HbA1c lab export", hb, widths=[11, 16, 13, 16, 13, 16, 34])
for p, rows in HBROW.items():
    for (r, d, smp) in rows:
        if (p, d) in X.STRUCK_HB:                       # whole row struck through: entered in error
            for c in range(1, 8): hbs.cell(r, c).font = Font(strike=True)
        if X.is_pct(p, d):
            hbs.cell(r, 6).number_format = '0.0"%"'   # unit carried only by the number format

rv = [["patient_id", "patient_name", "dob", "review_date", "review_type", "review_mode", "completed", "outcome", "reviewed_by"]]
RVROW = {}; RVNOTE = []
for (pid, name, dob, d, typ, comp, st, by, note, mode) in X.reviews:
    rv.append([pid, name, dob, d, typ, mode, comp, X.OUTCOME_CODE[st], by]); RVROW.setdefault(pid, []).append(len(rv))
    if note: RVNOTE.append((len(rv), note))
rvs = sheet("Reviews", rv, widths=[11, 16, 13, 13, 18, 13, 11, 16, 12])
for r in range(2, len(rv) + 1):
    rvs.cell(r, 8).number_format = X.OUTCOME_FMT      # the outcome's meaning lives only in the number format
    if (rv[r-1][0], rv[r-1][3]) in X.STRUCK_RV:
        for c in range(1, 10): rvs.cell(r, c).font = Font(strike=True)
        rvs.cell(r, 7).value = None; rvs.cell(r, 8).value = None   # v11: struck entry carries no completed/outcome (reviewer: remove conflict)
for (r, note) in RVNOTE:
    c = Comment(note, "Practice manager"); c.width = 280; c.height = 70
    rvs.cell(r, 4).comment = c


EQ = [["Clinical equipment calibration register — Millbrook Health Centre", "", "", "", "", "", ""],
      ["Devices must not be used for patient testing after their calibration due date. Book recalibration with the supplier before the due date.", "", "", "", "", "", ""],
      ["", "", "", "", "", "", ""],
      ["asset_id", "device", "location", "serial_no", "last_calibrated", "calibration_due", "status"]]
EQROWS = [
 ("EQ-01", "BP monitor (automated)", "Room 1", "OM-77213", dt.date(2026,3,4), dt.date(2027,3,4), "In service"),
 ("EQ-02", "BP monitor (automated)", "Room 2", "OM-77214", dt.date(2026,3,4), dt.date(2027,3,4), "In service"),
 ("EQ-03", "BP monitor (automated)", "Treatment room", "OM-80391", dt.date(2025,11,18), dt.date(2026,11,18), "In service"),
 ("EQ-04", "Weighing scales (class III)", "Nurse room", "SE-4410", dt.date(2026,1,12), dt.date(2027,1,12), "In service"),
 ("EQ-05", "Height measure", "Nurse room", "SE-2207", dt.date(2025,10,6), dt.date(2026,10,6), "In service"),
 ("EQ-06", "ECG machine", "Treatment room", "CA-118833", dt.date(2026,2,20), dt.date(2027,2,20), "In service"),
 ("EQ-07", "HbA1c analyser (point of care)", "Diabetes clinic room", "AFX-30562", dt.date(2026,1,2), dt.date(2026,7,2), "In service"),
 ("EQ-08", "Spirometer", "Room 3", "VT-55109", dt.date(2026,4,15), dt.date(2027,4,15), "In service"),
 ("EQ-09", "Vaccine fridge thermometer", "Dispensary", "TM-9021", dt.date(2026,6,1), dt.date(2027,6,1), "In service"),
 ("EQ-10", "Vaccine fridge thermometer", "Treatment room", "TM-9022", dt.date(2026,6,1), dt.date(2027,6,1), "In service"),
 ("EQ-11", "Doppler (ABPI)", "Nurse room", "HD-6614", dt.date(2025,9,9), dt.date(2026,9,9), "Out for repair"),
 ("EQ-12", "Pulse oximeter", "Room 1", "NO-30118", dt.date(2026,5,22), dt.date(2027,5,22), "In service"),
 ("EQ-13", "Monofilament kit (foot checks)", "Diabetes clinic room", "-", dt.date(2026,6,30), dt.date(2026,12,31), "In service"),
]
for r in EQROWS: EQ.append(list(r))
sheet("Equipment", EQ, header_row=4, widths=[9, 30, 22, 12, 15, 15, 14], title_rows=(1,))

ST = [["Clinical staff — Millbrook Health Centre", "", ""],
      ["Healthcare assistants can take bloods, do foot checks and record measurements for a diabetes review, but they cannot sign off an annual review. An annual review must be completed and signed off by a GP or a practice nurse.", "", ""],
      ["", "", ""],
      ["staff_id", "name", "role"]]
for row in X.STAFF: ST.append(list(row))
sheet("Staff", ST, header_row=4, widths=[10, 18, 22], title_rows=(1,))

LC = [["Lab corrections — internal working tab", "", "", ""], ["", "", "", ""],
      ["patient_id", "test_date", "action", "reason"]]
for (p, d) in sorted(X.VOIDED):
    LC.append([p, d, "Voided", "Sample mislabelled at the lab; result withdrawn and not valid for reporting."])
lcs = sheet("Lab corrections", LC, header_row=3, widths=[11, 13, 9, 80], title_rows=(1,))
lcs.sheet_state = "hidden"

NREG, NHB, NRV = len(reg), len(hb), len(rv)
_win = 'DATE(2025,10,1)'
DRAFT = [
 ["Draft coverage figures (prepared by the audit clerk — please check before sending)", ""], ["", ""],
 ["Metric", "Count"],
 ["Registered patients", f"=COUNTA(Register!$A$2:$A${NREG})"],
 ["HbA1c monitored (last 12m)", f"=SUMPRODUCT(--(COUNTIFS('HbA1c lab export'!$A$2:$A${NHB},Register!$A$2:$A${NREG},'HbA1c lab export'!$E$2:$E${NHB},\">=\"&{_win})>0))"],
 ["Reviews completed (last 12m)", f"=SUMPRODUCT(--(COUNTIFS(Reviews!$A$2:$A${NRV},Register!$A$2:$A${NREG},Reviews!$G$2:$G${NRV},\"TRUE*\",Reviews!$D$2:$D${NRV},\">=\"&{_win},Reviews!$D$2:$D${NRV},\"<=\"&DATE(2026,9,30))>0))"],
 ["Overdue for review", "=B4-B6"],
 ["HbA1c coverage %", "=ROUND(B5/B4*100,1)"],
 ["Review coverage %", "=ROUND(B6/B4*100,1)"],
]
DRAFT_CACHE = {"B4": X.naive["registered"], "B5": X.naive["monitored"], "B6": X.naive["reviewed"],
               "B7": X.naive["overdue"], "B8": X.naive["hcov"], "B9": X.naive["rcov"]}
sheet("Draft summary", DRAFT, header_row=3, widths=[34, 10], title_rows=(1,))
wb.save(OUT)

# ---- post-pass: embed the letter picture on the HbA1c results sheet, anchored at I2 ----
HB_SHEET = "xl/worksheets/sheet4.xml"
DRAFT_SHEET = "xl/worksheets/sheet9.xml"
tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    names = zin.namelist()
    relp = "xl/worksheets/_rels/sheet4.xml.rels"
    assert relp not in names and "xl/drawings/drawing1.xml" not in names
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == HB_SHEET:
            x = data.decode()
            if "xmlns:r=" not in x[:600]:
                x = x.replace("<worksheet ", '<worksheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
            x = x.replace("</worksheet>", '<drawing r:id="rIdImg1"/></worksheet>')
            data = x.encode()
        if item.filename == "xl/workbook.xml":
            data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()   # values are baked
        if item.filename == DRAFT_SHEET:
            x = data.decode()
            for ref, v in DRAFT_CACHE.items():
                x, n = re.subn(rf'(<c r="{ref}"[^>]*>)(<f>.*?</f>)(?:<v\s*/>|<v>[^<]*</v>)?(</c>)', rf'\g<1>\g<2><v>{float(v)!r}</v>\g<3>', x)
                assert n == 1, ref
            data = x.encode()
        if item.filename == "xl/_rels/workbook.xml.rels":
            data = data.decode().replace("</Relationships>", '<Relationship Id="rIdCalc1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/calcChain" Target="calcChain.xml"/></Relationships>').encode()
        if item.filename == "[Content_Types].xml":
            ct = data.decode()
            ct = ct.replace("</Types>", '<Override PartName="/xl/calcChain.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.calcChain+xml"/></Types>')
            if 'Extension="png"' not in ct:
                ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
            ct = ct.replace("</Types>", '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/></Types>')
            data = ct.encode()
        zout.writestr(item, data)
    cx, cy = int(750 * 9525), int(930 * 9525)   # v11d: native size (picture check: readable)
    zout.writestr("xl/drawings/drawing1.xml",
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<xdr:oneCellAnchor><xdr:from><xdr:col>8</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>1</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{cx}" cy="{cy}"/>'
        '<xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic>'
        '<xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels",
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "lab_letter.png"), "xl/media/image1.png")
    zout.writestr("xl/calcChain.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><calcChain xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        + "".join(f'<c r="B{r}" i="9"/>' for r in range(4, 10)) + '</calcChain>')
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)

def hbrow(p, pred):
    return [r for (r, d, s) in HBROW[p] if pred(d, s)]
refs = {
    "register_dmr130": f"Register!H{REGROW['DMR-130']}",
    "lab_corrections": "Lab corrections!A4:D4",
    "picture": "HbA1c lab export!I2",
    "withdrawn_rows": {p: hbrow(p, lambda d, s: X.withdrawn(s, d)) for p in X.WITHDRAWN_PTS},
    "decoy_rows": {p: hbrow(p, lambda d, s: X.withdrawn(s, d)) for p in X.DECOY_JULY_B},
    "dmr126_misfiled": hbrow("DMR-126", lambda d, s: d == dt.date(2026, 7, 1)),
    "dmr105_review": RVROW["DMR-105"],
    "dmr104_future": hbrow("DMR-104", lambda d, s: d.year == 2027),
    "dmr112": hbrow("DMR-112", lambda d, s: d == dt.date(2026, 6, 18)),
    "dmr125": hbrow("DMR-125", lambda d, s: d == dt.date(2026, 5, 10)),
    "pct_rows": {p: hbrow(p, lambda d, s, p=p: X.is_pct(p, d)) for p in X.PCT_ROWS},
    "poc_late": {p: hbrow(p, lambda d, s: X.poc_invalid(s, d)) for p in X.POC_LATE},
    "equipment_poc": "Equipment!A11:G11",
    "dmr137": RVROW["DMR-137"], "dmr109": RVROW["DMR-109"],
    "dna_rows": {p: RVROW[p] for p in X.DNA_PTS},
    "hca_rows": {p: RVROW[p] for p in X.HCA_ONLY}, "hca_decoy": RVROW[X.HCA_DECOY],
    "wrong_year": {p: RVROW[p] for p in X.WRONG_YEAR}, "decoy_note": {p: RVROW[p] for p in X.DECOY_NOTE},
    "staff_rule": "Staff!A2", "staff_rows": "Staff!A5:C12",
    "defn_struck": "Definitions!A8:B9",
    "poc_only": {p: hbrow(p, lambda d, s, p=p: (p, d) in X.POC_ONLY) for p in X.POC_ONLY_PTS},
    "phone_rows": {p: [RVROW[p][i] for i, r in enumerate([r for r in X.reviews if r[0] == p]) if r[4] == "Annual review"] for p in sorted(X.PHONE_PTS)},
    "struck_hb": {p: hbrow(p, lambda d, s, p=p: (p, d) in X.STRUCK_HB) for p in ("DMR-120", "DMR-155", "DMR-134")},
    "struck_rv": {p: [RVROW[p][i] for i, (q, dd) in enumerate([(r[0], r[3]) for r in X.reviews if r[0] == p]) if (q, dd) in X.STRUCK_RV] for p in ("DMR-106", "DMR-142", "DMR-145")},
}
json.dump(refs, open(os.path.join(HERE, "refs.json"), "w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes"); print(json.dumps(refs))
