"""Emit workbook.xlsx for the Harrowfield & Tensbury ICB check of Wexcombe's September 2026 elective EBD charges.
openpyxl for cells/styles/formulas, then a zip post-pass that bakes cached values into formula cells and embeds the
signed data-challenge outcome (letter.png) as an uncaptioned picture on the Challenges tab."""
import os, re, sys, zipfile, shutil, html, json
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
GBP = '"£"#,##0.00'; INT = '#,##0'; DATE = 'dd/mm/yyyy'; PCT = '0%'
HFONT = Font(name="Calibri", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="1F4E79")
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

SP = X.SPELLS; NSP = len(SP); S0 = 2; SL = S0 + NSP - 1; TOTR = SL + 2   # schedule rows
NT = len(X.TARIFF)

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
for col, w in zip("ABCD", (22, 78, 14, 8)): rm.column_dimensions[col].width = w
rm["A1"] = "Harrowfield & Tensbury ICB - acute contract monitoring"; rm["A1"].font = Font(bold=True, size=14)
rm["A2"] = "Wexcombe Hospitals NHS Foundation Trust  |  2026/27 contract HTICB-WHT-2627  |  Contracting & Performance"; rm["A2"].font = Font(italic=True, size=10, color="595959")
info = [("Purpose", "Validation of the trust's elective excess bed day (EBD) charges for activity discharged in September 2026 (month 6), before the month 6 invoice is paid."),
        ("Sources", "EBD schedule = trust's month 6 elective SLAM backing data (received 09/10/2026). Non-elective = month 6 SUS non-elective spells. M5 schedule = month 5 elective EBD schedule as paid. Critical care = trust ACP extract (all spells). Ward transfers and coding queries = trust PAS and coding extracts. Practices = ICB practice list. Tariff = 2026/27 elective trim points and EBD prices with the trust MFF applied."),
        ("Contract", "Payment rules transcribed from the 2026/27 contract and its variations on the Contract notes tab."),
        ("Status", "Month 6 validation in progress. Month 5 challenge filed 15/09/2026 (Challenges tab).")]
for i, (a, b) in enumerate(info, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=True)
    rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True, vertical="top")
rm["A9"] = "Version log"; rm["A9"].font = Font(bold=True, size=12)
header(rm, 10, ["Date", "Change", "By", "Ver"])
vlog = [(X.D(2026, 4, 14), "Workbook set up for 2026/27 from the signed contract; tariff tab loaded", "DH", "v1"),
        (X.D(2026, 7, 8), "Practice list refreshed (July)", "SM", "v2"),
        (X.D(2026, 9, 15), "Month 5 challenge filed", "DH", "v3"),
        (X.D(2026, 9, 2), "Contract notes and practice list checked", "DH", "v4"),
        (X.D(2026, 10, 9), "Month 6 EBD schedule and ACP extract loaded", "SM", "v5")]
vlog.sort()
for i, v in enumerate(vlog, 11):
    for j, val in enumerate(v, 1):
        c = rm.cell(row=i, column=j, value=val)
        if j == 1: c.number_format = DATE
rm["A18"] = "Checks"; rm["A18"].font = Font(bold=True, size=12)
header(rm, 19, ["Check", "Formula", "Value", ""])
chk = [("Spells on schedule", f"=COUNTA('EBD schedule'!A{S0}:A{SL})", NSP, INT),
       ("Spells with excess days", f"=COUNTIF('EBD schedule'!O{S0}:O{SL},\">0\")", sum(X.billed_excess(s) > 0 for s in SP), INT),
       ("Schedule total = invoice line", f"=ROUND('EBD schedule'!Q{TOTR}-Invoice!D9,2)", 0.0, GBP),
       ("ACP periods loaded", "=COUNTA('Critical care'!A2:A200)", len(X.ACP), INT)]
for i, (a, f, v, fm) in enumerate(chk, 20):
    rm.cell(row=i, column=1, value=a); rm.cell(row=i, column=2, value=f[1:]).font = Font(color="808080", size=9)
    put(rm, i, 3, f, fm, v)

# ======================= Contract notes =======================
ct = wb.create_sheet("Contract notes")
ct["A1"] = "Contract HTICB-WHT-2627 - payment rules for elective excess bed days (transcribed)"; ct["A1"].font = Font(bold=True, size=12)
header(ct, 3, ["Ref", "Heading", "Term"], [8, 24, 112])
TERMS = [
 ("1.1", "Parties", "Harrowfield & Tensbury ICB (Commissioner) and Wexcombe Hospitals NHS Foundation Trust (Provider)."),
 ("1.2", "Term", "1 April 2026 to 31 March 2027 (NHS Standard Contract 2026/27, full length)."),
 ("2.1", "Payment basis", "Elective activity is paid at unit prices under the variable element of the aligned payment and incentive arrangement; non-elective activity is within the fixed element."),
 ("3.1", "Invoicing", "Provider invoices monthly in arrears with SLAM backing data. Commissioner raises any challenge within 20 working days of receipt."),
 ("5.1", "EBD - eligible patients", "Excess bed days are payable only for patients registered with a GP practice in Harrowfield & Tensbury ICB, as shown on the ICB practice list."),
 ("5.2", "EBD - length of stay", "Length of stay is the number of changes of calendar day between admission and discharge, less any days the patient spent in adult critical care during the spell."),
 ("5.3", "EBD - excess days", "Excess bed days = length of stay less the trim point, and not less than zero. The trim point is the elective trim point for the spell's HRG, subject to a minimum of 5 days."),
 ("5.4", "EBD - price", "Each excess bed day is paid at the elective EBD unit price for the HRG (Tariff tab; trust market forces factor already applied)."),
 ("5.5", "EBD - local variation", "Local variation LV-2025-02 (enhanced orthopaedic recovery pathway): excess bed days on spells grouped to HRG chapter HN are paid at 115% of the EBD unit price (local price factor, Tariff tab)."),
 ("5.6", "Data challenges", "Outcomes agreed through the monthly data challenge process apply to the invoice for the month of discharge concerned."),
 ("6.1", "Payment terms", "Undisputed amounts paid within 30 days of a valid invoice."),
 ("9.1", "CV-04", "Signed 12 May 2026: Schedule 2 service specifications updated (spinal surgery)."),
 ("9.2", "CV-07", "Signed 27 August 2026: varies Schedule 3 (local prices) for activity discharged on or after 1 September 2026."),
 ("10.1", "Dispute resolution", "Per General Condition 14."),
]
STRIKE_ROW = CV_ROW = None
for i, (a, b, c) in enumerate(TERMS, 4):
    struck = a == "5.5"
    for j, v in enumerate((a, b, c), 1):
        cell = ct.cell(row=i, column=j, value=v); cell.alignment = Alignment(wrap_text=True, vertical="top")
        if struck: cell.font = Font(strike=True)
    if struck: STRIKE_ROW = i
    if a == "9.2": CV_ROW = i
RULE_ROWS = {t[0]: 4 + k for k, t in enumerate(TERMS)}

# ======================= Invoice =======================
iv = wb.create_sheet("Invoice")
iv["A1"] = "Wexcombe Hospitals NHS FT - invoice WHT-INV-26-06-114 (month 6, September 2026) - summary"; iv["A1"].font = Font(bold=True, size=12)
iv["A2"] = "Received 09/10/2026. Lines as invoiced."; iv["A2"].font = Font(italic=True, color="595959")
header(iv, 4, ["Line", "Point of delivery", "Activity", "Amount"], [6, 46, 12, 16])
INV = [(1, "Elective inpatient spells", 1186, 4386214.00), (2, "Day cases", 3402, 2871488.00), (3, "Outpatient first attendances", 9864, 1608032.00),
       (4, "Outpatient follow-ups", 15022, 1381860.00)]
for i, l in enumerate(INV, 5):
    put(iv, i, 1, l[0]); put(iv, i, 2, l[1]); put(iv, i, 3, l[2], INT); put(iv, i, 4, l[3], GBP)
put(iv, 9, 1, 5); put(iv, 9, 2, "Elective excess bed days (per EBD schedule)"); put(iv, 9, 3, f"='EBD schedule'!O{TOTR}", INT, sum(X.billed_excess(s) for s in SP))
put(iv, 9, 4, f"='EBD schedule'!Q{TOTR}", GBP, X.INVOICED)
put(iv, 10, 2, "Total variable element, month 6", font=Font(bold=True))
put(iv, 10, 4, "=SUM(D5:D9)", GBP, round(sum(l[3] for l in INV) + X.INVOICED, 2), font=Font(bold=True))

# ======================= EBD schedule =======================
sh = wb.create_sheet("EBD schedule")
header(sh, 1, ["Spell ID", "Local patient ID", "NHS number", "GP practice", "Commissioner", "Admission method", "Admitted", "Discharged",
               "Treatment function", "HRG", "Spell HRG", "FCEs", "LoS", "Trim point", "Excess days", "EBD price", "EBD amount"],
       [11, 13, 13, 10, 13, 10, 11, 11, 10, 8, 9, 6, 6, 8, 8, 10, 12])
SHROW = {}
for i, s in enumerate(SP, S0):
    tf = X.spec(s["hrg"])[0]
    vals = [s["id"], s["pat"], s["nhs"], s["practice"], "15X - H&T ICB", s["method"], s["adm_dt"], s["dis_dt"], tf, s["hrg"], s["spell_hrg"], s["episodes"]]
    fm = [None, None, None, None, None, None, DATE, DATE, None, None, None, INT]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(sh, i, j, v, f)
    t = X.TAR[s["hrg"]]
    put(sh, i, 13, f"=INT(H{i})-INT(G{i})", INT, s["los"])
    put(sh, i, 14, f"=VLOOKUP(J{i},Tariff!$A$4:$D${3+NT},3,FALSE)", INT, t["trim"])
    put(sh, i, 15, f"=MAX(0,M{i}-N{i})", INT, X.billed_excess(s))
    put(sh, i, 16, f"=VLOOKUP(J{i},Tariff!$A$4:$E${3+NT},4,FALSE)*VLOOKUP(J{i},Tariff!$A$4:$E${3+NT},5,FALSE)", GBP, t["price"] * X.lfac(s["hrg"]))
    put(sh, i, 17, f"=O{i}*P{i}", GBP, X.billed_excess(s) * t["price"] * X.lfac(s["hrg"]))
    SHROW[s["id"]] = i
put(sh, TOTR, 1, "Total", font=Font(bold=True))
put(sh, TOTR, 17, f"=SUM(Q{S0}:Q{SL})", INT, sum(X.billed_excess(s) for s in SP), font=Font(bold=True))
put(sh, TOTR, 15, f"=SUM(O{S0}:O{SL})", GBP, X.INVOICED, font=Font(bold=True))
sh.freeze_panes = "A2"; sh.auto_filter.ref = f"A1:Q{SL}"

# ======================= Critical care =======================
cc = wb.create_sheet("Critical care")
header(cc, 1, ["Spell ID", "NHS number", "Unit", "Level of care", "Start", "End", "Critical care days"], [11, 13, 9, 12, 11, 11, 10])
CCROW = {}
for i, a in enumerate(X.ACP, 2):
    for j, (v, f) in enumerate(zip([a["spell"], a["nhs"], a["unit"], a["level"], a["start"], a["end"]], [None, None, None, None, DATE, DATE]), 1): put(cc, i, j, v, f)
    put(cc, i, 7, f"=F{i}-E{i}", INT, a["days"])
    CCROW.setdefault(a["spell"], i); CCROW.setdefault(("nhs", a["nhs"]), i)
cc.freeze_panes = "A2"

# ======================= Practices =======================
pr = wb.create_sheet("Practices")
header(pr, 1, ["Practice code", "Practice", "PCN", "ICB"], [12, 28, 8, 26])
PRROW = {}
for i, p in enumerate(sorted(X.PRACTICES, key=lambda p: p["name"]), 2):
    for j, v in enumerate((p["code"], p["name"], p["pcn"], p["icb"]), 1): pr.cell(row=i, column=j, value=v)
    PRROW[p["code"]] = i
pr.freeze_panes = "A2"

# ======================= Tariff =======================
tf = wb.create_sheet("Tariff")
tf["A1"] = "2026/27 elective trim points and EBD unit prices (national prices x trust MFF), HRGs used by the trust"; tf["A1"].font = Font(bold=True)
header(tf, 3, ["HRG", "Description", "Elective trim point (days)", "EBD unit price", "Local price factor"], [8, 66, 12, 12, 11])
TFROW = {}
for i, t in enumerate(X.TARIFF, 4):
    put(tf, i, 1, t[0]); put(tf, i, 2, t[1]); put(tf, i, 3, t[2], INT); put(tf, i, 4, t[3], GBP); put(tf, i, 5, X.lfac(t[0]), "0.00"); TFROW[t[0]] = i

# ======================= Challenges (month 5 as filed + pasted outcome) =======================
ch = wb.create_sheet("Challenges")
ch["A1"] = "Month 5 (August 2026 discharges) - elective EBD challenge as filed 15/09/2026"; ch["A1"].font = Font(bold=True, size=12)
header(ch, 4, ["HRG", "Excess days billed", "Excess days validated", "EBD unit price", "Local price factor", "Amount billed", "Amount validated", "Challenge"], [9, 11, 11, 11, 10, 13, 13, 12])
for i, (h, db, dv) in enumerate(X.AUG, 5):
    pr_, fa = X.TAR[h]["price"], X.lfac(h)
    put(ch, i, 1, h); put(ch, i, 2, db, INT); put(ch, i, 3, dv, INT)
    put(ch, i, 4, f"=VLOOKUP(A{i},Tariff!$A$4:$E${3+NT},4,FALSE)", GBP, pr_)
    put(ch, i, 5, f"=VLOOKUP(A{i},Tariff!$A$4:$E${3+NT},5,FALSE)", "0.00", fa)
    put(ch, i, 6, f"=B{i}*D{i}*E{i}", GBP, db * pr_ * fa)
    put(ch, i, 7, f"=C{i}*D{i}*E{i}", GBP, dv * pr_ * fa)
    put(ch, i, 8, f"=F{i}-G{i}", GBP, (db - dv) * pr_ * fa)
ar = 5 + len(X.AUG)
put(ch, ar, 1, "Total", font=Font(bold=True))
for col in (6, 7, 8):
    L = CL(col); put(ch, ar, col, f"=SUM({L}5:{L}{ar-1})", GBP,
                     sum(((db if col == 6 else dv if col == 7 else db - dv) * X.TAR[h]["price"] * X.lfac(h)) for h, db, dv in X.AUG), font=Font(bold=True))
ch.cell(row=ar + 2, column=1, value="Status: agreed by trust 29/09/2026, credit note WHT-CN-26-05-031.").font = Font(italic=True, color="595959")
PIC_ANCHOR = (9, 3)   # col J (0-based 9), row 4 (0-based 3)

# ======================= v6 noise tabs =======================
DT = 'dd/mm/yyyy hh:mm'
ne = wb.create_sheet("Non-elective")
ne["A1"] = "Month 6 non-elective spells (fixed element - for activity monitoring only; not invoiced at unit prices)"; ne["A1"].font = Font(bold=True)
header(ne, 3, ["Spell ID", "NHS number", "GP practice", "Admission method", "Admitted", "Discharged", "HRG", "LoS", "Non-elective trim point", "Days over trim"],
       [11, 13, 10, 10, 15, 15, 8, 6, 10, 9])
for i, x in enumerate(X.NONEL, 4):
    for j, (v, f) in enumerate(zip([x["id"], x["nhs"], x["practice"], x["method"], x["adm"], x["dis"], x["hrg"]], [None, None, None, None, DATE, DATE, None]), 1): put(ne, i, j, v, f)
    put(ne, i, 8, f"=INT(F{i})-INT(E{i})", INT, x["los"]); put(ne, i, 9, x["trim"], INT); put(ne, i, 10, f"=MAX(0,H{i}-I{i})", INT, max(0, x["los"] - x["trim"]))
ne.freeze_panes = "A4"
m5 = wb.create_sheet("M5 schedule")
m5["A1"] = "Month 5 (August 2026 discharges) elective EBD schedule - as received 08/09/2026 and paid after challenge"; m5["A1"].font = Font(bold=True)
header(m5, 3, ["Spell ID", "NHS number", "GP practice", "Admitted", "Discharged", "HRG", "LoS", "Trim point", "Excess days", "EBD amount"], [11, 13, 10, 11, 11, 8, 6, 8, 8, 12])
for i, x in enumerate(X.M5, 4):
    for j, (v, f) in enumerate(zip([x["id"], x["nhs"], x["practice"], x["adm"], x["dis"], x["hrg"], x["los"], x["trim"], x["ex"], x["amt"]],
                                   [None, None, None, DATE, DATE, None, INT, INT, INT, GBP]), 1): put(m5, i, j, v, f)
m5l = 3 + len(X.M5)
put(m5, m5l + 2, 1, "Total", font=Font(bold=True)); put(m5, m5l + 2, 9, f"=SUM(I4:I{m5l})", INT, sum(x["ex"] for x in X.M5), font=Font(bold=True))
put(m5, m5l + 2, 10, f"=SUM(J4:J{m5l})", GBP, round(sum(x["amt"] for x in X.M5), 2), font=Font(bold=True))
m5.freeze_panes = "A4"
wt = wb.create_sheet("Ward transfers")
header(wt, 1, ["Spell ID", "Transfer time", "From", "To"], [11, 16, 24, 24])
for i, r in enumerate(X.XFER, 2):
    put(wt, i, 1, r["spell"]); put(wt, i, 2, r["when"], DT); put(wt, i, 3, r["frm"]); put(wt, i, 4, r["to"])
wt.freeze_panes = "A2"
cq = wb.create_sheet("Coding queries")
header(cq, 1, ["Spell ID", "Raised", "Query", "Status", "Outcome", "Closed"], [11, 11, 52, 8, 24, 11])
for i, r in enumerate(X.CQ, 2):
    for j, (v, f) in enumerate(zip([r["spell"], r["raised"], r["query"], r["status"], r["outcome"], r["closed"]], [None, DATE, None, None, None, DATE]), 1): put(cq, i, j, v, f)
order = ["Read me", "Contract notes", "Invoice", "EBD schedule", "Non-elective", "M5 schedule", "Critical care", "Ward transfers", "Coding queries", "Practices", "Tariff", "Challenges"]
wb._sheets = [wb[n] for n in order]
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
    tgt = paths["Challenges"]; tname = tgt.split("/")[-1]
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
    cx, cy = int(850 * 9525 * 0.72), int(575 * 9525 * 0.72)
    drawing = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        f'<xdr:oneCellAnchor><xdr:from><xdr:col>{PIC_ANCHOR[0]}</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>{PIC_ANCHOR[1]}</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/drawing1.xml", drawing)
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "letter.png"), "xl/media/image1.png")
    relp = f"xl/worksheets/_rels/{tname}.rels"; assert relp not in zin.namelist()
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)

REFS = dict(strike_row=STRIKE_ROW, cv_row=CV_ROW, rule_rows=RULE_ROWS, sched_first=S0, sched_last=SL, sched_total=TOTR,
            spell_rows={s["id"]: SHROW[s["id"]] for s in SP if s["charged"]}, timed_rows={s["id"]: SHROW[s["id"]] for s in X.TIMED}, regroup_rows={x["id"]: SHROW[x["id"]] for x, h in X.REGROUP},
            mffd=[s["id"] for s in X.MFFD_SPELLS], cc_rows={s["id"]: CCROW[s["id"]] for s in X.CC_SPELLS},
            miskey_rows={s["id"]: CCROW[("nhs", s["nhs"])] for s in X.MISKEY}, decoy_rows={t["id"]: CCROW[t["id"]] for t, o in X.DECOY},
            decoy_owner={t["id"]: (o["id"], SHROW[o["id"]]) for t, o in X.DECOY},
            other=[(s["id"], s["practice"], PRROW[s["practice"]]) for s in X.OTHER_SPELLS],
            tariff_rows={h: TFROW[h] for h in X.HRGS}, floor_rows={h: TFROW[h] for h in X.FLOOR_HRGS},
            aug_rows=(5, ar), pic="Challenges!J4", n_cached=len(CACHE))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells")
