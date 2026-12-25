"""Emit workbook.xlsx (v2). openpyxl for cells/styles/formulas, then a zip post-pass that bakes cached values into
formula cells and embeds Harborne's zone-change letter as an uncaptioned picture on the Consignees tab."""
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

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
rm["A1"] = "Caldwell Ceramics | Carrier invoices and freight control, 2026"; rm["A1"].font = TFONT
rm["A2"] = "Amounts in GBP, excluding VAT. Pallets are standard 1.2 m x 1.0 m pallets."; rm["A2"].font = NOTE
rows = [("Purpose", "Weekly carrier invoices keyed for approval, with the haulage agreement, carrier data, despatch data and freight spend."),
        ("Owner", "Transport office, Longton works"), ("Last updated", "23/11/2026"), ("Status", "Working file")]
for i, (a, b) in enumerate(rows, 4): rm.cell(row=i, column=1, value=a).font = Font(bold=True); rm.cell(row=i, column=2, value=b)
header(rm, 9, ["Tab", "What it holds"], [20, 100])
tabs = [("Read me", "This page."),
        ("Invoice", f"Harborne Logistics invoice {X.INVOICE_NO}, keyed from the carrier's PDF."),
        ("Contract", "Haulage agreement with Harborne Logistics: zone rates and clauses."),
        ("Rate history", "Zone rates agreed with Harborne since 2023, and the index change used for the 2026 review."),
        ("POD returns", "Proof-of-delivery export from the Harborne customer portal, collections from 09/11/2026."),
        ("Despatch log", f"Transport system export: {len(X.DESPATCH)} bookings collected since 05/01/2026, all carriers."),
        ("Consignees", f"Consignee master data: {len(X.CONSIGNEES)} delivery accounts with postcodes and carrier zones."),
        ("Sep check", f"Check of Harborne invoice {X.SEP_NO} (w/c 14/09/2026), as approved."),
        ("Invoice register", f"Accounts payable register of freight invoices: {len(X.AP)} invoices in 2026."),
        ("Spend by month", "Freight invoices by supplier and month, from the register.")]
for i, (a, b) in enumerate(tabs, 10): rm.cell(row=i, column=1, value=a); rm.cell(row=i, column=2, value=b)
header(rm, 22, ["Version", "Change", "Date", "By"])
rm.column_dimensions["C"].width = 12; rm.column_dimensions["D"].width = 12
ver = [("v1", "File set up for 2026: agreement, zone rates and registers.", dt.date(2026, 1, 5)),
       ("v9", "Consignee list refreshed from the sales ledger.", dt.date(2026, 3, 2)),
       ("v17", "Delmont Freight zones added to the consignee list.", dt.date(2026, 9, 24)),
       ("v18", f"Sep check added for {X.SEP_NO}.", dt.date(2026, 10, 6)),
       ("v23", f"Despatch log refreshed to 20/11/2026; {X.INVOICE_NO} keyed.", dt.date(2026, 11, 23))]
for i, (a, b, d) in enumerate(ver, 23):
    rm.cell(row=i, column=1, value=a); rm.cell(row=i, column=2, value=b); put(rm, i, 3, d, DATE); rm.cell(row=i, column=4, value="J. Pryce")

# ======================= Invoice =======================
iv = wb.create_sheet("Invoice")
iv["A1"] = f"Harborne Logistics - invoice {X.INVOICE_NO}"; iv["A1"].font = TFONT
iv["A2"] = f"Customer: Caldwell Ceramics   |   Invoice date: {X.INV_DATE:%d/%m/%Y}   |   Collections in the week commencing {X.WEEK:%d/%m/%Y}"
iv["A3"] = "Keyed from the carrier's PDF invoice. Amounts in GBP. Columns G:H added for checking."; iv["A3"].font = NOTE
header(iv, 4, ["Consignment", "Consignee", "Zone", "Pallets", "Rate (GBP)", "Freight (GBP)", "Our account", "Zone per our master"], [14, 28, 7, 9, 11, 14, 12, 12])
NCS = 4 + len(X.CONSIGNEES)
IVROW = {}
for i, l in enumerate(X.LINES, 5):
    rate, fr, fu, tot = X.inv_line(l)
    put(iv, i, 1, l[0]); put(iv, i, 2, l[1]); put(iv, i, 3, l[2]); put(iv, i, 4, l[3], INT); put(iv, i, 5, rate, GBP)
    put(iv, i, 6, f"=D{i}*E{i}", GBP, fr); IVROW[l[0]] = i
    put(iv, i, 7, X.NAMED[l[1]][0]); put(iv, i, 8, f"=VLOOKUP(G{i},Consignees!$A$5:$G${NCS},7,TRUE)", None, X.lookup_zone(l[1]))
tr = 5 + len(X.LINES)
put(iv, tr, 5, "Freight", font=Font(bold=True)); put(iv, tr, 6, f"=SUM(F5:F{tr-1})", GBP, X.FREIGHT_SUM, Font(bold=True))
put(iv, tr + 1, 4, X.FUEL, PCT); put(iv, tr + 1, 5, "Fuel surcharge", font=Font(bold=True)); put(iv, tr + 1, 6, f"=ROUND(F{tr}*D{tr+1},2)", GBP, X.FUEL_INV)
put(iv, tr + 2, 5, "Invoice total", font=Font(bold=True)); put(iv, tr + 2, 6, f"=F{tr}+F{tr+1}", GBP, X.INVOICED, Font(bold=True))
iv.cell(row=tr + 4, column=1, value="Payment terms: 30 days from the invoice date.")
iv.cell(row=tr + 5, column=1, value=f"Please quote {X.INVOICE_NO} with your remittance.")

# ======================= Contract =======================
ct = wb.create_sheet("Contract")
ct["A1"] = "Haulage agreement - Caldwell Ceramics and Harborne Logistics"; ct["A1"].font = TFONT
ct["A2"] = "Agreement ref. CC/HL/2026, signed 04/12/2025"; ct["A2"].font = NOTE
ct.column_dimensions["A"].width = 24; ct.column_dimensions["B"].width = 22; ct.column_dimensions["C"].width = 70; ct.column_dimensions["D"].width = 18
ct["A4"] = "Schedule 1: rate per pallet by zone (GBP), from 1 January 2026"; ct["A4"].font = Font(bold=True)
header(ct, 5, ["Zone", "Rate per pallet (GBP)"])
NH = 4 + len(X.HISTORY)
for i, (z, r) in enumerate(X.ZONE_RATE.items(), 6):
    put(ct, i, 1, z); put(ct, i, 2, f"=ROUND(VLOOKUP(\"2025\"&A{i},'Rate history'!$A$5:$D${NH},4,FALSE)*(1+'Rate history'!$G$5),1)", GBP, r)
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
STRK = InlineFont(strike=True)
ACCT_TXT = CellRichText(["Account rates replace the Schedule 1 zone rate for these consignees, at all their delivery points: Marrick Stores GBP 70 per pallet (volume commitment, March 2025)",
                         TextBlock(STRK, "; Hartwell Homeware GBP 66 per pallet (trial rate for the new Rugby depot, January 2026)"), "."])
PAY_TXT = CellRichText(["Freight is payable on the pallets signed for on the proof of delivery",
                        TextBlock(STRK, ", less a volume rebate of 5% of freight on each consignment of 10 or more pallets signed for, which Caldwell deducts when paying the invoice. The fuel surcharge is then charged on freight after the rebate"), "."])
header(ct, 10, ["Clause", "Heading", "Text"])
TERMS = [("2.1", "Term", "This agreement runs from 1 January 2026 to 31 December 2026."),
         ("3.1", "Zones", "The zone for a consignment is set by the consignee's delivery postcode under Harborne's zone map. A zone change that Harborne notifies in writing applies to consignments collected from its effective date."),
         ("3.2", "Account rates", ACCT_TXT),
         ("4.1", "Fuel surcharge", "A fuel surcharge of 9% of freight applies to every consignment, fixed for 2026."),
         ("4.2", "Payable pallets", PAY_TXT),
         ("5.1", "Invoicing", "Harborne invoices weekly, for collections made Monday to Sunday."),
         ("5.2", "Payment", "Payment is due 30 days from the invoice date."),
         ("5.3", "Disputes", "Caldwell may withhold a disputed amount and pay the balance by the due date."),
         ("8.1", "Liability", "Harborne's liability for loss or damage is limited to GBP 1,300 per pallet."),
         ("8.2", "Rate review", "On 1 January each year the rate for each zone in force on 31 December is increased by the index change for the year and rounded to the nearest 10p. Schedule 1 is kept for reference; if it differs from this clause, this clause applies."),
         ("9.1", "Amendment No. 1", "Signed 22 September 2026. Applies to consignments collected on or after 1 October 2026.")]
T0 = 11
for i, (a, b, c) in enumerate(TERMS, T0):
    for j, v in enumerate((a, b, c), 1):
        cell = ct.cell(row=i, column=j, value=v); cell.alignment = Alignment(wrap_text=True, vertical="top")
REBATE_ROW = T0 + [t[0] for t in TERMS].index("4.2"); ACCT_ROW = T0 + [t[0] for t in TERMS].index("3.2")

rh = wb.create_sheet("Rate history")
rh["A1"] = "Harborne zone rates agreed to date (GBP per pallet)"; rh["A1"].font = TFONT
header(rh, 4, ["Key", "Zone", "Effective from", "Rate (GBP)", "", "Review", "Index change"], [10, 8, 14, 12, 4, 16, 13])
for i, h in enumerate(X.HISTORY, 5):
    for j, v in enumerate(h, 1): put(rh, i, j, v, DATE if j == 3 else (GBP if j == 4 else None))
put(rh, 5, 6, "1 January 2026"); put(rh, 5, 7, X.UPLIFT, "0.0%")

# ======================= POD returns =======================
pd = wb.create_sheet("POD returns")
pd["A1"] = "Harborne customer portal - proof of delivery export"; pd["A1"].font = TFONT
pd["A2"] = "Account CALD01. Collections from 09/11/2026. Exported 23/11/2026 08:12."; pd["A2"].font = NOTE
header(pd, 4, ["Consignment", "Collected", "Delivered", "Consignee", "Delivery postcode", "Pallets signed", "Signed by", "POD status"], [14, 12, 12, 28, 12, 14, 16, 14])
PCODE = {r[0]: r[3] for r in X.CONSIGNEES}; PCODE[X.KILN[0]] = X.KILN[3]
SIGNERS = ["J. Hollis", "P. Grant", "S. Malik", "T. Evans", "A. Brooks", "M. Doyle", "R. Patel", "K. Lowe", "D. Shaw", "L. Ward"]
pod = []
for r in X.DESPATCH:
    if r[2] != "Harborne Logistics" or r[0] < dt.date(2026, 11, 9) or r[8] != "Collected": continue
    l = next((l for l in X.LINES if l[0] == r[3]), None)
    signed = l[4] if l else r[6]
    if l and l[4] is None: continue
    dd = r[0] + dt.timedelta(days=1 if r[0].weekday() < 4 else 3)
    pod.append([r[3], r[0], dd, r[5], PCODE[r[4]], signed, X.rng.choice(SIGNERS), "Signed"])
PODROW = {}
for i, p in enumerate(pod, 5):
    for j, v in enumerate(p, 1): put(pd, i, j, v, DATE if j in (2, 3) else (INT if j == 6 else None))
    PODROW[p[0]] = i

# ======================= Despatch log =======================
dl = wb.create_sheet("Despatch log")
dl["A1"] = "Transport system export - bookings collected from 05/01/2026, all carriers"; dl["A1"].font = NOTE
header(dl, 2, ["Collected", "Booking", "Carrier", "Consignment no.", "Consignee code", "Consignee", "Pallets", "Depot", "Status"],
       [12, 10, 22, 16, 14, 32, 9, 14, 11])
for i, r in enumerate(X.DESPATCH, 3):
    for j, v in enumerate(r, 1): put(dl, i, j, v, DATE if j == 1 else (INT if j == 7 else None))
CANCEL_ROW = 3 + [r[3] for r in X.DESPATCH].index("HL-6108")

# ======================= Consignees =======================
cs = wb.create_sheet("Consignees")
cs["A1"] = "Caldwell Ceramics | Consignee master data"; cs["A1"].font = TFONT
cs["A2"] = "Delivery accounts from the sales ledger, 02/03/2026. Road distance in km from Longton works. Carrier zones per each carrier's schedule."; cs["A2"].font = NOTE
header(cs, 4, ["Code", "Consignee", "Delivery town", "Postcode", "Region", "Road distance (km)", "Harborne zone", "Delmont zone"],
       [9, 32, 16, 11, 13, 11, 10, 10])
CSROW = {}
DZ = {"A": "D1", "B": "D2", "C": "D3"}
for i, c in enumerate(X.CONSIGNEES, 5):
    for j, v in enumerate(list(c) + [DZ[c[6]]], 1): put(cs, i, j, v, INT if j == 6 else None)
    CSROW[c[1]] = i

# ======================= Sep check =======================
sc = wb.create_sheet("Sep check")
sc["A1"] = f"Check of Harborne invoice {X.SEP_NO} - collections w/c 14/09/2026"; sc["A1"].font = TFONT
sc["A2"] = "Checked 06/10/2026 J. Pryce. Short-paid the difference; remittance sent 14/10/2026."; sc["A2"].font = NOTE
header(sc, 4, ["Consignment", "Consignee", "Zone", "Pallets invoiced", "Pallets signed", "Rate applied (GBP)", "Basis", "Invoiced (GBP)", "Volume rebate (GBP)", "Payable (GBP)", "Difference (GBP)"],
       [14, 26, 7, 10, 10, 12, 28, 13, 12, 13, 13])
sep_inv = sep_pay = 0
for i, (cid, nm, z, p, s) in enumerate(X.SEP, 5):
    rate = X.sep_rate(nm, z); basis = "Clause 3.2 account rate" if nm in ("Marrick Stores", "Hartwell Homeware") else "Schedule 1 zone rate"
    inv = X.r2(X.r2(p * X.ZONE_RATE[z]) * 1.09); fr = X.r2(s * rate); rb = X.r2(fr * 0.05) if s >= 10 else 0.0
    pay = X.r2((fr - rb) * 1.09); sep_inv += inv; sep_pay += pay
    for j, v in enumerate([cid, nm, z, p, s], 1): put(sc, i, j, v, INT if j in (4, 5) else None)
    put(sc, i, 6, rate, GBP); put(sc, i, 7, basis)
    put(sc, i, 8, f"=ROUND(D{i}*VLOOKUP(C{i},Contract!$A$6:$B$8,2,FALSE)*1.09,2)", GBP, inv)
    put(sc, i, 9, f"=IF(E{i}>=10,ROUND(E{i}*F{i}*0.05,2),0)", GBP, rb)
    put(sc, i, 10, f"=ROUND((E{i}*F{i}-I{i})*1.09,2)", GBP, pay); put(sc, i, 11, f"=H{i}-J{i}", GBP, X.r2(inv - pay))
st = 5 + len(X.SEP)
put(sc, st, 1, "Total", font=Font(bold=True))
for col, v in ((8, sep_inv), (10, sep_pay), (11, sep_inv - sep_pay)):
    put(sc, st, col, f"=SUM({CL(col)}5:{CL(col)}{st-1})", GBP, X.r2(v), Font(bold=True))
assert abs(X.r2(sep_inv) - X.SEP_INV) < 0.005

# ======================= Invoice register =======================
ar = wb.create_sheet("Invoice register")
ar["A1"] = "Caldwell Ceramics | Freight invoice register (accounts payable)"; ar["A1"].font = TFONT
ar["A2"] = "GBP. Period is the week or month the invoice covers."; ar["A2"].font = NOTE
header(ar, 4, ["Invoice no.", "Supplier", "Invoice date", "Period commencing", "Invoice total (GBP)", "Due date", "Status", "Cost centre"],
       [13, 22, 12, 12, 14, 12, 18, 18])
for i, r in enumerate(X.AP, 5):
    last = r[0] == X.INVOICE_NO
    vals = r + [r[2] + dt.timedelta(days=30), "Awaiting approval" if last else "Paid", "4100 Distribution"]
    for j, v in enumerate(vals, 1): put(ar, i, j, v, DATE if j in (3, 4, 6) else (GBP if j == 5 else None))
NAR = 4 + len(X.AP)

# ======================= Spend by month =======================
sp = wb.create_sheet("Spend by month")
sp["A1"] = "Freight invoices by supplier and invoice month (GBP)"; sp["A1"].font = TFONT
sp["A2"] = "Source: Invoice register"; sp["A2"].font = NOTE
sups = ["Harborne Logistics", "Delmont Freight", "Kerr Pallet Network"]
header(sp, 4, ["Month"] + sups + ["Total"], [12, 18, 18, 18, 14])
for k, m in enumerate(range(1, 12)):
    i = 5 + k; ms = dt.date(2026, m, 1); me = (dt.date(2026, m + 1, 1) if m < 12 else dt.date(2027, 1, 1)) - dt.timedelta(days=1)
    put(sp, i, 1, ms, 'mmm yyyy')
    tot = 0
    for j, s in enumerate(sups, 2):
        v = X.r2(sum(r[4] for r in X.AP if r[1] == s and ms <= r[2] <= me)); tot += v
        f = (f"=SUMIFS('Invoice register'!$E$5:$E${NAR},'Invoice register'!$B$5:$B${NAR},{CL(j)}$4,"
             f"'Invoice register'!$C$5:$C${NAR},\">=\"&$A{i},'Invoice register'!$C$5:$C${NAR},\"<=\"&EOMONTH($A{i},0))")
        put(sp, i, j, f, GBP, v)
    put(sp, i, 5, f"=SUM(B{i}:D{i})", GBP, X.r2(tot))
put(sp, 16, 1, "Total", font=Font(bold=True))
for j in range(2, 6):
    put(sp, 16, j, f"=SUM({CL(j)}5:{CL(j)}15)", GBP, X.r2(sum(CACHE[("Spend by month", f"{CL(j)}{r}")] for r in range(5, 16))), Font(bold=True))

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

REFS = dict(rebate_row=REBATE_ROW, acct_row=ACCT_ROW, iv_rows=IVROW, inv_total_row=tr, amend_row=T0 + [t[0] for t in TERMS].index("9.1"),
            zone_clause_row=T0 + [t[0] for t in TERMS].index("3.1"), pod_rows={k: PODROW.get(k) for k in IVROW},
            cancel_row=CANCEL_ROW, cs_rows={n: CSROW[n] for n in X.NAMED if n in CSROW}, sep_rows=(5, st), n_cached=len(CACHE))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells"); print(REFS)
