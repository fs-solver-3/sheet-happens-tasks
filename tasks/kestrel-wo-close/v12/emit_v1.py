"""Emit workbook.xlsx for the Kestrel October WO close.  openpyxl for styling/formulas, then a zip post-pass
that (1) bakes a cached value into every formula cell and (2) embeds the OVE surcharge letter as a picture
(openpyxl needs PIL for images, which this box lacks)."""
import os, re, sys, zipfile, shutil, html, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
USD = '"$"#,##0.00'
USD0 = '"$"#,##0'
EUR = '[$€-407] #,##0.00'
QTY = '#,##0.0'
INT = '#,##0'
PCT = '0.0%'
DATE = 'dd-mmm-yy'
HFONT = Font(name="Calibri", bold=True, size=11, color="FFFFFF")
HFILL = PatternFill("solid", fgColor="1F4E78")
TFONT = Font(name="Calibri", bold=True, size=14)
SUBFONT = Font(name="Calibri", italic=True, size=10, color="595959")
thin = Side(style="thin", color="BFBFBF")

CACHE = {}   # (sheet, ref) -> value
wb = openpyxl.Workbook()
wb.remove(wb.active)

def header(ws, row, cols, widths=None):
    for i, h in enumerate(cols, 1):
        c = ws.cell(row=row, column=i, value=h)
        c.font = HFONT; c.fill = HFILL; c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = 30
    if widths:
        for i, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(i)].width = w

def put(ws, r, c, v, fmt=None, cached=None, bold=False):
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if bold: cell.font = Font(name="Calibri", bold=True)
    if isinstance(v, str) and v.startswith("="):
        CACHE[(ws.title, cell.coordinate)] = cached
    return cell

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
rm.column_dimensions["A"].width = 26; rm.column_dimensions["B"].width = 62; rm.column_dimensions["C"].width = 16; rm.column_dimensions["D"].width = 14
rm["A1"] = "Kestrel Fenestration Inc. - Works-order cost close"; rm["A1"].font = TFONT
rm["A2"] = "Plant: Dayton, OH  |  Period: October 2026  |  Owner: Cost accounting"; rm["A2"].font = SUBFONT
rows = [("Purpose", "Actual material cost of works orders closed in the period, for the monthly variance report."),
        ("Source systems", "GRN log, material issues, pick lists and FG receipts exported from the ERP on 02-Nov-26. Finishing invoices and remittances from AP."),
        ("Currency", "US dollars unless stated."),
        ("Status", "Draft costing prepared; open for review before the variance report is issued.")]
for i, (a, b) in enumerate(rows, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=True); rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)
rm["A9"] = "Version log"; rm["A9"].font = Font(bold=True, size=12)
header(rm, 10, ["Date", "Change", "By", "Version"])
vlog = [(X.D(10, 1), "September close rolled forward; tabs cleared and re-exported", "MT", "v1"),
        (X.D(10, 15), "Burden rate table updated from the controller's file", "MT", "v2"),
        (X.D(11, 2), "October ERP export loaded (GRN, issues, picks, FG receipts)", "JO", "v3"),
        (X.D(11, 3), "Outside finishing and AP remittances added; draft costing built", "JO", "v4")]
for i, v in enumerate(vlog, 11):
    for j, val in enumerate(v, 1):
        c = rm.cell(row=i, column=j, value=val)
        if j == 1: c.number_format = DATE
rm["A17"] = "Checks"; rm["A17"].font = Font(bold=True, size=12)
header(rm, 18, ["Check", "Formula", "Value", ""])
nGRN = len(X.LOTS); nISS = len(X.ISSUES); nFG = len(X.FG)
checks = [("GRN lines loaded", "=COUNTA('GRN log'!A:A)-1", nGRN),
          ("Material issue lines loaded", "=COUNTA('Issues to WO'!A:A)-1", nISS),
          ("FG receipt lines loaded", "=COUNTA('FG receipts'!A:A)-1", nFG),
          ("Orders closed in October", "=COUNTIFS('WO register'!F:F,\"Closed\",'WO register'!G:G,\">=\"&DATE(2026,10,1),'WO register'!G:G,\"<=\"&DATE(2026,10,31))", 8)]
for i, (a, f, v) in enumerate(checks, 19):
    rm.cell(row=i, column=1, value=a)
    rm.cell(row=i, column=2, value=f[1:]).font = Font(color="808080", size=9)
    put(rm, i, 3, f, INT, v)

# ======================= WO register =======================
ws = wb.create_sheet("WO register")
header(ws, 1, ["Works order", "Product", "Description", "Order qty", "Released", "Status", "Closed", "Std material $/frame"],
       [13, 10, 36, 11, 12, 22, 12, 14])
for i, w in enumerate(X.WOS, 2):
    p = X.PRODUCTS[w["prod"]]
    vals = [w["wo"], w["prod"], p["desc"], w["qty"], w["rel"], w["status"], w["close"], p["std"]]
    fm = [None, None, None, INT, DATE, None, DATE, USD]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ws, i, j, v, f)
WOROW = {w["wo"]: i for i, w in enumerate(X.WOS, 2)}
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:H{len(X.WOS)+1}"

# ======================= GRN log =======================
ws = wb.create_sheet("GRN log")
header(ws, 1, ["GRN no", "Lot", "Received", "Supplier", "PO no", "PO date", "Supplier despatch", "Item", "Description", "Qty", "UoM",
               "Unit price", "Burden class", "Line value"], [11, 9, 11, 30, 10, 11, 12, 9, 40, 10, 6, 11, 22, 13])
LOTROW = {}
for i, L in enumerate(X.LOTS, 2):
    LOTROW[L["id"]] = i
    if "misc" in L: desc, uom = L["misc"]
    else: desc, uom = X.ITEMS[L["item"]]["desc"], X.ITEMS[L["item"]]["uom"]
    money = EUR if L["eur"] else USD
    qf = QTY if uom == "m" else INT
    vals = [L["grn"], L["id"], L["recv"], X.SUP[L["sup"]]["name"], L["po"], L["podate"], L["desp"], L["item"], desc, L["qty"], uom, L["price"], L["cls"]]
    fm = [None, None, DATE, None, None, DATE, DATE, None, None, qf, None, money, None]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ws, i, j, v, f)
    put(ws, i, 14, f"=J{i}*L{i}", money, L["qty"] * L["price"])
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:N{len(X.LOTS)+1}"
NG = len(X.LOTS) + 1

# ======================= Issues to WO =======================
ws = wb.create_sheet("Issues to WO")
header(ws, 1, ["Issue no", "Date", "Works order", "Item", "Lot", "Qty", "UoM", "Unit cost", "Ext cost", "Burden class", "Burden %", "Burdened cost"],
       [11, 11, 12, 9, 9, 10, 6, 11, 12, 22, 9, 13])
for i, x in enumerate(X.ISSUES, 2):
    L = x["lot"]; uom = X.ITEMS[x["item"]]["uom"]
    vals = [x["no"], x["date"], x["wo"], x["item"], L["id"], x["qty"], uom]
    fm = [None, DATE, None, None, None, QTY if uom == "m" else INT, None]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ws, i, j, v, f)
    b = X.draft_burden(L["cls"])
    ext = x["qty"] * L["price"]
    put(ws, i, 8, f"=INDEX('GRN log'!$L$2:$L${NG},MATCH(E{i},'GRN log'!$B$2:$B${NG},0))", USD, L["price"])
    put(ws, i, 9, f"=F{i}*H{i}", USD, ext)
    put(ws, i, 10, f"=INDEX('GRN log'!$M$2:$M${NG},MATCH(E{i},'GRN log'!$B$2:$B${NG},0))", None, L["cls"])
    put(ws, i, 11, f"=VLOOKUP(J{i},'Burden rates'!$A$5:$B$8,2,FALSE)", PCT, b)
    put(ws, i, 12, f"=I{i}*(1+K{i})", USD, ext * (1 + b))
NI = len(X.ISSUES) + 1
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:L{NI}"

# ======================= Pick lists =======================
ws = wb.create_sheet("Pick lists")
header(ws, 1, ["Works order", "Item", "Lot", "Qty required", "Qty issued", "Status"], [12, 9, 9, 12, 11, 14])
for i, p in enumerate(X.PICKS, 2):
    f = QTY if X.ITEMS[p["item"]]["uom"] == "m" else INT
    for j, (v, fm) in enumerate(zip([p["wo"], p["item"], p["lot"], p["req"], p["iss"], p["status"]], [None, None, None, f, f, None]), 1):
        put(ws, i, j, v, fm)
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:F{len(X.PICKS)+1}"

# ======================= FG receipts =======================
ws = wb.create_sheet("FG receipts")
header(ws, 1, ["Receipt no", "Date", "Works order", "Product", "Qty", "Store location"], [12, 11, 12, 10, 8, 14])
for i, f in enumerate(X.FG, 2):
    for j, (v, fm) in enumerate(zip([f["no"], f["date"], f["wo"], f["prod"], f["qty"], f["loc"]], [None, DATE, None, None, INT, None]), 1):
        put(ws, i, j, v, fm)
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:F{len(X.FG)+1}"

# ======================= Outside finishing =======================
ws = wb.create_sheet("Outside finishing")
header(ws, 1, ["Invoice", "Invoice date", "Works order", "Description", "Amount"], [12, 12, 12, 44, 12])
FINROW = {}
for i, f in enumerate(X.FIN, 2):
    for j, (v, fm) in enumerate(zip([f["inv"], f["date"], f["wo"], f["desc"], f["amount"]], [None, DATE, None, None, USD]), 1):
        put(ws, i, j, v, fm)
    if f["total_line"]: FINROW["dup_total"] = i
    if f["inv"] == X.DUP_INV and not f["total_line"]: FINROW.setdefault("dup_items", []).append(i)
NF = len(X.FIN) + 1
ws.freeze_panes = "A2"

# ======================= AP remittances =======================
ws = wb.create_sheet("AP remittances")
header(ws, 1, ["Payment run", "Paid", "Supplier", "Invoice", "Amount paid"], [12, 11, 30, 14, 13])
rem = []
for inv, tot in X.INV_TOTAL.items():
    idate = min(f["date"] for f in X.FIN if f["inv"] == inv)
    paid = idate + dt.timedelta(days=12)
    if paid <= X.D(11, 2): rem.append((paid, "Buckeye Powder Coat LLC", inv, tot))
r2 = X.random.Random(7)
for k in range(46):   # other suppliers' payments (decoy volume)
    sup = r2.choice(["Ohio Valley Extrusions LLC", "Lakeshore Aluminum Co.", "Polytherm Components Inc.", "Midwest Seal & Gasket",
                     "Tri-County Fastener Supply", "Great Plains Packaging", "Miami Valley Industrial Supply", "Perfiles del Norte S.A. de C.V."])
    paid = X.D(9, 4) + dt.timedelta(days=7 * r2.randint(0, 8))
    rem.append((paid, sup, f"{sup.split()[0][:3].upper()}-{r2.randint(10000, 99999)}", round(r2.uniform(800, 42000), 2)))
rem.sort()
REMROW = None
for i, (paid, sup, inv, amt) in enumerate(rem, 2):
    run = f"PR-{(paid - X.D(1, 1)).days // 7:03d}"
    for j, (v, fm) in enumerate(zip([run, paid, sup, inv, amt], [None, DATE, None, None, USD]), 1): put(ws, i, j, v, fm)
    if inv == X.DUP_INV: REMROW = i
assert REMROW, "dup invoice not yet paid - adjust dates"
ws.freeze_panes = "A2"

# ======================= Burden rates =======================
ws = wb.create_sheet("Burden rates")
ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 10; ws.column_dimensions["C"].width = 12; ws.column_dimensions["D"].width = 12
ws["A1"] = "Material burden rates - FY2026"; ws["A1"].font = TFONT
ws["A2"] = "Receiving, inspection, stores and inbound handling, charged on material issued to works orders."; ws["A2"].font = SUBFONT
header(ws, 4, ["Class", "Rate", "Valid from", "Valid to"])
for i, (c, r, f, t) in enumerate(X.BURDEN, 5):
    put(ws, i, 1, c); put(ws, i, 2, r, PCT); put(ws, i, 3, f, DATE); put(ws, i, 4, t, DATE)
ws["A10"] = "Method"; ws["A10"].font = Font(bold=True)
notes = ["A class rate applies to material issued on or after Valid from and up to Valid to.",
         "Where no class rate applies, the base burden of 3.0% is used.",
         "Burden is charged on the full US-dollar cost of each lot issued, as invoiced.",
         "Outside processing (finishing) carries no material burden."]
for i, n in enumerate(notes, 11): ws.cell(row=i, column=1, value=n)

# ======================= FX rates =======================
ws = wb.create_sheet("FX rates")
ws.column_dimensions["A"].width = 12; ws.column_dimensions["B"].width = 14
ws["A1"] = "Month-average rates (treasury)"; ws["A1"].font = Font(bold=True, size=12)
header(ws, 3, ["Month", "USD per EUR"])
for i, (m, r) in enumerate(X.FX.items(), 4):
    put(ws, i, 1, dt.date(int(m[:4]), int(m[5:]), 1), "mmm-yy"); put(ws, i, 2, r, "0.0000")
ws["A9"] = "Foreign-currency purchases are converted at the average rate for the month the goods are received."

# ======================= Supplier master =======================
ws = wb.create_sheet("Supplier master")
header(ws, 1, ["Code", "Supplier", "City", "Country", "Terms", "Account manager", "Approved"], [7, 32, 16, 10, 9, 20, 10])
mgr = {"OVE": "Dale Whitcomb", "LSA": "Karen Duff", "PDN": "Luis Garza", "RPT": "Anke Vogel", "PTC": "Tom Brandt",
       "MSG": "Rita Sowell", "TCF": "Mike Haney", "GPS": "Jen Otto", "MRO": "Desk sales"}
for i, (k, s) in enumerate(X.SUP.items(), 2):
    for j, v in enumerate([k, s["name"], s["city"], s["country"], s["terms"], mgr[k], "Yes"], 1): put(ws, i, j, v)
ws.freeze_panes = "A2"

# ======================= Item master =======================
ws = wb.create_sheet("Item master")
header(ws, 1, ["Item", "Description", "UoM", "Budget cost", "Buyer", "Reorder point"], [9, 42, 6, 12, 8, 13])
items = [(k, v["desc"], v["uom"], X.PRICE[("OVE", k)] if ("OVE", k) in X.PRICE else X.PRICE[(X.NONPROFILE_SUP[k], k)]) for k, v in X.ITEMS.items()]
items += [(c, d, u, p) for c, d, u, s, p in X.MISC]
for i, (k, d, u, p) in enumerate(items, 2):
    for j, (v, fm) in enumerate(zip([k, d, u, p, "MT" if k[0] in "PT" else "JO", 1500 if u == "m" else 500], [None, None, None, USD if p > 0.1 else '"$"#,##0.000', None, INT]), 1):
        put(ws, i, j, v, fm)

# ======================= Draft costing =======================
ws = wb.create_sheet("Draft costing")
ws["A1"] = "October 2026 - closed works orders, actual material cost (DRAFT)"; ws["A1"].font = TFONT
ws["A2"] = "Prepared J. Okafor 03-Nov-26 from the ERP export. Not yet reviewed."; ws["A2"].font = SUBFONT
header(ws, 4, ["Works order", "Product", "Order qty", "Material incl. burden", "Outside finishing", "Total actual", "Actual $/frame", "Std $/frame", "Variance"],
       [12, 10, 10, 16, 14, 14, 12, 11, 13])
for i, w in enumerate(X.CLOSED, 5):
    n = X.naive[w]; W = X.WO[w]
    put(ws, i, 1, w); put(ws, i, 2, W["prod"])
    put(ws, i, 3, f"=INDEX('WO register'!$D:$D,MATCH(A{i},'WO register'!$A:$A,0))", INT, W["qty"])
    put(ws, i, 4, f"=SUMIFS('Issues to WO'!$L:$L,'Issues to WO'!$C:$C,A{i})", USD, n["material"])
    put(ws, i, 5, f"=SUMIFS('Outside finishing'!$E:$E,'Outside finishing'!$C:$C,A{i})", USD, n["finishing"])
    put(ws, i, 6, f"=D{i}+E{i}", USD, n["total"])
    put(ws, i, 7, f"=F{i}/C{i}", USD, n["total"] / W["qty"])
    put(ws, i, 8, f"=INDEX('WO register'!$H:$H,MATCH(A{i},'WO register'!$A:$A,0))", USD, n["std"])
    put(ws, i, 9, f"=F{i}-H{i}*C{i}", USD, n["total"] - n["std"] * W["qty"])
t = 5 + len(X.CLOSED)
put(ws, t, 1, "Total", bold=True)
put(ws, t, 3, f"=SUM(C5:C{t-1})", INT, sum(X.WO[w]["qty"] for w in X.CLOSED))
for col, key in ((4, "material"), (5, "finishing"), (6, "total"), (9, "variance")):
    L = get_column_letter(col)
    put(ws, t, col, f"=SUM({L}5:{L}{t-1})", USD, sum(X.naive[w][key] for w in X.CLOSED), bold=True)
for c in range(1, 10): ws.cell(row=t, column=c).border = Border(top=thin)

wb.save(OUT)

# ======================= post-pass: cached values + picture =======================
def sheet_paths(z):
    wbx = z.read("xl/workbook.xml").decode()
    rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rmap = dict(re.findall(r'Id="(rId\d+)"[^>]*Target="/?(?:xl/)?([^"]+)"', rels)) or {}
    if not rmap:
        rmap = {a: b for b, a in re.findall(r'Target="/?(?:xl/)?([^"]+)"[^>]*Id="(rId\d+)"', rels)}
    out = {}
    for name, rid in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx):
        out[html.unescape(name)] = "xl/" + rmap[rid]
    return out

def bake(xml, sheet):
    def rep(m):
        attrs, ref, rest, f = m.group(1), m.group(2), m.group(3), m.group(4)
        v = CACHE.get((sheet, ref))
        if v is None: return m.group(0)
        if isinstance(v, str):
            return f'<c{attrs} t="str"><f>{f}</f><v>{html.escape(v)}</v></c>'
        return f'<c{attrs}><f>{f}</f><v>{repr(float(v)) if isinstance(v, float) else v}</v></c>'
    return re.sub(r'<c((?: [a-z]+="[^"]*")*? r="([A-Z]+\d+)"((?: [a-z]+="[^"]*")*))><f>(.*?)</f>(?:<v\s*/>|<v></v>|<v>[^<]*</v>)?</c>', rep, xml)

tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    paths = sheet_paths(zin)
    rev = {v: k for k, v in paths.items()}
    sm = paths["Supplier master"]
    smname = sm.split("/")[-1]
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev:
            xml = data.decode()
            xml = bake(xml, rev[item.filename])
            if item.filename == sm:
                xml = xml.replace("</worksheet>", '<drawing r:id="rIdImg1"/></worksheet>')
                if 'xmlns:r=' not in xml[:500]:
                    xml = xml.replace("<worksheet ", '<worksheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ', 1)
            data = xml.encode()
        if item.filename == "xl/workbook.xml":
            data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()
        if item.filename == "[Content_Types].xml":
            ct = data.decode()
            if 'Extension="png"' not in ct:
                ct = ct.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
            ct = ct.replace("</Types>", '<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/></Types>')
            data = ct.encode()
        zout.writestr(item, data)
    # picture: anchored at I2, beside the supplier rows (uncaptioned)
    cx, cy = 790 * 9525 * 0.62, 1005 * 9525 * 0.62
    drawing = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<xdr:oneCellAnchor><xdr:from><xdr:col>8</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>1</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{int(cx)}" cy="{int(cy)}"/>'
        '<xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{int(cx)}" cy="{int(cy)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic>'
        '<xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/drawing1.xml", drawing)
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels",
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "ove_letter.png"), "xl/media/image1.png")
    relp = f"xl/worksheets/_rels/{smname}.rels"
    assert relp not in zin.namelist()
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)

import json
REFS = dict(eur_rows=[LOTROW[L["id"]] for L in X.LOTS if L["eur"]], tx_issue_row=X.ISSUES.index(X.TX_ISSUE) + 2,
            tx_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p["status"] != "Complete"),
            wo26471_row=WOROW["WO-26471"], wo26417_row=WOROW["WO-26417"], dup_total_row=FINROW["dup_total"],
            dup_item_rows=FINROW["dup_items"], rem_row=REMROW, nearmiss_rows=[LOTROW[L["id"]] for L in X.LOTS if L["forced"] == "NEARMISS"],
            ove_row=2, closed_rows={w: WOROW[w] for w in X.CLOSED}, n_cached=len(CACHE))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells cached"); print(REFS)
