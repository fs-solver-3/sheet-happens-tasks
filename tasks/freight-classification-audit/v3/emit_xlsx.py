"""Emit workbook.xlsx (v3)."""
import os, re, sys, zipfile, shutil, html, json, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter as CL
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
GBP = '#,##0.00'; INT = '#,##0'; PCT = '0%'; DATE = 'dd/mm/yyyy'
HFONT = Font(bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="0F4D3A")
TFONT = Font(bold=True, size=12); NOTE = Font(italic=True, color="555555")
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


def sheet(name, title, note=None):
    ws = wb.create_sheet(name); ws["A1"] = title; ws["A1"].font = TFONT
    if note: ws["A2"] = note; ws["A2"].font = NOTE
    return ws
def table(ws, r, cols, rows, widths, fmts={}):
    header(ws, r, cols, widths)
    for i, row in enumerate(rows, r + 1):
        for j, v in enumerate(row, 1): put(ws, i, j, v, fmts.get(j))
    return r + len(rows)
rm = sheet("Read me", "Caldwell Ceramics | Carrier invoices and freight control, 2026", "Amounts in GBP, excluding VAT.")
table(rm, 4, ["Tab", "What it holds"], [("Invoice", f"Harborne Logistics invoice {X.INVOICE_NO}, keyed from the carrier's PDF."), ("Contract", "Haulage agreement: rates and clauses."),
 ("Zone map", "Harborne zones by postcode area and by region."), ("POD returns", "Proof-of-delivery export from the Harborne portal."), ("Returns log", "Pallets brought back to Longton by Harborne."),
 ("Despatch log", f"Transport system export: {len(X.LOG)} bookings since 05/01/2026, all carriers."), ("Consignees", f"Consignee master data: {len(X.CONS)} delivery accounts."), ("Spend by carrier", "Pallets and bookings by carrier, from the Despatch log.")], [20, 95])
iv = sheet("Invoice", f"Harborne Logistics - invoice {X.INVOICE_NO}", f"Invoice date {X.INV_DATE:%d/%m/%Y}. Collections in the week commencing {X.WEEK:%d/%m/%Y}. GBP.")
header(iv, 4, ["Consignment", "Consignee", "Load", "Zone", "Pallets", "Rate (GBP)", "Freight (GBP)"], [14, 28, 10, 7, 9, 11, 14])
for i, l in enumerate(X.LINES, 5):
    z = X.ZMAP[X.area(X.CUST[l["name"]][1])][1]
    for j, v in enumerate([l["id"], l["name"], l["load"], z, l["pal"], X.RATE[z]], 1): put(iv, i, j, v, GBP if j == 6 else None)
    put(iv, i, 7, f"=E{i}*F{i}", GBP, l["pal"] * X.RATE[z])
tr = 5 + len(X.LINES)
put(iv, tr, 6, "Freight"); put(iv, tr, 7, f"=SUM(G5:G{tr-1})", GBP, X.FREIGHT); put(iv, tr + 1, 5, X.FUEL, PCT); put(iv, tr + 1, 6, "Fuel surcharge"); put(iv, tr + 1, 7, f"=ROUND(G{tr}*E{tr+1},2)", GBP, X.FUEL_INV)
put(iv, tr + 2, 6, "Invoice total"); put(iv, tr + 2, 7, f"=G{tr}+G{tr+1}", GBP, X.INVOICED)
ct = sheet("Contract", "Haulage agreement - Caldwell Ceramics and Harborne Logistics", "Agreement ref. CC/HL/2026, signed 04/12/2025")
table(ct, 4, ["Zone", "Rate per pallet (GBP)"], list(X.RATE.items()), [24, 24], {2: GBP})
table(ct, 9, ["Account", "Rate per pallet (GBP)"], list(X.ACCT.items()), [24, 24], {2: GBP})
table(ct, 12, ["Clause", "Heading", "Text"], [("2.1", "Term", "1 January 2026 to 31 December 2026."),
 ("3.1", "Zones", "The zone is the Zone map entry for the delivery postcode area. Where an area has no entry in force, the zone shown for its region applies."),
 ("3.2", "Account rates", "An account rate replaces the zone rate for that consignee."), ("3.3", "Zone changes", "Harborne may move an area to another zone by letter, for consignments collected from the date given."),
 ("4.1", "Fuel surcharge", "9% of freight, fixed for 2026."), ("4.2", "Freight", "Freight is payable once for each pallet signed for on the proof of delivery."),
 ("4.3", "Returned pallets", "No freight is payable on pallets refused by the consignee and brought back to Longton."), ("5.1", "Payment", "Due 30 days from the invoice date. Disputed amounts may be withheld.")], [24, 24, 90])
zm = sheet("Zone map", "Harborne zones", "Carrier zone map as loaded to the consignee master.")
table(zm, 4, ["Area", "Region", "Zone"], [(a, r, z) for a, (r, z) in sorted(X.ZMAP.items())], [10, 16, 8])
SR = 5 + sorted(X.ZMAP).index(X.STRUCK)
for j in (1, 2, 3): zm.cell(SR, j).font = Font(strike=True)
header(zm, 4, ["Area", "Region", "Zone", "", "Region", "Zone"], [10, 16, 8, 4, 16, 8])
for i, (r, z) in enumerate(X.REGION.items(), 5): put(zm, i, 5, r); put(zm, i, 6, z)
pd = sheet("POD returns", "Harborne customer portal - proof of delivery export", "Account CALD01. Collections from 09/11/2026. Exported 24/11/2026.")
prow = []; lb = X.LINES[0]["lab"][0]; names = ["J. Hollis", "P. Grant", "S. Malik", "T. Evans", "A. Brooks", "M. Doyle"]; sig = {}
prev = [r for r in X.LOG if r[2][0] == "H" and dt.date(2026, 11, 9) <= r[0] < X.WEEK and r[8] == "Collected"]; lb -= sum(r[6] for r in prev)
def deliv(d): return d + dt.timedelta(days=1 if d.weekday() < 4 else 3)
for r in prev:
    prow.append([r[3], deliv(r[0]), r[5], r[6], f"P{lb}-P{lb+r[6]-1}", X.rng.choice(names), f"{X.rng.randint(7,15):02d}:{X.rng.randint(0,59):02d}"]); lb += r[6]
for l in X.LINES:
    if l["id"] == X.CANCEL: continue
    own = l["load"]
    if own not in sig: sig[own] = (X.rng.choice(names), f"{X.rng.randint(7,15):02d}:{X.rng.randint(0,59):02d}")
    prow.append([l["id"], deliv(l["day"]), l["name"], l["pal"], f"P{l['lab'][0]}-P{l['lab'][1]}", *sig[own]])
table(pd, 4, ["Consignment", "Delivered", "Consignee", "Pallets signed", "Pallet labels", "Signed by", "Time"], prow, [14, 12, 28, 10, 18, 14, 9], {2: DATE})
PR = {r[0]: 5 + i for i, r in enumerate(prow)}
rl = sheet("Returns log", "Pallets brought back to Longton", "Gatehouse record, refused at delivery.")
rrow = [[dt.date(2026, 11, 12), prev[0][3], 2, None]]
p0 = next(r for r in prow if r[0] == prev[0][3])[4].split("-")[0]; rrow[0][3] = f"{p0}-P{int(p0[1:])+1}"
for f, t, n, d in sorted(X.RETURNS, key=lambda r: r[3]):
    a = X.BY[t]["lab"][1] - n + 1; rrow.append([d, f, n, f"P{a}-P{a+n-1}" if n > 1 else f"P{a}"])
table(rl, 4, ["Returned", "Consignment", "Pallets", "Pallet labels"], rrow, [12, 14, 9, 18], {1: DATE})
RR = {r[1]: 5 + i for i, r in enumerate(rrow)}
dl = sheet("Despatch log", "Transport system export - bookings collected from 05/01/2026, all carriers")
NL = table(dl, 2, ["Collected", "Booking", "Carrier", "Consignment no.", "Consignee code", "Consignee", "Pallets", "Depot", "Status", "Load"], X.LOG, [12, 10, 22, 16, 14, 30, 9, 14, 11, 10], {1: DATE})
DR = {r[3]: 3 + i for i, r in enumerate(X.LOG)}
cs = sheet("Consignees", "Caldwell Ceramics | Consignee master data", "Delivery accounts from the sales ledger. Zone looked up from the Zone map.")
header(cs, 4, ["Code", "Consignee", "Delivery town", "Postcode", "Road distance (km)", "Area", "Harborne zone"], [9, 30, 22, 11, 11, 8, 10]); CR = {}; ZL = 4 + len(X.ZMAP)
for i, c in enumerate(X.CONS, 5):
    for j, v in enumerate(c, 1): put(cs, i, j, v)
    put(cs, i, 6, X.area(c[3])); put(cs, i, 7, f"=VLOOKUP(F{i},'Zone map'!$A$5:$C${ZL},3,FALSE)", None, X.ZMAP[X.area(c[3])][1]); CR[c[1]] = i
sp = sheet("Spend by carrier", "Bookings and pallets by carrier, 2026 to date")
header(sp, 4, ["Carrier", "Collected bookings", "Pallets"], [24, 18, 12])
for i, c in enumerate(["Harborne Logistics", "Delmont Freight", "Kerr Pallet Network"], 5):
    put(sp, i, 1, c); q = [r for r in X.LOG if r[2] == c and r[8] == "Collected"]
    put(sp, i, 2, f"=COUNTIFS('Despatch log'!$C$3:$C${NL},A{i},'Despatch log'!$I$3:$I${NL},\"Collected\")", INT, len(q))
    put(sp, i, 3, f"=SUMIFS('Despatch log'!$G$3:$G${NL},'Despatch log'!$C$3:$C${NL},A{i},'Despatch log'!$I$3:$I${NL},\"Collected\")", INT, sum(r[6] for r in q))
wb.save(OUT)
# ======================= post-pass: cached values + picture =======================
def sheet_paths(z):
    wbx = z.read("xl/workbook.xml").decode(); rels = z.read("xl/_rels/workbook.xml.rels").decode()
    rid = dict(re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="([^"]+)"', wbx))
    tgt = dict(re.findall(r'<Relationship [^>]*Id="([^"]+)"[^>]*Target="([^"]+)"', rels)) or {}
    if not tgt: tgt = {b: a for a, b in re.findall(r'<Relationship [^>]*Target="([^"]+)"[^>]*Id="([^"]+)"', rels)}
    out = {}
    for name, r in rid.items():
        t = tgt[r].lstrip("/"); out[html.unescape(name)] = t if t.startswith("xl/") else "xl/" + t
    return out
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
    tgt = paths["Consignees"]; tname = tgt.split("/")[-1]
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev:
            xml = bake(data.decode(), rev[item.filename])
            xml = xml.replace('<strike val="1" />', '<strike val="1"/>')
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
    cx, cy = int(830 * 9525 * 0.75), int(715 * 9525 * 0.75)
    drawing = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<xdr:oneCellAnchor><xdr:from><xdr:col>9</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>3</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
        f'<xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
        '<xdr:blipFill><a:blip r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
        f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')
    zout.writestr("xl/drawings/drawing1.xml", drawing)
    zout.writestr("xl/drawings/_rels/drawing1.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdP1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image1.png"/></Relationships>')
    zout.write(os.path.join(HERE, "letter.png"), "xl/media/image1.png")
    relp = f"xl/worksheets/_rels/{tname}.rels"; assert relp not in zin.namelist()
    zout.writestr(relp, '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rIdImg1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing1.xml"/></Relationships>')
shutil.move(tmp, OUT)


json.dump(dict(strike=SR, pod=PR, ret=RR, desp=DR, cons=CR, tot=tr + 2), open(os.path.join(HERE, "refs.json"), "w"), indent=1)
print("wrote", os.path.getsize(OUT), "bytes;", len(CACHE), "formulas")
