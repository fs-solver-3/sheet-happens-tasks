"""Emit workbook.xlsx for the Kingsmere RTT validation (census 30 Sep 2026). openpyxl for cells/styles/formulas, then a
zip post-pass that bakes cached values into formula cells and embeds the signed validation sign-off as a picture."""
import os, re, sys, zipfile, shutil, html, json, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as CL
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
INT = '#,##0'; DATE = 'dd/mm/yyyy'; PCT = '0.0%'
HFONT = Font(name="Calibri", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="244062")
CACHE = {}
wb = openpyxl.Workbook(); wb.remove(wb.active)

def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font = HFONT; cell.fill = HFILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[CL(j)].width = w
def put(ws, r, c, v, fmt=None, cached=None, font=None):
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if font: cell.font = font
    if isinstance(v, str) and v.startswith("="): CACHE[(ws.title, cell.coordinate)] = cached
    return cell

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
for col, w in zip("ABCD", (22, 80, 14, 8)): rm.column_dimensions[col].width = w
rm["A1"] = "Kingsmere University Hospitals NHS Trust - RTT waiting list validation"; rm["A1"].font = Font(bold=True, size=14)
rm["A2"] = "Elective Access Team  |  Board report: incomplete pathways and 52-week waiters"; rm["A2"].font = Font(italic=True, size=10, color="595959")
info = [("Census date", X.CENSUS), ("Purpose", "Validated incomplete RTT pathways and long waiters by treatment function for the October Board report (census 30/09/2026)."),
        ("Sources", "PTL = PAS open-pathway extract at census. Outcomes = PAS RTT outcome extract, July-September 2026. Rebooking log = booking centre log of first-appointment DNAs. Validation = weekly validation sign-off and notes."),
        ("Status", "Draft. The September Board figures (Board summary tab) were taken straight from the PTL.")]
for i, (a, b) in enumerate(info, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=True)
    c = rm.cell(row=i, column=2, value=b); c.alignment = Alignment(wrap_text=True, vertical="top")
    if isinstance(b, dt.date): c.number_format = DATE; c.alignment = Alignment(horizontal="left")
rm["A9"] = "Version log"; rm["A9"].font = Font(bold=True, size=12)
header(rm, 10, ["Date", "Change", "By", "Ver"])
vlog = [(X.D(2026, 4, 8), "Workbook set up for 2026/27; access policy transcribed", "JP", "v1"),
        (X.D(2026, 7, 1), "PAS replaced (Lorenzo to Nova); RTT pathways re-issued with new pathway IDs", "IT", "v2"),
        (X.D(2026, 9, 4), "Treatment function list and service managers refreshed", "JP", "v3"),
        (X.D(2026, 10, 1), "Census extracts loaded (PTL, outcomes, rebooking log)", "SK", "v4")]
for i, v in enumerate(vlog, 11):
    for j, val in enumerate(v, 1):
        c = rm.cell(row=i, column=j, value=val)
        if j == 1: c.number_format = DATE

# ======================= Policy =======================
po = wb.create_sheet("Access policy")
po["A1"] = "Elective Access Policy (v6, 2026/27) - RTT counting rules (transcribed)"; po["A1"].font = Font(bold=True, size=12)
header(po, 3, ["Ref", "Heading", "Rule"], [7, 26, 112])
RULES = [
 ("3.1", "Scope", "Consultant-led referral to treatment (RTT) pathways for all commissioners, reported by treatment function."),
 ("4.1", "Clock start", "The clock starts on the date the trust receives the referral, or on a new clock start under 6.3."),
 ("5.1", "Incomplete pathway", "An incomplete pathway is one whose RTT clock is still running at the census date."),
 ("5.2", "Waiting time", "Waiting time is the number of completed weeks from the clock start to the census date."),
 ("5.3", "Clock stops", "A clock stops on the date of an RTT outcome 30 (start of first definitive treatment), 32 (start of active monitoring initiated by the clinician), 34 (decision not to treat), 35 (patient declined offered treatment) or 36 (patient died before treatment). Outcomes 10, 20 and 21 do not stop the clock."),
 ("5.4", "Treatment elsewhere", "Treatment delivered by an independent sector provider under trust insourcing stops the clock on the treatment date."),
 ("6.3", "First-appointment DNA", "Where a patient does not attend their first outpatient appointment, the original clock is nullified and a new clock starts on the date the patient contacts the trust to rebook."),
 ("6.4", "Later DNAs", "A DNA of any appointment after the first does not stop, nullify or restart the clock."),
 ("6.5", "Duplicates", "A patient has one RTT pathway per referral. Duplicate pathways are closed and are not reported."),
 ("7.1", "Reporting", "Board figures are incomplete pathways and waiters of 52 completed weeks or more, by treatment function, plus the percentage waiting under 18 weeks. They are counted on the same basis as the trust's national RTT return."),
 ("7.2", "Patient choice", "Pathways flagged PC (patient-choice deferral agreed with the clinician) are excluded from the reported 52-week figure and listed in a separate note."),
 ("8.1", "Validation", "Pathways reviewed by the validation team each week are signed off by the RTT Validation Lead."),
 ("9.1", "Document history", "v6, 1 April 2026: sections 6 and 7 amended to bring Board reporting into line with the national RTT return. Withdrawn text stays in place, struck through, until the policy is reissued."),
]
STRIKE_ROW = None
for i, (a, b, c) in enumerate(RULES, 4):
    for j, v in enumerate((a, b, c), 1):
        cell = po.cell(row=i, column=j, value=v); cell.alignment = Alignment(wrap_text=True, vertical="top")
        if a == "7.2": cell.font = Font(strike=True)
    if a == "7.2": STRIKE_ROW = i
RULE_ROWS = {r[0]: 4 + k for k, r in enumerate(RULES)}

# ======================= PTL =======================
pt = wb.create_sheet("PTL")
header(pt, 1, ["Pathway ID", "NHS number", "Patient", "Treatment function", "Specialty", "Consultant", "Clock start", "Weeks waited", "Created by", "PC flag"],
       [11, 13, 12, 10, 22, 11, 11, 9, 11, 7])
PTROW = {}
for i, p in enumerate(X.PTL, 2):
    vals = [p["id"], p["nhs"], p["name"], p["spec"], X.SPN[p["spec"]], p["cons"], p["start"]]
    for j, v in enumerate(vals, 1): put(pt, i, j, v, DATE if j == 7 else None)
    put(pt, i, 8, f"=INT(('Read me'!$B$4-G{i})/7)", INT, X.weeks(p["start"]))
    put(pt, i, 9, p["created"]); put(pt, i, 10, "PC" if p["pc"] else None)
    PTROW[p["id"]] = i
PTL_LAST = 1 + len(X.PTL)
pt.freeze_panes = "A2"; pt.auto_filter.ref = f"A1:J{PTL_LAST}"

# ======================= Outcomes =======================
oc = wb.create_sheet("Outcomes")
header(oc, 1, ["Pathway ID", "NHS number", "Treatment function", "Outcome date", "RTT outcome", "Description", "Patient", "Clock start"], [11, 13, 10, 11, 9, 40, 12, 11])
OCROW = {}
for i, o in enumerate(X.OUTC, 2):
    desc = X.STOP.get(o["code"]) or X.NONSTOP[o["code"]]
    for j, (v, f) in enumerate(zip([o["pid"], o["nhs"], o["spec"], o["date"], o["code"], desc, o["name"], o["start"]], [None, None, None, DATE, None, None, None, DATE]), 1): put(oc, i, j, v, f)
    OCROW.setdefault((o["pid"], o["nhs"]), i)
    if o.get("reversed"):
        cm = Comment("Jo Pemberton (RTT Validation Lead), 29/09/2026: keyed in error - patient cancelled on the day and was not treated. Clock still running; outcome to be reversed in Nova.", "Jo Pemberton")
        cm.width, cm.height = 300, 90; oc.cell(row=i, column=5).comment = cm
oc.freeze_panes = "A2"; oc.auto_filter.ref = f"A1:H{1+len(X.OUTC)}"

# ======================= Rebooking log =======================
rb = wb.create_sheet("Rebooking log")
header(rb, 1, ["NHS number", "Patient", "Treatment function", "First appointment (DNA)", "Patient contacted to rebook"], [13, 12, 10, 14, 14])
RBROW = {}
for i, r in enumerate(X.REBOOK, 2):
    for j, (v, f) in enumerate(zip([r["nhs"], r["name"], r["spec"], r["dna"], r["rebook"]], [None, None, None, DATE, DATE]), 1): put(rb, i, j, v, f)
    RBROW[(r["nhs"], r["spec"])] = i
rb.freeze_panes = "A2"

# ======================= Treatment functions =======================
tfn = wb.create_sheet("Treatment functions")
header(tfn, 1, ["Code", "Treatment function", "Division", "Service manager"], [7, 24, 18, 18])
DIV = {"110": "Surgery", "120": "Surgery", "130": "Surgery", "101": "Surgery", "100": "Surgery", "330": "Medicine", "320": "Medicine", "502": "Women & Children"}
for i, (c, n) in enumerate(X.SPECS, 2):
    for j, v in enumerate((c, n, DIV[c], f"{X.R.choice(['K.', 'M.', 'S.', 'R.'])} {X.R.choice(X.SURN)}"), 1): tfn.cell(row=i, column=j, value=v)

# ======================= Board summary (September, as reported) =======================
bs = wb.create_sheet("Board summary")
bs["A1"] = "Board summary - draft for October (figures as counted from the PTL)"; bs["A1"].font = Font(bold=True, size=12)
header(bs, 3, ["Treatment function", "Specialty", "Incomplete pathways", "52+ weeks (excl. PC)", "Under 18 weeks"], [10, 24, 13, 12, 13])
for i, (c, n) in enumerate(X.SPECS, 4):
    put(bs, i, 1, c); put(bs, i, 2, n)
    put(bs, i, 3, f'=COUNTIF(PTL!$D$2:$D${PTL_LAST},A{i})', INT, sum(1 for p in X.PTL if p["spec"] == c))
    put(bs, i, 4, f'=COUNTIFS(PTL!$D$2:$D${PTL_LAST},A{i},PTL!$H$2:$H${PTL_LAST},">=52",PTL!$J$2:$J${PTL_LAST},"<>PC")', INT,
        sum(1 for p in X.PTL if p["spec"] == c and X.weeks(p["start"]) >= 52 and not p["pc"]))
    put(bs, i, 5, f'=COUNTIFS(PTL!$D$2:$D${PTL_LAST},A{i},PTL!$H$2:$H${PTL_LAST},"<18")', INT,
        sum(1 for p in X.PTL if p["spec"] == c and X.weeks(p["start"]) < 18))
tr = 4 + len(X.SPECS)
put(bs, tr, 2, "Total", font=Font(bold=True))
for col in (3, 4, 5):
    L = CL(col); put(bs, tr, col, f"=SUM({L}4:{L}{tr-1})", INT, None, font=Font(bold=True))
CACHE[(bs.title, f"C{tr}")] = len(X.PTL)
CACHE[(bs.title, f"D{tr}")] = sum(1 for p in X.PTL if X.weeks(p["start"]) >= 52 and not p["pc"])
CACHE[(bs.title, f"E{tr}")] = sum(1 for p in X.PTL if X.weeks(p["start"]) < 18)
put(bs, tr + 1, 2, "% under 18 weeks"); put(bs, tr + 1, 5, f"=E{tr}/C{tr}", PCT, CACHE[(bs.title, f"E{tr}")] / CACHE[(bs.title, f"C{tr}")])
NPC = sum(1 for p in X.PTL if p["pc"] and X.weeks(p["start"]) >= 52)
put(bs, tr + 3, 2, "PC-flagged 52+ week pathways (reported separately)"); put(bs, tr + 3, 4, f'=COUNTIFS(PTL!$H$2:$H${PTL_LAST},">=52",PTL!$J$2:$J${PTL_LAST},"PC")', INT, NPC)

# ======================= Validation (notes + pasted sign-off) =======================
va = wb.create_sheet("Validation")
va["A1"] = "Weekly validation - notes"; va["A1"].font = Font(bold=True, size=12)
header(va, 3, ["Week ending", "Note", "By"], [11, 70, 6])
NOTES = [(X.D(2026, 9, 9), "Cardiology long waiters reviewed with service manager; all remain open.", "JP"),
         (X.D(2026, 9, 16), "ENT clinic letters chased for 14 pathways; no change to status.", "SK"),
         (X.D(2026, 9, 23), "Ophthalmology cataract list checked against theatre system; no change.", "JP"),
         (X.D(2026, 9, 30), "Week 39 review complete.", "JP")]
for i, n in enumerate(NOTES, 4):
    for j, v in enumerate(n, 1):
        c = va.cell(row=i, column=j, value=v)
        if j == 1: c.number_format = DATE
PIC_SHEET = "Validation"; PIC_ANCHOR = (4, 1)   # col E, row 2

wb.save(OUT)

# ======================= post-pass =======================
def sheet_paths(z):
    wbx = z.read("xl/workbook.xml").decode(); rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rmap = {}
    for m in re.finditer(r'<Relationship [^>]*>', rels):
        t = m.group(0); i = re.search(r'Id="([^"]+)"', t).group(1); tg = re.search(r'Target="/?(?:xl/)?([^"]+)"', t).group(1); rmap[i] = tg
    return {html.unescape(n): "xl/" + rmap[r] for n, r in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx)}
def bake(xml, sheet):
    def rep(m):
        attrs, ref, f = m.group(1), m.group(2), m.group(4)
        if (sheet, ref) not in CACHE: return m.group(0)
        v = CACHE[(sheet, ref)]
        if isinstance(v, str): return f'<c{attrs} t="str"><f>{f}</f><v>{html.escape(v)}</v></c>'
        return f'<c{attrs}><f>{f}</f><v>{repr(float(v))}</v></c>'
    return re.sub(r'<c((?: [a-z]+="[^"]*")*? r="([A-Z]+\d+)"((?: [a-z]+="[^"]*")*))><f>(.*?)</f>(?:<v\s*/>|<v></v>|<v>[^<]*</v>)?</c>', rep, xml)
tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    paths = sheet_paths(zin); rev = {v: k for k, v in paths.items()}
    tgt = paths[PIC_SHEET]; tname = tgt.split("/")[-1]
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev:
            xml = bake(data.decode(), rev[item.filename])
            if item.filename == tgt:
                xml = xml.replace("</worksheet>", '<drawing r:id="rIdImg1"/></worksheet>')
                if 'xmlns:r=' not in xml[:600]:
                    xml = xml.replace("<worksheet ", '<worksheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
            data = xml.encode()
        if item.filename == "xl/workbook.xml": data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()
        if item.filename == "[Content_Types].xml":
            c = data.decode()
            if 'Extension="png"' not in c: c = c.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
            c = c.replace("</Types>", '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/></Types>')
            data = c.encode()
        zout.writestr(item, data)
    cx, cy = int(860 * 9525 * 0.72), int(410 * 9525 * 0.72)
    drawing = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<xdr:oneCellAnchor><xdr:from><xdr:col>{PIC_ANCHOR[0]}</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>{PIC_ANCHOR[1]}</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/drawing1.xml", drawing)
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "signoff.png"), "xl/media/image1.png")
    relp = f"xl/worksheets/_rels/{tname}.rels"; assert relp not in zin.namelist()
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)

REFS = dict(strike_row=STRIKE_ROW, rule_rows=RULE_ROWS, ptl_last=PTL_LAST, pic="Validation!E2",
            t1={p["id"]: (PTROW[p["id"]], OCROW[(p["legacy"], p["nhs"])]) for p in X.T1},
            t2={p["id"]: (PTROW[p["id"]], RBROW[(p["nhs"], p["spec"])]) for p in X.T2},
            t3={p["id"]: PTROW[p["id"]] for p in X.T3}, t4={p["id"]: PTROW[p["id"]] for p in X.T4},
            t5={p["id"]: (PTROW[p["id"]], PTROW[d["id"]]) for p, d in zip(X.T5, X.DUPS)}, t6={p["id"]: (PTROW[p["id"]], OCROW[(p["legacy"], p["nhs"])]) for p in X.T6}, t7={p["id"]: (PTROW[p["id"]], OCROW[(p["id"], p["nhs"])], RBROW[(p["nhs"], p["spec"])]) for p in X.T7}, t8={p["id"]: (PTROW[p["id"]], OCROW[(p["legacy"], p["bad_nhs"])]) for p in X.T8}, n_cached=len(CACHE))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells")
