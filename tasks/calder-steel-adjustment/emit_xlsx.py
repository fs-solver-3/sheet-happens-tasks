"""Emit workbook.xlsx for the Calder Q3 2026 steel adjustment claim. openpyxl for cells/styles/formulas, then a zip
post-pass that bakes cached values into formula cells and embeds the MetalsWire correction notice as a picture."""
import os, re, sys, zipfile, shutil, html, json, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.comments import Comment
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
USD = '"$"#,##0.00'; USD4 = '"$"#,##0.0000'; INT = '#,##0'; PCT = '0.0%'; DATE = 'dd-mmm-yy'; IDXF = '#,##0'
HFONT = Font(name="Calibri", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="2F4F6F")
CACHE = {}
wb = openpyxl.Workbook(); wb.remove(wb.active)

def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font = HFONT; cell.fill = HFILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[openpyxl.utils.get_column_letter(j)].width = w

def put(ws, r, c, v, fmt=None, cached=None, font=None):
    if isinstance(v, float): v = round(v, 6)
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if font: cell.font = font
    if isinstance(v, str) and v.startswith("="): CACHE[(ws.title, cell.coordinate)] = cached
    return cell

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
for col, w in zip("ABCD", (24, 70, 14, 10)): rm.column_dimensions[col].width = w
rm["A1"] = "Calder Stamping Co. - Steel economics, Norvane Seating (Lansing)"; rm["A1"].font = Font(bold=True, size=14)
rm["A2"] = "Sterling Heights, MI  |  Contract NSS-SA-2024-07  |  Owner: Commercial / cost accounting"; rm["A2"].font = Font(italic=True, size=10, color="595959")
info = [("Purpose", "Quarterly steel price adjustment to Norvane Seating under Schedule 7 of the supply agreement."),
        ("Sources", "Contract terms and Appendix B from the signed agreement; HRC weekly index from the MetalsWire data feed; CRC monthly averages from MetalsWire's monthly report; shipments, returns and memos exported from the ERP on 30-Nov-26 (shipments from 1 Jun 2026); remittances from Norvane's supplier portal."),
        ("Currency", "US dollars. Index in US$ per short ton (2,000 lb); weights in lb."),
        ("Status", "Q3 2026 claim to be prepared. Q2 2026 claim filed 12-Aug-26 (tab Q2 claim).")]
for i, (a, b) in enumerate(info, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=True)
    rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)
rm["A9"] = "Version log"; rm["A9"].font = Font(bold=True, size=12)
header(rm, 10, ["Date", "Change", "By", "Ver"])
vlog = [(X.D(2025, 2, 10), "Workbook set up from the signed agreement and Amendment No. 1", "RK", "v1"),
        (X.D(2026, 1, 12), "Q4 2025 index average entered as base (7.1)", "RK", "v2"),
        (X.D(2026, 8, 12), "Q2 2026 claim filed", "LM", "v3"),
        (X.D(2026, 8, 19), "Amendment No. 2 entered", "RK", "v4"),
        (X.D(2026, 11, 30), "ERP export for Q3 loaded (shipments from 1 Jun, returns, memos); index feed refreshed", "LM", "v5")]
for i, v in enumerate(vlog, 11):
    for j, val in enumerate(v, 1):
        c = rm.cell(row=i, column=j, value=val)
        if j == 1: c.number_format = DATE
rm["A18"] = "Checks"; rm["A18"].font = Font(bold=True, size=12)
header(rm, 19, ["Check", "Formula", "Value", ""])
nS, nR, nI = len(X.SHIP_ROWS), len(X.RMAS), len(X.INDEX)
chk = [("Shipment lines loaded", f"=COUNTA(Shipments!A2:A{nS+1})", nS), ("RMA lines loaded", f"=COUNTA(Returns!A2:A{nR+1})", nR),
       ("Index weeks loaded", f"=COUNT(Index!A2:A{nI+1})", nI),
       ("Lansing lines in Q3", f"=COUNTIFS(Shipments!D2:D{nS+1},\"4410\",Shipments!B2:B{nS+1},\">=\"&DATE(2026,7,1),Shipments!B2:B{nS+1},\"<=\"&DATE(2026,9,30))",
        sum(1 for s, _, _ in X.SHIP_ROWS if s.get("shipto_keyed", s["shipto"]) == "4410" and X.Q3a <= X.shown(s) <= X.Q3b))]
for i, (a, f, v) in enumerate(chk, 20):
    rm.cell(row=i, column=1, value=a); rm.cell(row=i, column=2, value=f[1:]).font = Font(color="808080", size=9)
    put(rm, i, 3, f, INT, v)

# ======================= Contract terms =======================
ct = wb.create_sheet("Contract terms")
ct["A1"] = "Supply agreement NSS-SA-2024-07 - key terms (transcribed from the signed agreement and amendments)"; ct["A1"].font = Font(bold=True, size=12)
header(ct, 3, ["Clause", "Heading", "Term"], [8, 22, 110])
B = X.BASE
TERMS = [
 ("1.1", "Parties", "Calder Stamping Co. (Supplier) and Norvane Seating Systems Inc. (Buyer)."),
 ("1.2", "Scope", "Parts listed in Appendix B, shipped to the Buyer's Lansing, MI plant (ship-to 4410)."),
 ("2.1", "Term", "1 January 2025 to 31 December 2027, renewable by written agreement."),
 ("3.1", "Prices", "Piece prices as listed in Appendix B, FCA Supplier's dock, Sterling Heights. Prices exclude the steel adjustment in Schedule 7."),
 ("3.2", "Annual productivity", "1.5% reduction to Appendix B piece prices on each 1 January, already reflected in the current Appendix B."),
 ("4.1", "Payment", "Net 45 days from date of invoice (as amended 14-Aug-26; previously net 60)."),
 ("5.1", "Packaging", "Returnable steel racks per the Buyer's packaging specification NS-PK-12; rack damage charged at cost."),
 ("6.1", "Quality", "Nonconforming parts are returned under the Buyer's RMA process and credited by credit memo at the invoiced price."),
 ("7.1", "Steel - base index", f"Base index per short ton, by the steel index listed for the part in Appendix B: HRC ${B:,.2f} (average of the MetalsWire HRC Midwest weekly assessments for Q4 2025); CRC ${X.CRC_BASE:,.2f} (average of the MetalsWire CRC Midwest monthly averages for October to December 2025)."),
 ("7.2", "Steel - calculation", "Adjustment per piece = (Quarter index - Base index) / 2,000 x blank weight in lb as listed in Appendix B, rounded to the nearest $0.0001. The amount for each part is its pieces x the rounded adjustment per piece, rounded to the nearest cent. A positive result is charged to the Buyer by debit memo; a negative result is credited."),
 ("7.3", "Steel - quarter index", "The Quarter index is taken from the steel index listed for the part in Appendix B, for the calendar quarter before the quarter of shipment. HRC: the average of the MetalsWire HRC Midwest weekly assessments for the weeks ending in that quarter. CRC: the average of the MetalsWire CRC Midwest monthly averages for the three months of that quarter."),
 ("7.4", "Steel - limit", "The adjustment per piece for any quarter shall not exceed 6% of the Appendix B piece price, up or down."),
 ("7.5", "Steel - pieces", "The adjustment applies to pieces shipped to ship-to 4410 in the quarter (by ASN ship date) and invoiced at the Appendix B piece price, net of pieces returned under RMA against shipments made in that quarter. Clerical errors in either party's records are corrected to the actual shipment."),
 ("7.6", "Steel - corrections", "Where MetalsWire corrects a published assessment, the corrected value is used."),
 ("7.7", "Steel - settlement", "Supplier issues one debit or credit memo for each quarter within 45 days of quarter end (as amended 14-Aug-26; previously 60 days). Any interim memo issued for the quarter is deducted from it."),
 ("8.1", "Tooling", "Tooling is Buyer-owned and maintained by Supplier at Supplier's cost; tooling numbers per Appendix B."),
 ("9.1", "Amendment No. 1", "Signed 3 February 2025: Appendix B updated for the NS-46602 reinforcement (new part)."),
 ("9.2", "Amendment No. 2", "Signed 14 August 2026: amends clauses 4.1, 7.4 and 7.7; applies to invoices and adjustments for shipments on or after 1 July 2026."),
 ("10.1", "Governing law", "State of Michigan."),
]
STRIKE_ROW = None
for i, (a, b, c) in enumerate(TERMS, 4):
    for j, v in enumerate((a, b, c), 1):
        # T1: whole row struck (each cell's full text is one struck run); no other struck text in the workbook
        val = CellRichText([TextBlock(InlineFont(strike=True), v)]) if a == "7.4" else v
        cell = ct.cell(row=i, column=j, value=val); cell.alignment = Alignment(wrap_text=True, vertical="top")
    if a == "7.4": STRIKE_ROW = i

# ======================= Appendix B =======================
ap = wb.create_sheet("Appendix B")
ap["A1"] = "Appendix B - parts, piece prices and steel weights (Norvane Lansing)"; ap["A1"].font = Font(bold=True, size=12)
header(ap, 3, ["Customer part", "Calder part", "Description", "Piece price", "Blank weight (lb)", "Net part weight (lb)", "Tool no", "Status", "Steel index"],
       [14, 12, 36, 12, 15, 17, 10, 18, 11])
APROW = {}
for i, p in enumerate(X.PARTS, 4):
    kg = p[0] in X.KG_PARTS
    vals = [p[0], p[1], p[2], p[3], X.P[p[0]]["ap_blank"], X.P[p[0]]["ap_net"], "T-" + p[1][2:], p[6], X.P[p[0]]["idx"]]
    wf = '0.0000" kg"' if kg else '0.00'
    fm = [None, None, None, USD, wf, wf, None, None, None]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ap, i, j, v, f)
    APROW[p[0]] = i
NAP = 3 + len(X.PARTS)

# ======================= Index =======================
ix = wb.create_sheet("Index")
header(ix, 1, ["Week commencing", "HRC Midwest ($/st)", "Source"], [13, 18, 16])
IXROW = {}
for i, r in enumerate(X.INDEX, 2):
    put(ix, i, 1, X.COMMENCE(r["week"]), DATE); put(ix, i, 2, r["published"], IDXF); put(ix, i, 3, "MetalsWire feed")
    IXROW[r["week"]] = i
NIX = len(X.INDEX) + 1
ix["E1"] = "Quarter averages"; ix["E1"].font = Font(bold=True)
for _j, _h in enumerate(["Quarter", "From", "To", "Weeks", "Average"], 5):   # header only E2:I2 (A2:C2 hold the first index week)
    _c = ix.cell(row=2, column=_j, value=_h); _c.font = HFONT; _c.fill = HFILL; _c.alignment = Alignment(wrap_text=True, vertical="center")
for col, w in zip("EFGHI", (10, 11, 11, 8, 11)): ix.column_dimensions[col].width = w
qrow = 3
QROW = {}
for (y, q) in [(2025, 1), (2025, 2), (2025, 3), (2025, 4), (2026, 1), (2026, 2), (2026, 3)]:
    m0 = 3 * (q - 1) + 1; a = X.D(y, m0, 1); b = (X.D(y, m0 + 3, 1) if m0 + 3 <= 12 else X.D(y + 1, 1, 1)) - dt.timedelta(days=1)
    pub, n = X.q_avg_c(y, q, corrected=False)
    put(ix, qrow, 5, f"Q{q} {y}"); put(ix, qrow, 6, a, DATE); put(ix, qrow, 7, b, DATE)
    put(ix, qrow, 8, f"=COUNTIFS($A$2:$A${NIX},\">=\"&F{qrow},$A$2:$A${NIX},\"<=\"&G{qrow})", INT, n)
    put(ix, qrow, 9, f"=AVERAGEIFS($B$2:$B${NIX},$A$2:$A${NIX},\">=\"&F{qrow},$A$2:$A${NIX},\"<=\"&G{qrow})", '#,##0.00', pub)
    QROW[(y, q)] = qrow; qrow += 1
ix.freeze_panes = "A2"

# ======================= CRC index (v23) =======================
cr = wb.create_sheet("CRC index")
header(cr, 1, ["Month", "CRC Midwest monthly average ($/st)", "Source"], [11, 20, 26])
CRROW = {}
for i, (mth, v) in enumerate(X.CRC.items(), 2):
    put(cr, i, 1, mth, 'mmm-yy'); put(cr, i, 2, v, IDXF); put(cr, i, 3, "MetalsWire monthly report")
    CRROW[mth] = i
cr.freeze_panes = "A2"

# ======================= Shipments =======================
sh = wb.create_sheet("Shipments")
header(sh, 1, ["ASN", "Ship date", "Customer", "Ship-to", "Customer part", "Calder part", "Qty", "Unit price", "Invoice", "Invoice date", "Line value", "Lot"],
       [11, 11, 10, 8, 13, 11, 9, 11, 11, 12, 12, 11])
SHROW = {}
for i, (s, qty, lot) in enumerate(X.SHIP_ROWS, 2):
    vals = [s["asn"], X.shown(s), s.get("cust_keyed", s["cust"]), s.get("shipto_keyed", s["shipto"]), s.get("cpart_keyed", s["cpart"]), s["calder"], qty, s["price"], s["inv"], X.shown_inv(s)]
    fm = [None, DATE, None, None, None, None, INT, USD, None, DATE]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(sh, i, j, v, f)
    put(sh, i, 11, f"=G{i}*H{i}", USD, qty * s["price"])
    put(sh, i, 12, lot)
    SHROW.setdefault(s["asn"], i)
for v in X.VOIDS:   # T10: cancelled ASNs - only this note says nothing shipped
    x = v["reissue"]
    c = Comment(f"LM 06-Oct: Norvane's EDI rejected this 856 (dock code missing). ASN cancelled and re-sent as {x['asn']} on {x['date']:%d-%b}; "
                f"same truck, nothing shipped on this one. ERP won't delete a cancelled ASN once it's been invoiced against.", "Lena Morris")
    c.width, c.height = 260, 110
    sh.cell(row=SHROW[v["asn"]], column=1).comment = c
sh.freeze_panes = "A2"; sh.auto_filter.ref = f"A1:L{len(X.SHIP_ROWS)+1}"

# ======================= Returns =======================
rt = wb.create_sheet("Returns")
header(rt, 1, ["RMA", "Date", "Customer", "Customer part", "Qty returned", "Against ASN", "Reason", "Credit memo", "Status"], [10, 11, 10, 13, 12, 12, 46, 11, 24])
RTROW = {}
for i, r in enumerate(X.RMAS, 2):
    for j, (v, f) in enumerate(zip([r["no"], r["date"], r["cust"], r["cpart"], r["qty"], r.get("asn_keyed", r["asn"]), r["reason"], r["cm"], r["status"]], [None, DATE, None, None, INT, None, None, None, None]), 1):
        put(rt, i, j, v, f)
    RTROW[r["no"]] = i
nR_last = len(X.RMAS) + 1
rt.auto_filter.ref = f"A1:I{nR_last}"
put(rt, nR_last + 2, 1, "Total")
put(rt, nR_last + 2, 5, f"=SUM(E2:E{nR_last})", INT, sum(r["qty"] for r in X.RMAS))
rt.freeze_panes = "A2"

# ======================= Steel memos =======================
sm = wb.create_sheet("Steel memos")
header(sm, 1, ["Memo", "Date", "Customer", "Quarter", "Description", "Amount"], [10, 11, 10, 9, 58, 13])
prior_total = X.hu(sum(X.Decimal(repr(v["amount"])) for v in X.PRIOR.values()))
MEMOS = [("DM-6418", X.D(2026, 2, 11), "NVS-LAN", "Q4 2025", "Steel adjustment Q4 2025 - final", 4182.36),
         ("CM-6431", X.D(2026, 2, 13), "HLD-FLT", "Q4 2025", "Steel credit Q4 2025 - per HAF-2024-03 sch. 4", -1206.50),
         ("DM-6502", X.D(2026, 5, 12), "NVS-LAN", "Q1 2026", "Steel adjustment Q1 2026 - final", 21740.18),
         ("DM-6511", X.D(2026, 5, 14), "BRK-TRY", "Q1 2026", "Steel surcharge Q1 2026", 6904.22),
         ("DM-6588", X.D(2026, 8, 12), "NVS-LAN", "Q2 2026", "Steel adjustment Q2 2026 - final", prior_total),
         ("DM-6594", X.D(2026, 8, 14), "BRK-TRY", "Q2 2026", "Steel surcharge Q2 2026", 9133.70),
         ("DM-6619", X.D(2026, 8, 21), "NVS-LAN", "Q3 2026", "Steel adjustment Q3 2026 - interim, July shipments", X.INTERIM),
         ("DM-6627", X.D(2026, 9, 3), "HLD-FLT", "Q2 2026", "Steel adjustment Q2 2026 - per HAF-2024-03 sch. 4", 2210.45)]
MEMOROW = {}
for i, m in enumerate(MEMOS, 2):
    for j, (v, f) in enumerate(zip(m, [None, DATE, None, None, None, USD]), 1): put(sm, i, j, v, f)
    MEMOROW[m[0]] = i

# ======================= Remittances =======================
re_ = wb.create_sheet("Remittances")
header(re_, 1, ["Paid", "Norvane ref", "Invoice", "Amount", "Received at"], [11, 14, 12, 13, 12])
_refs = {d: f"LAN-{d:%y%m%d}" for d, _, _ in X.REMIT_ROWS}; REROW = {}
for i, (d, inv, a) in enumerate(X.REMIT_ROWS, 2):
    for j, (v, f) in enumerate(zip((d, _refs[d], inv, a, "4410"), (DATE, None, None, USD, None)), 1): put(re_, i, j, v, f)
    REROW[inv] = i
re_.freeze_panes = "A2"

# ======================= Q2 claim (as filed) =======================
qc = wb.create_sheet("Q2 claim")
qc["A1"] = "Q2 2026 steel adjustment - Norvane Lansing - as filed 12-Aug-26 (DM-6588)"; qc["A1"].font = Font(bold=True, size=12)
qc["A2"] = "Quarter index (Q1 2026 average)"; put(qc, 2, 5, "HRC"); put(qc, 2, 6, f"=Index!I{QROW[(2026,1)]}", '#,##0.00', X.Q1_FILED)
put(qc, 2, 7, "CRC"); put(qc, 2, 8, f"=AVERAGE('CRC index'!B{CRROW[X.D(2026,1,1)]}:B{CRROW[X.D(2026,3,1)]})", '#,##0.00', X.CRC_Q1)
qc["A3"] = "Base index (7.1)"; put(qc, 3, 5, "HRC"); put(qc, 3, 6, X.BASE, '#,##0.00'); put(qc, 3, 7, "CRC"); put(qc, 3, 8, X.CRC_BASE, '#,##0.00')
header(qc, 5, ["Customer part", "Pieces shipped", "Blank wt (lb)", "Piece price", "Calculated adj", "6% limit", "Adj per piece", "Amount", "Index"], [14, 14, 12, 11, 14, 11, 13, 13, 8])
for i, cp in enumerate(X.SHIPPING, 6):
    pr = X.PRIOR[cp]
    put(qc, i, 1, cp); put(qc, i, 2, pr["pieces"], INT)
    put(qc, i, 3, f"=INDEX('Appendix B'!$E$4:$E${NAP},MATCH(A{i},'Appendix B'!$A$4:$A${NAP},0))", '0.00', X.P[cp]["ap_blank"])
    put(qc, i, 4, f"=INDEX('Appendix B'!$D$4:$D${NAP},MATCH(A{i},'Appendix B'!$A$4:$A${NAP},0))", USD, X.P[cp]["price"])
    put(qc, i, 9, f"=INDEX('Appendix B'!$I$4:$I${NAP},MATCH(A{i},'Appendix B'!$A$4:$A${NAP},0))", None, X.P[cp]["idx"])
    put(qc, i, 5, f"=ROUND(IF(I{i}=\"CRC\",$H$2-$H$3,$F$2-$F$3)/2000*C{i},4)", USD4, pr["raw"])
    put(qc, i, 6, f"=ROUND(0.06*D{i},4)", USD4, pr["cap"])
    put(qc, i, 7, f"=MIN(E{i},F{i})", USD4, pr["applied"])
    put(qc, i, 8, f"=ROUND(B{i}*G{i},2)", USD, pr["amount"])
tr = 6 + len(X.SHIPPING)
put(qc, tr, 1, "Total"); qc.cell(row=tr, column=1).font = Font(bold=True)
put(qc, tr, 8, f"=SUM(H6:H{tr-1})", USD, prior_total)

# ======================= Customers =======================
cu = wb.create_sheet("Customers")
header(cu, 1, ["Code", "Customer / plant", "Ship-to", "Agreement", "Pricing basis"], [10, 38, 9, 16, 48])
basis = {"NVS-LAN": "Appendix B prices + Schedule 7 steel adjustment", "NVS-HMO": "Fixed USD prices, annual review (no steel adjustment)",
         "BRK-TRY": "Monthly steel surcharge on CRC", "HLD-FLT": "Schedule 4 steel adjustment, semi-annual", "TMR-DEC": "Fixed prices to Sep-27"}
for i, c in enumerate(X.CUSTS, 2):
    for j, v in enumerate(list(c) + [basis[c[0]]], 1): cu.cell(row=i, column=j, value=v)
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
        v = CACHE.get((sheet, ref))
        if v is None: return m.group(0)
        if isinstance(v, str): return f'<c{attrs} t="str"><f>{f}</f><v>{html.escape(v)}</v></c>'
        return f'<c{attrs}><f>{f}</f><v>{repr(float(v))}</v></c>'
    return re.sub(r'<c((?: [a-z]+="[^"]*")*? r="([A-Z]+\d+)"((?: [a-z]+="[^"]*")*))><f>(.*?)</f>(?:<v\s*/>|<v></v>|<v>[^<]*</v>)?</c>', rep, xml)
tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    paths = sheet_paths(zin); rev = {v: k for k, v in paths.items()}
    tgt = paths["Index"]; tname = tgt.split("/")[-1]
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
    cx, cy = int(790 * 9525), int(600 * 9525)   # native size (picture check: readable)
    drawing = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<xdr:oneCellAnchor><xdr:from><xdr:col>4</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>12</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/drawing1.xml", drawing)
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "notice.png"), "xl/media/image1.png")
    relp = f"xl/worksheets/_rels/{tname}.rels"; assert relp not in zin.namelist()
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)

REFS = dict(strike_row=STRIKE_ROW, amend_row=4 + [t[0] for t in TERMS].index("9.2"), corr_rows=[IXROW[w] for w in sorted(X.CORR)], q2_avg_row=QROW[(2026, 2)],
            cut_in_row=SHROW[X.CUT_IN["asn"]], cut_out_row=SHROW[X.CUT_OUT["asn"]], sample_rows=[SHROW[s["asn"]] for s in X.SAMPLES],
            rma_rows={r["no"]: RTROW[r["no"]] for r in X.RMAS if r["cust"] == "NVS-LAN"}, interim_row=MEMOROW["DM-6619"], ap_rows=APROW,
            hmo_row=2 + [c[0] for c in X.CUSTS].index("NVS-HMO"), mk1_row=SHROW[X.MK1['asn']], mk2_row=SHROW[X.MK2['asn']], pend_rows=[RTROW[r['no']] for r in X.PENDING], wk_apr3_row=IXROW[X.D(2026, 4, 3)], wk_jul3_row=IXROW[X.D(2026, 7, 3)], dk_rows=[SHROW[X.DK1["asn"]], SHROW[X.DK2["asn"]]], n7_rows=[SHROW[s["asn"]] for s in X.N7], n7_remit=[REROW[s["inv"]] for s in X.N7], n5_rows=[SHROW[s["asn"]] for s in X.N5], n5_remit=[REROW[s["inv"]] for s in X.N5], rp_rows=[SHROW[a] for a in X.REPOST], rp_remit=[REROW[[s for s in X.SHIP_X if s["asn"] == a][0]["inv"]] for a in X.REPOST], c75_row=4 + [t[0] for t in TERMS].index('7.5'), void_rows=[SHROW[v['asn']] for v in X.VOIDS], reissue_rows=[SHROW[v['reissue']['asn']] for v in X.VOIDS], n_cached=len(CACHE))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells"); print(REFS)
