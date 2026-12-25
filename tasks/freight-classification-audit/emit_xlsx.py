"""Emit workbook.xlsx (v4)."""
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

rm = sheet("Read me", "Brannock Fixtures | LTL freight bills, 2026", "Amounts in USD. Weights in pounds.")
table(rm, 4, ["Tab", "What it holds"], [("Statement", f"Tarrant Valley Freight statement {X.STMT}, keyed from the carrier's PDF."), ("Agreement", "Rates, discount, minimum charge and terms."), ("Shipping log", "Bills of lading shipped in the statement week."),
 ("Reweighs", "Certified reweighs sent by the carrier's terminal."), ("Paid bills", f"Tarrant Valley bills audited and paid in 2026: {len(X.HIST)}."), ("Spend by zone", "Paid bills by zone.")], [18, 80])
st = sheet("Statement", f"Tarrant Valley Freight - statement {X.STMT}", "Pickups 28 September to 2 October 2026. Fuel surcharge is shown at the foot.")
table(st, 4, ["PRO", "Pickup", "Destination", "Zone", "Weight (lb)", "Net line-haul (USD)"], [(b["pro"], b["day"], b["city"], b["zone"], b["w"], X.BILLED[b["pro"]]) for b in X.B], [10, 12, 22, 7, 12, 14], {2: DATE, 5: INT, 6: GBP})
NS = 4 + len(X.B); put(st, NS + 1, 5, "Line-haul"); put(st, NS + 1, 6, f"=SUM(F5:F{NS})", GBP, X.NL); put(st, NS + 2, 5, "Fuel"); put(st, NS + 2, 6, f"=ROUND(F{NS+1}*0.215,2)", GBP, X.FB); put(st, NS + 3, 5, "Statement total"); put(st, NS + 3, 6, f"=F{NS+1}+F{NS+2}", GBP, X.TB)
ag = sheet("Agreement", "LTL pricing agreement TVF-2217", "Tarrant Valley Freight and Brannock Fixtures, from 1 January 2026")
table(ag, 4, ["Zone", "Under 500 lb", "500 lb", "1,000 lb", "2,000 lb", "5,000 lb"], [(z, *r) for z, r in X.RATES.items()], [16, 20, 70, 11, 11, 11], {j: GBP for j in range(2, 7)})
ag["A9"] = "Rates are gross USD per 100 lb for FAK class 70, before discount."
table(ag, 11, ["Discount from", "Discount"], X.DISC, [16, 20], {1: DATE, 2: '0%'})
table(ag, 23, ["Month", "Fuel surcharge"], [(dt.date(2026, m, 1), v) for m, v in X.FUELS.items()], [16, 20], {1: "mmm yyyy", 2: "0.0%"})
table(ag, 15, ["Clause", "Heading", "Text"], [("3.1", "Minimum charge", f"USD {X.MIN:.0f} per shipment after discount."), ("3.2", "Discount", "By pickup date."), ("3.3", "Fuel surcharge", "Percent of the net line-haul charge, by pickup month, as listed."),
 ("4.1", "Weight", "Gross weight on the bill of lading. A certified reweigh replaces it."), ("5.2", "Rating", "Shipments are rated under the carrier's LTL rules tariff as applied since 1 January 2026."), ("6.1", "Payment", "30 days from the statement date. Overcharges may be short-paid.")], [16, 20, 70])
sl = sheet("Shipping log", "Bills of lading, 28 September to 2 October 2026")
table(sl, 4, ["PRO", "Ship date", "Destination", "ZIP", "Pieces", "Gross weight (lb)", "BOL"], [(b["pro"], b["day"], b["city"], b["zip"], b["pcs"], b["w"], f"BF-{77120+b['k']}") for b in X.B], [10, 12, 22, 9, 9, 14, 12], {2: DATE, 6: INT})
rw = sheet("Reweighs", "Certified reweighs, Tarrant Valley Columbus terminal")
table(rw, 4, ["Certificate", "Scaled", "PRO", "Pieces", "Dest. ZIP", "Certified weight (lb)"], [(f"RW-{9031+4*i}", c[3], c[0], X.BY[c[1]]["pcs"], X.BY[c[1]]["zip"], c[2]) for i, c in enumerate(sorted(X.CERT, key=lambda c: (c[3], c[1])))], [13, 12, 10, 9, 11, 16], {2: DATE, 6: INT})
CE = {c[0]: 5 + i for i, c in enumerate(sorted(X.CERT, key=lambda c: (c[3], c[1])))}
pb = sheet("Paid bills", "Tarrant Valley bills audited and paid, 2026")
NH = table(pb, 4, ["PRO", "Pickup", "Destination", "ZIP", "Zone", "Pieces", "Weight (lb)", "Paid (USD)", "Paid on"], X.HIST, [10, 12, 22, 9, 7, 8, 12, 12, 12], {2: DATE, 7: INT, 8: GBP, 9: DATE})
sp = sheet("Spend by zone", "Paid bills by zone, 2026 to date")
header(sp, 4, ["Zone", "Bills", "Paid (USD)"], [8, 10, 14])
for i, z in enumerate(X.RATES, 5):
    q = [h for h in X.HIST if h[4] == z]; put(sp, i, 1, z); put(sp, i, 2, f"=COUNTIFS('Paid bills'!$E$5:$E${NH},A{i})", INT, len(q)); put(sp, i, 3, f"=SUMIFS('Paid bills'!$H$5:$H${NH},'Paid bills'!$E$5:$E${NH},A{i})", GBP, X.r2(sum(h[7] for h in q)))
wb.save(OUT)
DR = next(5 + i for i, h in enumerate(X.HIST) if X.charge(h[6], h[4], h[1], False) != h[7])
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
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev: data = bake(data.decode(), rev[item.filename]).encode()
        if item.filename == "xl/workbook.xml": data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()
        zout.writestr(item, data)
shutil.move(tmp, OUT)

json.dump(dict(cert=CE, hist=DR, nh=NH, ns=NS), open(os.path.join(HERE, "refs.json"), "w"))
print("wrote", os.path.getsize(OUT), "bytes;", len(CACHE), "formulas")
