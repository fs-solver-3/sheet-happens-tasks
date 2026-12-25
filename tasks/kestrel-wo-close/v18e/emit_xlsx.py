"""Emit workbook.xlsx for the Kestrel October WO close.  openpyxl for styling/formulas, then a zip post-pass
that (1) bakes a cached value into every formula cell and (2) embeds the OVE surcharge letter as a picture
(openpyxl needs PIL for images, which this box lacks)."""
import os, re, sys, zipfile, shutil, html, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.comments import Comment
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
        ("Source systems", "GRN log, material issues and FG receipts exported from the ERP on 02-Nov-26; supplier despatch dates from the suppliers' advance shipping notices (ASNs), loaded as received to the Shipping notices tab. Pick lists from the warehouse system as at 22-Oct-26. Supplier and finishing remittances from AP."),
        ("Overflow stock", "Deliveries to the Miamisburg overflow warehouse are booked into the GRN log when called off to the plant, so their Received date can be weeks after despatch."),
        ("Currency", "US dollars unless stated."),
        ("Issue records", "Errors in the issue records are corrected to the pick list, which is the record of what was picked."),
        ("Supplier terms", "Supplier price terms, and supplier notices received, are filed on the Supplier master tab."),
        ("Status", "Data loaded; October costing to be prepared before the variance report is issued.")]
for i, (a, b) in enumerate(rows, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=True); rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)
rm["A12"] = "Version log"; rm["A12"].font = Font(bold=True, size=12)
header(rm, 13, ["Date", "Change", "By", "Version"])
vlog = [(X.D(10, 1), "September close rolled forward; tabs cleared and re-exported", "MT", "v1"),
        (X.D(10, 15), "Burden rate table updated from the controller's file", "MT", "v2"),
        (X.D(11, 2), "October ERP export loaded (GRN, issues, picks, FG receipts)", "JO", "v3"),
        (X.D(11, 3), "Outside finishing and AP remittances added", "JO", "v4")]
for i, v in enumerate(vlog, 14):
    for j, val in enumerate(v, 1):
        c = rm.cell(row=i, column=j, value=val)
        if j == 1: c.number_format = DATE
rm["A19"] = "Checks"; rm["A19"].font = Font(bold=True, size=12)
header(rm, 20, ["Check", "Formula", "Value", ""])
nGRN = len(X.LOTS); nISS = len(X.ISSUES); nFG = len(X.FG)
checks = [("GRN lines loaded", f"=COUNTA('GRN log'!A2:A{nGRN + 1})", nGRN),
          ("Material issue lines loaded", f"=COUNTA('Issues to WO'!A2:A{nISS + 1})", nISS),
          ("FG receipt lines loaded", f"=COUNTA('FG receipts'!A2:A{nFG + 1})", nFG),
          ("Orders closed in October", f"=COUNTIFS('WO register'!F2:F{len(X.WOS) + 1},\"Closed\",'WO register'!G2:G{len(X.WOS) + 1},\">=\"&DATE(2026,10,1),'WO register'!G2:G{len(X.WOS) + 1},\"<=\"&DATE(2026,10,31))", 8)]
for i, (a, f, v) in enumerate(checks, 21):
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

# ASNs: one per receipt, numbered per supplier in true despatch order (suppliers number their own notices;
#   gaps are notices to other customers). The loaded despatch date is desp_log (T20 lots: day/month swapped).
import random as _rnd
_ar = _rnd.Random(1817)
_ASN_PFX = {k: f"{k}-ASN-" for k in X.SUP}
_ASN_BASE = {k: _ar.randint(2100, 8800) for k in X.SUP}
ASN = {}
for k in X.SUP:
    n = _ASN_BASE[k]
    for L in sorted([L for L in X.LOTS if L["sup"] == k], key=lambda L: (L["desp"], L["recv"], L["item"])):
        n += _ar.randint(1, 4); ASN[L["id"] if "id" in L else id(L)] = f"{_ASN_PFX[k]}{n}"

# ======================= GRN log =======================
ws = wb.create_sheet("GRN log")
header(ws, 1, ["GRN no", "Lot", "Received", "Supplier", "PO no", "PO date", "ASN no", "Item", "Description", "Qty", "UoM",
               "Unit price", "Burden class", "Line value"], [11, 9, 11, 30, 10, 11, 12, 9, 40, 10, 6, 11, 22, 13])
LOTROW = {}
for i, L in enumerate(X.LOTS, 2):
    LOTROW[L["id"]] = i
    if "misc" in L: desc, uom = L["misc"]
    else: desc, uom = X.ITEMS[L["item"]]["desc"], X.ITEMS[L["item"]]["uom"]
    gq = L["qty"]
    if L["item"] in X.WEIGHT: uom, gq = "kg", L["kg"]
    money = EUR if L["eur"] else USD
    qf = QTY if uom in ("m", "kg") else INT
    vals = [L["grn"], L["id"], L["recv"], X.SUP[L["sup"]]["name"], L["po"], L["podate"], ASN[L["id"]], L["item"], desc, gq, uom, L["price"], L["cls"]]
    fm = [None, None, DATE, None, None, DATE, None, None, None, qf, None, money, None]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ws, i, j, v, f)
    put(ws, i, 14, f"=J{i}*L{i}", money, gq * L["price"])
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:N{len(X.LOTS)+1}"
NG = len(X.LOTS) + 1

# ======================= Shipping notices =======================
ws = wb.create_sheet("Shipping notices")
header(ws, 1, ["ASN no", "Supplier", "Despatch date", "PO no", "Item", "Qty", "UoM", "Ship to", "Carrier ref"], [15, 30, 13, 10, 9, 10, 6, 20, 14])
ASNROW = {}
_sn = sorted(X.LOTS, key=lambda L: (L["desp_log"], L["sup"], ASN[L["id"]]))
for i, L in enumerate(_sn, 2):
    ASNROW[L["id"]] = i
    uom = "kg" if L["item"] in X.WEIGHT else ("ea" if "misc" in L else X.ITEMS[L["item"]]["uom"])
    if "misc" in L: uom = L["misc"][1]
    q = L["kg"] if L["item"] in X.WEIGHT else L["qty"]
    for j, (v, f) in enumerate(zip([ASN[L["id"]], X.SUP[L["sup"]]["name"], L["desp_log"], L["po"], L["item"], q, uom, "Miamisburg overflow" if L["shipto"] == "overflow" else "Dayton plant", f"PRO {_ar.randint(4100000, 4999999)}"],
                                   [None, None, DATE, None, None, QTY if uom in ("m", "kg") else INT, None, None, None]), 1):
        put(ws, i, j, v, f)
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:I{len(X.LOTS)+1}"

# ======================= Issues to WO =======================
ws = wb.create_sheet("Issues to WO")
header(ws, 1, ["Issue no", "Date", "Works order", "Item", "Lot", "Qty", "UoM", "Unit cost", "Ext cost", "Burden class", "Burden %", "Burdened cost"],
       [11, 11, 12, 9, 9, 10, 6, 11, 12, 22, 9, 13])
for i, x in enumerate(X.ISSUES, 2):
    L = x["lot"]; uom = X.ITEMS[x["item"]]["uom"] if x["item"] in X.ITEMS else "ea"
    vals = [x["no"], x["date"], x["wo"], x["item"], L["id"], x["qty"], uom]
    fm = [None, DATE, None, None, None, QTY if uom == "m" else INT, None]
    for j, (v, f) in enumerate(zip(vals, fm), 1): put(ws, i, j, v, f)
    b = X.draft_burden(L["cls"])
    uc = L["price"] * L["w_tab"]
    ext = x["qty"] * uc
    put(ws, i, 8, f"=INDEX('GRN log'!$L$2:$L${NG},MATCH(E{i},'GRN log'!$B$2:$B${NG},0))*IFERROR(VLOOKUP(D{i},'Profile weights'!$A$4:$C$7,3,FALSE),1)", USD, uc)
    put(ws, i, 9, f"=F{i}*H{i}", USD, ext)
    put(ws, i, 10, f"=INDEX('GRN log'!$M$2:$M${NG},MATCH(E{i},'GRN log'!$B$2:$B${NG},0))", None, L["cls"])
    put(ws, i, 11, f"=VLOOKUP(J{i},'Burden rates'!$A$5:$B$8,2,FALSE)", PCT, b)
    put(ws, i, 12, f"=I{i}*(1+K{i})", USD, ext * (1 + b))
NI = len(X.ISSUES) + 1
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:L{NI}"

# ======================= Pick lists =======================
ws = wb.create_sheet("Pick lists")
header(ws, 1, ["Works order", "Item", "Lot", "Qty required", "Qty issued", "Issue ref", "Status"], [12, 9, 9, 12, 11, 11, 11])
for i, p in enumerate(X.PICKS, 2):
    f = QTY if p["item"] in X.ITEMS and X.ITEMS[p["item"]]["uom"] == "m" else INT
    for j, (v, fm) in enumerate(zip([p["wo"], p["item"], p["lot"], p["req"], p["iss"], p["ref"], p["status"]], [None, None, None, f, f, None, None]), 1):
        put(ws, i, j, v, fm)
ws.freeze_panes = "A2"; ws.auto_filter.ref = f"A1:G{len(X.PICKS)+1}"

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
    if f.get("misposted"): FINROW["mis"] = i
    if f["inv"] == X.DUP_INV and not f["total_line"]: FINROW.setdefault("dup_items", []).append(i)
NF = len(X.FIN) + 1
ws.freeze_panes = "A2"

# ======================= AP remittances =======================
ws = wb.create_sheet("AP remittances")
header(ws, 1, ["Payment run", "Paid", "Supplier", "Invoice", "Amount paid", "Note"], [12, 11, 30, 14, 13, 90])
rem = []
for inv, tot in X.INV_TOTAL.items():
    idate = min(f["date"] for f in X.FIN if f["inv"] == inv)
    paid = idate + dt.timedelta(days=12)
    if paid <= X.D(11, 2): rem.append((paid, "Buckeye Powder Coat LLC", inv, tot, ""))
r2 = X.random.Random(7)
for k in range(46):   # other suppliers' payments (decoy volume)
    sup = r2.choice(["Ohio Valley Extrusions LLC", "Lakeshore Aluminum Co.", "Polytherm Components Inc.", "Midwest Seal & Gasket",
                     "Tri-County Fastener Supply", "Great Plains Packaging", "Miami Valley Industrial Supply", "Perfiles del Norte S.A. de C.V."])
    paid = X.D(9, 4) + dt.timedelta(days=7 * r2.randint(0, 8))
    rem.append((paid, sup, f"{sup.split()[0][:3].upper()}-{r2.randint(10000, 99999)}", round(r2.uniform(800, 42000), 2),
                "Remittance advice emailed" if r2.random() < 0.25 else ""))
_ipv = sorted(X.IPV, key=lambda L: L["recv"])
rem.append((X.D(10, 30), "Polytherm Components Inc.", X.IPV_INV, X.IPV_AMT,
            f"TB-24 on {', '.join(L['grn'] for L in _ipv)}, invoiced at contract price. Paid as invoiced."))
rem.sort()
REMROW = None
IPVROW = None
for i, (paid, sup, inv, amt, note) in enumerate(rem, 2):
    run = f"PR-{(paid - X.D(1, 1)).days // 7:03d}"
    for j, (v, fm) in enumerate(zip([run, paid, sup, inv, amt, note or None], [None, DATE, None, None, USD, None]), 1): put(ws, i, j, v, fm)
    if inv == X.DUP_INV: REMROW = i
    if inv == X.IPV_INV: IPVROW = i
assert REMROW, "dup invoice not yet paid - adjust dates"
ws.freeze_panes = "A2"

# ======================= Quality log =======================
ws = wb.create_sheet("Quality log")
ws["A1"] = "Quality inspection log - shop floor (QA)"; ws["A1"].font = Font(bold=True, size=12)
header(ws, 3, ["Date", "Works order", "Check", "Result", "Frames", "Inspector", "Note"], [11, 12, 24, 9, 8, 11, 70])
for i, q in enumerate(X.QA, 4):
    for j, (v, fm) in enumerate(zip([q["date"], q["wo"], q["check"], q["result"], q["qty"], q["by"], q["note"]], [DATE, None, None, None, INT, None, None]), 1):
        put(ws, i, j, v, fm)
    if q["result"] == "Reject": QAROW = i
ws.freeze_panes = "A4"

# ======================= Burden rates =======================
ws = wb.create_sheet("Burden rates")
ws.column_dimensions["A"].width = 24; ws.column_dimensions["B"].width = 10; ws.column_dimensions["C"].width = 12; ws.column_dimensions["D"].width = 12
ws["A1"] = "Material burden rates - FY2026"; ws["A1"].font = TFONT
ws["A2"] = "Receiving, inspection, stores and inbound handling, charged on material issued to works orders."; ws["A2"].font = SUBFONT
header(ws, 4, ["Class", "Rate", "Valid from", "Valid to"])
for i, (c, r, f, t) in enumerate(X.BURDEN, 5):
    put(ws, i, 1, c); put(ws, i, 2, r, PCT); put(ws, i, 3, f, DATE); put(ws, i, 4, t, DATE)
    if c == X.BURDEN_REV[0]:
        BREV_ROW = i
        cm = Comment("M. Torres, 21-Oct-26:\nController approved 4.6% for domestic profile on issues from 01-Sep-26 "
                     "(Q3 re-forecast, memo FM-26-114: higher inbound freight and inspection on mill lots). "
                     "Not yet keyed here - table refresh due with the November close.", "M. Torres")
        cm.width = 300; cm.height = 110
        ws.cell(row=i, column=2).comment = cm
ws["A10"] = "Method"; ws["A10"].font = Font(bold=True)
notes = ["Rates are reviewed at the half-year; the table holds the rates in force.",
         "Where no class rate applies, the base burden of 3.0% is used.",
         "Burden is charged on the full US-dollar cost of each lot issued, as invoiced.",
         "Outside processing (finishing) carries no material burden."]
for i, n in enumerate(notes, 11): ws.cell(row=i, column=1, value=n)

# ======================= Profile weights =======================
ws = wb.create_sheet("Profile weights")
ws["A1"] = "Extrusion weights (die drawings)"; ws["A1"].font = Font(bold=True, size=12)
header(ws, 3, ["Item", "Description", "Weight", "Bar length (m)", "Bar weight (kg)", "Die no"], [9, 40, 9, 13, 14, 10])
for i, k in enumerate(["P-3010", "P-3020", "P-3040", "P-3060"], 4):
    dies = {"P-3010": "OV-4471", "P-3020": "OV-4472", "P-3040": "OV-4490", "P-3060": "OV-4475"}
    for j, (v, fm) in enumerate(zip([k, X.ITEMS[k]["desc"], X.WEIGHT_TABLE[k], 6.5, round(X.WEIGHT[k] * 6.5, 3), dies[k]], [None, None, "0.000", "0.0", "0.000", None]), 1):
        put(ws, i, j, v, fm)
ws["A9"] = "Profile is bought and invoiced by weight. Issues to works orders are in metres."

# ======================= FX rates =======================
ws = wb.create_sheet("FX rates")
for c, w_ in zip("ABCDE", [12, 13, 13, 13, 13]): ws.column_dimensions[c].width = w_
ws["A1"] = "Month-average rates (treasury)"; ws["A1"].font = Font(bold=True, size=12)
header(ws, 3, ["Month", "USD per EUR", "USD per GBP", "USD per CAD", "USD per CHF"])
OTHER = {"2026-07": (1.3412, 0.7281, 1.2405), "2026-08": (1.3378, 0.7264, 1.2457), "2026-09": (1.3455, 0.7302, 1.2513), "2026-10": (1.3321, 0.7247, 1.2398)}
for i, (m, r) in enumerate(X.FX.items(), 4):
    put(ws, i, 1, dt.date(int(m[:4]), int(m[5:]), 1), "mmm-yy"); put(ws, i, 2, r, "0.0000")
    for j, v in enumerate(OTHER[m], 3): put(ws, i, j, v, "0.0000")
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
header(ws, 1, ["Item", "Description", "UoM", "Budget cost", "Buyer", "Reorder point", "Type"], [9, 42, 6, 12, 8, 13, 16])
items = [(k, v["desc"], "kg" if k in X.WEIGHT else v["uom"], round(X.PRICE[("OVE", k)] / X.WEIGHT[k] * 0.985, 2) if k in X.WEIGHT else X.PRICE[(X.NONPROFILE_SUP[k], k)]) for k, v in X.ITEMS.items()]
items += [(c, d, u, p) for c, d, u, s, p in X.MISC]
items += [("TL-4490", "Extrusion die OV-4490 (P-3040 mullion)", "ea", 2400.00)]
for i, (k, d, u, p) in enumerate(items, 2):
    for j, (v, fm) in enumerate(zip([k, d, u, p, "MT" if k[0] in "PT" else "JO", 1500 if u == "m" else 500], [None, None, None, USD if p > 0.1 else '"$"#,##0.000', None, INT]), 1):
        put(ws, i, j, v, fm)
    put(ws, i, 7, "Tooling" if k.startswith("TL-") else ("Direct material" if k in X.ITEMS else ("Packaging" if k[:2] in ("PK", "LB") else "MRO supplies")))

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
REFS = dict(ipv_rem_row=IPVROW, ipv_grn_rows=[LOTROW[L["id"]] for L in X.IPV], die_item_row=len(items) + 1, swap_rows=[LOTROW[L["id"]] for L in X.LOTS if L.get("swap")], swap_asn_rows=[ASNROW[L["id"]] for L in X.LOTS if L.get("swap")], nearmiss_asn_rows=[ASNROW[L["id"]] for L in X.LOTS if L["forced"] == "NEARMISS"], asn_row=ASNROW, brev_row=BREV_ROW, eur_rows=[LOTROW[L["id"]] for L in X.LOTS if L["eur"]], tx_issue_row=X.ISSUES.index(X.TX_ISSUE) + 2,
            tx_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p["ref"] == X.TX_ISSUE["no"]), p3020_row=5,
            wo26471_row=WOROW["WO-26471"], wo26417_row=WOROW["WO-26417"], dup_total_row=FINROW["dup_total"],
            dup_item_rows=FINROW["dup_items"], rem_row=REMROW, nearmiss_rows=[LOTROW[L["id"]] for L in X.LOTS if L["forced"] == "NEARMISS"],
            ove_row=2, closed_rows={w: WOROW[w] for w in X.CLOSED}, qa_row=QAROW, mis_fin_row=FINROW['mis'], die_issue_row=X.ISSUES.index(X.DIE_ISSUE) + 2, die_grn_row=LOTROW[X.DIE['id']], rerec_fg_row=next(i for i, f in enumerate(X.FG, 2) if f.get('rerec')), rework_qa_row=next(i for i, q in enumerate(X.QA, 4) if q['wo'] == 'WO-26429' and q['qty'] == 6 and 'FG store' in q['note']), mis_fg_row=next(i for i, f in enumerate(X.FG, 2) if f.get('misfiled')), n_cached=len(CACHE), t12_issue_row=X.ISSUES.index(X.T12_ISSUE) + 2, t12_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p['ref'] == X.T12_ISSUE['no']), t12_grn_row=LOTROW[X.T12_ISSUE['lot']['id']], t13_issue_row=X.ISSUES.index(X.T13_ISSUE) + 2, t13_orig_row=next(i for i, x in enumerate(X.ISSUES, 2) if x['lot'] is X.T13_ISSUE['lot'] and x['wo'] == 'WO-26402' and not x.get('dup') and x['qty'] == X.T13_ISSUE['qty']), t13_grn_row=LOTROW[X.T13_ISSUE['lot']['id']], t14_issue_row=X.ISSUES.index(X.T14_ISSUE) + 2, t14_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p['ref'] == X.T14_ISSUE['no']), t15_issue_row=X.ISSUES.index(X.T15_ISSUE) + 2, t15_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p['ref'] == X.T15_ISSUE['no']), t16_issue_row=X.ISSUES.index(X.T16_ISSUE) + 2, t16_pick_row=next(i for i, p in enumerate(X.PICKS, 2) if p['ref'] == X.T16_ISSUE['no']))
_ove = sorted([L for L in X.LOTS if L["sup"] == "OVE"], key=lambda L: int(ASN[L["id"]].rsplit("-", 1)[1]))
REFS["swap_asn"] = []
for L in X.LOTS:
    if not L.get("swap"): continue
    k = _ove.index(L); prv, nxt = _ove[k - 1], _ove[k + 1]
    REFS["swap_asn"].append(dict(lot=L["id"], asn=ASN[L["id"]], row=ASNROW[L["id"]], shown=L["desp_log"].isoformat(), true=L["desp"].isoformat(),
        prev=dict(asn=ASN[prv["id"]], date=prv["desp_log"].isoformat(), row=ASNROW[prv["id"]]), next=dict(asn=ASN[nxt["id"]], date=nxt["desp_log"].isoformat(), row=ASNROW[nxt["id"]]),
        grn_row=LOTROW[L["id"]], po_date=L["podate"].isoformat(), recv=L["recv"].isoformat()))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(CACHE), "formula cells cached"); print(REFS)
