"""emit_xlsx.py - writes workbook.xlsx from design.py, bakes cached values into every formula, embeds the RC-07 picture.
Writes refs.json (cell addresses of every planted fact) for gen_parts.py."""
import sys, os, re, json, zipfile, shutil, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.comments import Comment
from openpyxl.drawing.image import Image as XLImage
from PIL import Image, ImageDraw, ImageFont
import design as X

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "workbook.xlsx")
CACHE = {}          # (sheet, coord) -> cached value
REFS = {}
BOLD = Font(name="Calibri", bold=True)
TITLE = Font(name="Calibri", bold=True, size=13)
HDR_FILL = PatternFill("solid", fgColor="DDE4EE")
NOTE = Font(name="Arial", size=9, italic=True, color="555555")
DFMT = "dd-mmm-yy"
wb = Workbook()

def header(ws, row, cols, widths=None):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font = BOLD; cell.fill = HDR_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i) if i <= 26 else "A" + chr(64 + i - 26)].width = w

def put(ws, r, c, v, fmt=None, cached=None, font=None):
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if font: cell.font = font
    if isinstance(v, str) and v.startswith("="):
        assert cached is not None, (ws.title, cell.coordinate)
        CACHE[(ws.title, cell.coordinate)] = cached
    return cell

def title(ws, text, sub=None):
    ws["A1"] = text; ws["A1"].font = TITLE
    if sub: ws["A2"] = sub; ws["A2"].font = NOTE

# ------------------------------------------------------------------ Read me
ws = wb.active; ws.title = "Read me"
title(ws, "Thornbury Hydraulics Ltd - Plant 2 (Leyland Road) - FY26 year-end stock count pack")
rows = [
    ("Purpose", "Working pack for the wall-to-wall count of Plant 2 stores and finished goods at the 30 November 2026 financial year end. Finance posts the book-to-physical adjustment from this pack."),
    ("Count date", "Monday 30 November 2026. Stock movements frozen from 14:00; counting 14:30 to 21:00."),
    ("Currency", "GBP. Quantities are in each item's stock unit (Item master, column D)."),
    ("", ""),
    ("Tab", "What it holds"),
    ("Variance report", "ERP book-v-count variance report: every item where the keyed tag total differs from book."),
    ("Book stock", "ERP on-hand by item for period 11/2026, all postings dated up to 30 November (Plant 2, all stores)."),
    ("Count tags", "All tags keyed from the count, one row per tag."),
    ("Tag control", "Tag ranges issued per team, voided tags and the recount register."),
    ("Item master", "Item codes, stock unit, pack quantity, default bin, make/buy."),
    ("Bin master", "Plant 2 locations and what each is assigned to."),
    ("Standard costs", "Standard cost table used by the variance report."),
    ("Goods-in dock log", "Goods-in desk log, 23 Nov to 2 Dec 2026."),
    ("GRN postings", "ERP goods-receipt postings with lot numbers."),
    ("Gatehouse log", "Vehicle movements in and out of Plant 2, 23 Nov to 2 Dec 2026."),
    ("Transfer postings", "ERP inter-plant transfer orders posted at Plant 2 in the period."),
    ("Scrap postings", "ERP scrap postings at Plant 2 in November 2026 (quality write-offs)."),
    ("Plant 1 goods-in", "Plant 1 (Thornbury Road) goods-in log, received from Plant 2 and suppliers."),
    ("VMI", "Kellan Fixings vendor-managed inventory agreement (extract) and their stock statement."),
    ("Count instructions", "Instructions issued to count teams."),
    ("Approval policy", "Who signs off stock adjustments."),
    ("Works orders", "Plant 2 assembly works orders open or closed in October-November 2026."),
    ("BOM", "Bills of materials for the Plant 2 pump range."),
    ("", ""),
    ("Version log", ""),
    ("30-Nov-26 21:40", "Tag keying complete (Stores admin)."),
    ("01-Dec-26 09:50", "Variance report run from ERP on period 11/2026 book (C. Doyle)."),
    ("01-Dec-26 10:30", "Pack copied to Finance for the adjustment journal."),
]
for i, (a, b) in enumerate(rows, 3):
    ws.cell(row=i, column=1, value=a).font = BOLD if a in ("Tab", "Version log", "Purpose", "Count date", "Currency") else Font(name="Calibri")
    ws.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True, vertical="top")
ws.column_dimensions["A"].width = 22; ws.column_dimensions["B"].width = 110

# ------------------------------------------------------------------ Item master
im = wb.create_sheet("Item master")
title(im, "Item master - Plant 2 (extract 30-Nov-26)")
header(im, 3, ["Item", "Description", "Category", "Stock unit", "Pack qty", "Default bin", "Make/Buy"], [13, 34, 16, 10, 9, 12, 10])
IMROW = {}
for r, c in enumerate(X.CODES, 4):
    it = X.items[c]; IMROW[c] = r
    for j, v in enumerate([c, it["desc"], it["cat"], it["uom"], it["pack"], it["bin"], it["make"]], 1):
        im.cell(row=r, column=j, value=v)

# ------------------------------------------------------------------ Bin master
bm = wb.create_sheet("Bin master")
title(bm, "Bin master - Plant 2 locations")
header(bm, 3, ["Location", "Zone", "Type", "Assigned to", "Capacity"], [12, 15, 15, 26, 16])
BMROW = {}
for r, loc in enumerate(sorted(X.bins), 4):
    b = X.bins[loc]; BMROW[loc] = r
    for j, v in enumerate([loc, b["zone"], b["type"], b["item"], b["cap"]], 1):
        bm.cell(row=r, column=j, value=v)

# ------------------------------------------------------------------ Standard costs (struck withdrawn rows above the live rows)
sc = wb.create_sheet("Standard costs")
title(sc, "Standard costs - FY26 (cost roll effective 01-Dec-25)", "Exported from ERP costing (material valuation view).")
header(sc, 4, ["Item", "Description", "Standard price", "Price unit", "Effective from", "Cost run"], [13, 34, 13, 10, 13, 16])
SCROW = {}; STRUCK_ROW = {}
r = 5
STRIKE = Font(name="Calibri", strike=True)
for c in X.CODES:
    it = X.items[c]
    if c in X.STRUCK:
        for j, (v, f) in enumerate([(c, None), (it["desc"], None), (float(X.STRUCK[c]), "#,##0.00"), (it["per"], None), (dt.date(2026, 12, 1) if c in X.FY27 else dt.date(2026, 10, 1), DFMT), ("FY27 roll" if c in X.FY27 else "Q4 re-cost", None)], 1):
            cell = sc.cell(row=r, column=j, value=v); cell.font = STRIKE
            if f: cell.number_format = f
        STRUCK_ROW[c] = r; r += 1
    for j, (v, f) in enumerate([(c, None), (it["desc"], None), (float(it["price"]), "#,##0.00"), (it["per"], None), (dt.date(2025, 12, 1), DFMT), ("FY26 roll", None)], 1):
        cell = sc.cell(row=r, column=j, value=v)
        if f: cell.number_format = f
    SCROW[c] = r; r += 1
SC_LAST = r - 1

# ------------------------------------------------------------------ Book stock
bk = wb.create_sheet("Book stock")
title(bk, "ERP on-hand - Plant 2 - period 11/2026 (postings dated up to 30-Nov-26)")
header(bk, 3, ["Item", "Description", "Stock unit", "Book qty"], [13, 34, 10, 11])
BKROW = {}
for r, c in enumerate(X.CODES, 4):
    BKROW[c] = r
    for j, v in enumerate([c, X.items[c]["desc"], X.items[c]["uom"], X.book[c]], 1):
        bk.cell(row=r, column=j, value=v)
BK_LAST = 3 + len(X.CODES)

# ------------------------------------------------------------------ Count tags
ct = wb.create_sheet("Count tags")
title(ct, "Count tags keyed - Plant 2 - 30-Nov-26")
header(ct, 3, ["Tag no", "Team", "Location", "Item", "Lot", "Qty", "Counted by", "Checked by", "Remarks"], [8, 6, 11, 13, 12, 8, 14, 14, 22])
CTROW = {}
for r, t in enumerate(X.tags, 4):
    CTROW[t["tag"]] = r
    for j, v in enumerate([t["tag"], t["team"], t["loc"], t["item"], t["lot"] or None, t["qty"], t["counter"], t["checker"], t["remark"] or None], 1):
        ct.cell(row=r, column=j, value=v)
CT_LAST = 3 + len(X.tags)

# ------------------------------------------------------------------ Variance report (formulas)
vr = wb.create_sheet("Variance report", 1)
title(vr, "Book v count variance - Plant 2 - count of 30-Nov-26", "ERP report INV-VAR-02, run 01-Dec-26 09:50 on period 11/2026 book. Items where keyed tag total differs from book.")
header(vr, 4, ["Item", "Description", "Stock unit", "Book qty", "Tag qty", "Difference", "Standard cost", "Value at standard"], [13, 30, 10, 10, 10, 11, 13, 16])
VRROW = {}
r = 5
for c in X.var_items:
    VRROW[c] = r
    put(vr, r, 1, c)
    put(vr, r, 2, X.items[c]["desc"]); put(vr, r, 3, X.items[c]["uom"])
    bq = X.book[c]; tq = X.raw_counted(c); cost = float(X.TRAP_COST[c])
    put(vr, r, 4, f"=VLOOKUP(A{r},'Book stock'!$A$4:$D${BK_LAST},4,FALSE)", "#,##0", bq)
    put(vr, r, 5, f"=SUMIFS('Count tags'!$F$4:$F${CT_LAST},'Count tags'!$D$4:$D${CT_LAST},A{r})", "#,##0", tq)
    put(vr, r, 6, f"=E{r}-D{r}", "#,##0;-#,##0", tq - bq)
    put(vr, r, 7, f"=VLOOKUP(A{r},'Standard costs'!$A$5:$C${SC_LAST},3,FALSE)", "#,##0.00", cost)
    put(vr, r, 8, f"=ROUND(F{r}*G{r},2)", "#,##0.00;-#,##0.00", float(X.TRAP_GBP[c]))
    r += 1
first, last = 5, r - 1
put(vr, r, 1, "Net", font=BOLD)
put(vr, r, 8, f"=SUM(H{first}:H{last})", "#,##0.00;-#,##0.00", float(X.TRAP_NET), font=BOLD)
VR_NET = r
r += 2
put(vr, r, 1, "Checks", font=BOLD); r += 1
ntags = len(X.tags); tot = sum(t["qty"] for t in X.tags)
put(vr, r, 1, "Tags keyed"); put(vr, r, 5, f"=COUNT('Count tags'!$A$4:$A${CT_LAST})", "#,##0", ntags); r += 1
put(vr, r, 1, "Total units on tags"); put(vr, r, 5, f"=SUM('Count tags'!$F$4:$F${CT_LAST})", "#,##0", tot); r += 1
put(vr, r, 1, "Total book units"); put(vr, r, 5, f"=SUM('Book stock'!$D$4:$D${BK_LAST})", "#,##0", sum(X.book.values())); r += 1

# ------------------------------------------------------------------ Tag control
tc = wb.create_sheet("Tag control")
title(tc, "Tag control - count of 30-Nov-26", "Tags 2001-2650 issued in books of 50. All unused tags returned to the count controller (M. Ainsworth).")
header(tc, 4, ["Team", "First tag", "Last tag", "Counter", "Checker", "Tags keyed"], [7, 10, 10, 15, 15, 11])
r = 5
for tm, a, b, cn, ck, used in X.team_counts:
    for j, v in enumerate([tm, a, b, cn, ck], 1):
        tc.cell(row=r, column=j, value=v)
    put(tc, r, 6, f"=COUNTIFS('Count tags'!$B$4:$B${CT_LAST},A{r})", "0", sum(1 for t in X.tags if t["team"] == tm))
    r += 1
r += 1
put(tc, r, 1, "Voided tags", font=BOLD); r += 1
header(tc, r, ["Tag no", "Team", "Reason"]); r += 1
for v in X.voids:
    tc.cell(row=r, column=1, value=v["tag"]); tc.cell(row=r, column=2, value=v["team"]); tc.cell(row=r, column=3, value=v["reason"]); r += 1
r += 1
put(tc, r, 1, "Recount register", font=BOLD); r += 1
header(tc, r, ["Sheet", "Tag no", "Item", "Location", "Tag qty", "Recount qty", "Result"]); r += 1
RC_ROWS = []
for rc in X.recounts:
    for j, v in enumerate([rc["rc"], rc["tag"], rc["item"], rc["loc"], rc["qty"], rc["recount"], "Agreed to tag"], 1):
        tc.cell(row=r, column=j, value=v)
    RC_ROWS.append(r); r += 1
tc.column_dimensions["G"].width = 14

# recount sheet picture (RC-07) --------------------------------------------------
def font(sz, bold=False, hand=False):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    if hand:
        p = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
    return ImageFont.truetype(p, sz)
W, H = 1100, 900
img = Image.new("RGB", (W, H), (250, 249, 244)); d = ImageDraw.Draw(img)
d.rectangle([20, 20, W - 20, H - 20], outline=(60, 60, 60), width=3)
d.text((45, 40), "THORNBURY HYDRAULICS LTD  -  PLANT 2", font=font(30, True), fill=(20, 20, 20))
d.text((45, 85), "STOCK COUNT  -  RECOUNT SHEET", font=font(26, True), fill=(20, 20, 20))
d.text((820, 88), "No. RC-07", font=font(26, True), fill=(150, 20, 20))
d.line([40, 130, W - 40, 130], fill=(60, 60, 60), width=2)
d.text((60, 150), "Count date", font=font(22), fill=(40, 40, 40)); d.text((230, 142), "30/11/2026", font=font(32, hand=True), fill=(25, 45, 140))
d.text((560, 150), "Ordered by", font=font(22), fill=(40, 40, 40)); d.text((720, 142), "M. Ainsworth", font=font(32, hand=True), fill=(25, 45, 140))
cols = [(50, "Tag no."), (175, "Location"), (320, "Item"), (520, "Qty on tag"), (690, "Recount qty"), (870, "Initials")]
y = 215
d.rectangle([40, y - 8, W - 40, y + 34], fill=(225, 225, 218))
for x0, lab in cols:
    d.text((x0 + 5, y), lab, font=font(21, True), fill=(30, 30, 30))
y += 44
for row in X.RC07_ROWS:
    d.line([40, y + 46, W - 40, y + 46], fill=(150, 150, 150), width=1)
    for (x0, _), val in zip(cols, [str(row["tag"]), row["loc"], row["item"], str(row["qty"]), str(row["recount"]), "NP"]):
        d.text((x0 + 8, y + 2), val, font=font(34, hand=True), fill=(25, 45, 140))
    y += 56
for k in range(max(0, 5 - len(X.RC07_ROWS))):
    d.line([40, y + 46, W - 40, y + 46], fill=(150, 150, 150), width=1); y += 56
y += 20
d.text((60, y), "Recounted by", font=font(22), fill=(40, 40, 40)); d.text((250, y - 8), "N. Patel", font=font(32, hand=True), fill=(25, 45, 140))
d.text((560, y), "Witness (audit)", font=font(22), fill=(40, 40, 40)); d.text((760, y - 8), "R. Haworth  BDK", font=font(32, hand=True), fill=(25, 45, 140))
y += 60
d.text((60, y), "Time", font=font(22), fill=(40, 40, 40)); d.text((250, y - 8), "20:40", font=font(32, hand=True), fill=(25, 45, 140))
d.text((560, y), "Controller", font=font(22), fill=(40, 40, 40)); d.text((760, y - 8), "M. Ainsworth", font=font(32, hand=True), fill=(25, 45, 140))
d.text((45, H - 60), "Recount quantity replaces the tag quantity. Return this sheet to the count controller.", font=font(18), fill=(90, 90, 90))
img = img.rotate(-0.8, expand=False, fillcolor=(250, 249, 244))
PIC = os.path.join(HERE, "rc07.png"); img.save(PIC)
pic = XLImage(PIC); pic.width, pic.height = W * 0.75, H * 0.75
tc.add_image(pic, "I4")
REFS["picture_anchor"] = "Tag control!I4"

# Calvert Agri returns note picture (T9) ---------------------------------------
W2, H2 = 1000, 760
im2 = Image.new("RGB", (W2, H2), (255, 255, 255)); d = ImageDraw.Draw(im2)
d.rectangle([0, 0, W2, 110], fill=(34, 96, 58))
d.text((40, 25), "CALVERT AGRI LTD", font=font(40, True), fill=(255, 255, 255))
d.text((40, 75), "Harrowby Farm Machinery Division  -  Garstang Road, Preston", font=font(18), fill=(225, 240, 228))
d.text((40, 140), "RETURNS NOTE", font=font(30, True), fill=(20, 20, 20))
d.text((640, 145), "RMA-2611-04", font=font(28, True), fill=(150, 20, 20))
y = 205
for lab, val in [("To", "Thornbury Hydraulics Ltd - Plant 2 goods-in"), ("Date sent", "26/11/2026"),
                 ("Goods", "2 x P2-620, 1 x P2-1200 gear pumps; 1 x P3-300 piston pump"), ("Serial nos", "P2620-24117, P2620-24152, P21200-03317, P3300-08841"),
                 ("Reason", "Shaft seal leaking - warranty claim"), ("Action", "Repair and return to Calvert Agri")]:
    d.text((40, y), lab, font=font(22, True), fill=(60, 60, 60)); d.text((260, y), val, font=font(22), fill=(20, 20, 20)); y += 46
d.text((40, y + 15), "These goods remain the property of Calvert Agri Ltd. No credit is requested.", font=font(20, True), fill=(20, 20, 20))
d.rectangle([40, y + 70, W2 - 40, y + 210], outline=(120, 120, 120), width=2)
d.text((55, y + 80), "Received (goods-in)", font=font(20), fill=(60, 60, 60))
d.text((60, y + 115), "J. Hartley   26/11/26  10:40   bay 3", font=font(34, hand=True), fill=(25, 45, 140))
d.text((55, y + 170), "Stored: overflow racking pending workshop", font=font(18), fill=(60, 60, 60))
PIC2 = os.path.join(HERE, "calvert_rma.png"); im2.save(PIC2)
pic2 = XLImage(PIC2); pic2.width, pic2.height = W2 * 0.75, H2 * 0.75

# ------------------------------------------------------------------ Goods-in dock log
gd = wb.create_sheet("Goods-in dock log")
title(gd, "Goods-in desk log - Plant 2")
header(gd, 3, ["Date", "Time", "PO", "Supplier", "Item", "Qty", "Bay", "GRN"], [11, 7, 11, 20, 13, 8, 5, 13])
GDROW = {}
for r, x in enumerate(X.dock, 4):
    GDROW[x["grn"] or x["po"]] = r
    for j, v in enumerate([x["day"], x["tm"], x["po"], x["supplier"], x["item"], x["qty"], x["bay"], x["grn"]], 1):
        c = gd.cell(row=r, column=j, value=v)
        if j == 1: c.number_format = DFMT
gd.add_image(pic2, "J4")

# ------------------------------------------------------------------ GRN postings
gp = wb.create_sheet("GRN postings")
title(gp, "ERP goods receipts - Plant 2 - posting dates 29-Sep-26 to 02-Dec-26 (extract)")
header(gp, 3, ["GRN", "PO", "Item", "Qty", "Lot", "Posting date", "Posting time", "User"], [13, 11, 13, 8, 12, 12, 11, 9])
GPROW = {}
for r, x in enumerate(X.grns, 4):
    GPROW[x["grn"]] = r
    for j, v in enumerate([x["grn"], x["po"], x["item"], x["qty"], x["lot"] or None, x["day"], x["tm"], x["user"]], 1):
        c = gp.cell(row=r, column=j, value=v)
        if j == 6: c.number_format = DFMT

# ------------------------------------------------------------------ Gatehouse log
gl = wb.create_sheet("Gatehouse log")
title(gl, "Gatehouse vehicle log - Plant 2")
header(gl, 3, ["Date", "Time", "In/Out", "Vehicle", "Haulier", "Document", "Load", "Seal no", "To/From"], [11, 7, 7, 11, 18, 14, 26, 9, 10])
GLROW = {}
for i, x in enumerate(X.gate):
    r = i + 4
    GLROW[x["ref"]] = r
    if i in X.GATE_COMMENTS:
        cm = Comment(X.GATE_COMMENTS[i], "Gatehouse"); cm.width, cm.height = 320, 110
        gl.cell(row=r, column=2).comment = cm
    if i == X.T6_ANCHOR:
        REFS["gl_t6_note"] = f"B{r}"
    for j, v in enumerate([x["day"], x["tm"], x["dir"], x["veh"], x["haul"], x["ref"], x["desc"], x["seal"] or None, x["dest"] or None], 1):
        c = gl.cell(row=r, column=j, value=v)
        if j == 1: c.number_format = DFMT

# ------------------------------------------------------------------ Transfer postings
tp = wb.create_sheet("Transfer postings")
title(tp, "ERP inter-plant transfers posted - Plant 2 to Plant 1 - November 2026")
header(tp, 3, ["Transfer order", "Posting date", "Item", "Qty", "Delivery note", "User"], [14, 12, 13, 7, 14, 9])
TPROW = {}
for r, x in enumerate(X.transfers, 4):
    TPROW[x["to"]] = r
    for j, v in enumerate([x["to"], x["day"], x["item"], x["qty"], x["dn"], x["user"]], 1):
        c = tp.cell(row=r, column=j, value=v)
        if j == 2: c.number_format = DFMT

# ------------------------------------------------------------------ Scrap postings (T13)
sp = wb.create_sheet("Scrap postings")
title(sp, "ERP scrap postings - Plant 2 - November 2026", "Movement type 551 (scrap from unrestricted stock), valued at standard.")
header(sp, 3, ["Document", "Posting date", "Entered", "Item", "Qty", "Reason", "User"], [13, 12, 8, 13, 6, 60, 7])
SPROW = {}
for r, x in enumerate(X.scraps, 4):
    SPROW[x["doc"]] = r
    for j, v in enumerate([x["doc"], x["day"], x["tm"], x["item"], x["qty"], x["reason"], x["user"]], 1):
        c = sp.cell(row=r, column=j, value=v)
        if j == 2: c.number_format = DFMT

# ------------------------------------------------------------------ Plant 1 goods-in
p1 = wb.create_sheet("Plant 1 goods-in")
title(p1, "Plant 1 (Thornbury Road) goods-in log")
header(p1, 3, ["Date", "Time", "From", "Document / trailer", "Item", "Qty"], [11, 7, 20, 14, 13, 7])
P1ROW = {}
for r, x in enumerate(X.p1, 4):
    P1ROW[x["ref"]] = r
    for j, v in enumerate([x["day"], x["tm"], x["frm"], x["ref"], x["item"], x["qty"]], 1):
        c = p1.cell(row=r, column=j, value=v)
        if j == 1: c.number_format = DFMT

# ------------------------------------------------------------------ VMI
vm = wb.create_sheet("VMI")
title(vm, "Kellan Fixings - vendor-managed inventory agreement (extract)")
clauses = [
    ("3.1", "Kellan Fixings Ltd keeps fasteners in the line-side bins VMI-01 to VMI-06 at Plant 2 and replenishes them weekly."),
    ("3.2", "Stock in the VMI bins remains the property of Kellan Fixings until it is withdrawn from the bin by Thornbury."),
    ("3.3", "Thornbury is invoiced monthly for withdrawals, measured from Kellan's bin scans."),
    ("3.4", "Thornbury insures the stock while it is on site and lets Kellan count it at any time."),
    ("5.2", "Kellan sends a stock statement for each bin at each Thornbury month end."),
]
r = 3
for a, b in clauses:
    vm.cell(row=r, column=1, value=a); vm.cell(row=r, column=2, value=b).alignment = Alignment(wrap_text=True); r += 1
r += 1
put(vm, r, 1, "Kellan Fixings stock statement - Thornbury Plant 2 - as at 30-Nov-26 close", font=BOLD); r += 1
header(vm, r, ["Bin", "Kellan item", "Qty"]); r += 1
VMROW = {}
for b, item, q in [("VMI-01", "BF-M8x25", 0), ("VMI-02", "BF-M10x40", 1500), ("VMI-03", "BF-M10x40", 1000),
                   ("VMI-04", "BF-M12x50", 0), ("VMI-05", "OR-25x3", 0), ("VMI-06", "BF-M16x60", 0)]:
    vm.cell(row=r, column=1, value=b); vm.cell(row=r, column=2, value=item); vm.cell(row=r, column=3, value=q)
    VMROW[b] = r; r += 1
vm.cell(row=r, column=1, value="Bins showing 0 were emptied on 27-Nov-26 for the December re-layout.").font = NOTE
vm.column_dimensions["A"].width = 9; vm.column_dimensions["B"].width = 100

# ------------------------------------------------------------------ Works orders + BOM
wo = wb.create_sheet("Works orders")
title(wo, "Assembly works orders - Plant 2", "Components are issued to the line as a kit and relieved from stock by backflush when the order is reported complete.")
header(wo, 4, ["Works order", "Item", "Qty", "Released", "Kitted to line", "Reported complete", "Status"], [12, 10, 6, 11, 13, 16, 10])
WOROW = {}
for r, x in enumerate(X.wos, 5):
    WOROW[x["wo"]] = r
    for j, v in enumerate([x["wo"], x["par"], x["qty"], x["rel"], x["kit"], x["comp"], x["st"]], 1):
        c = wo.cell(row=r, column=j, value=v)
        if j in (4, 5, 6) and v: c.number_format = DFMT
bo = wb.create_sheet("BOM")
title(bo, "Bills of materials - Plant 2 pumps (stock components per pump)")
header(bo, 3, ["Parent", "Component", "Description", "Qty per"], [10, 13, 30, 8])
BOROW = {}
r = 4
for par in sorted(X.BOM):
    for comp, q in X.BOM[par]:
        for j, v in enumerate([par, comp, X.items[comp]["desc"], q], 1):
            bo.cell(row=r, column=j, value=v)
        BOROW[(par, comp)] = r; r += 1

# ------------------------------------------------------------------ Count instructions
ci = wb.create_sheet("Count instructions")
title(ci, "Year-end count instructions - Plant 2 - issued 23-Nov-26")
instr = [
    "1. All goods receipts and despatches stop at 14:00 on 30 November. Late deliveries go in the dock cage until the count is finished.",
    "2. Count every location in your zone, including the dock cage and line-side bins. Do not leave anything out because you think it belongs elsewhere: Finance sorts out ownership afterwards. Loaded trailers standing in the yard are not counted.",
    "2a. Work in progress at the assembly lines, including components kitted to works orders, is counted by Production on WIP sheets and valued in the WIP account. Stores tags cover the stores, racking, finished goods lanes, dock cage and line-side bins only.",
    "3. Write one tag per location per item. Record the item code, lot and quantity in the item's stock unit.",
    "4. Every tag is checked by the second team member before it is hung.",
    "5. Return all used, spoiled and unused tags to the count controller. Spoiled tags are marked VOID.",
    "6. Where the controller orders a recount, the recount quantity on the recount sheet replaces the tag quantity.",
    "7. Receipts and despatches that cross the count are put right through their own postings, so that book and count are on the same basis before any difference is written off.",
    "8. Book-to-physical adjustments are posted per item at standard cost (Standard costs tab). Gains are shown positive, losses negative.",
]
for i, t in enumerate(instr, 3):
    ci.cell(row=i, column=1, value=t).alignment = Alignment(wrap_text=True)
ci.column_dimensions["A"].width = 130

# ------------------------------------------------------------------ Approval policy
ap = wb.create_sheet("Approval policy")
title(ap, "Stock adjustment approval policy (FIN-07, rev 4)")
pol = [("Plant controller", "Signs every book-to-physical adjustment."),
       ("CFO", f"Also signs when the net adjustment is a write-off of more than GBP {X.NET_LIMIT:,}, or when any single item's adjustment is more than GBP {X.ITEM_LIMIT:,} either way."),
       ("Timing", "Year-end adjustments are posted in the November period before the ledger closes on 4 December.")]
for i, (a, b) in enumerate(pol, 3):
    ap.cell(row=i, column=1, value=a).font = BOLD; ap.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True)
ap.column_dimensions["A"].width = 18; ap.column_dimensions["B"].width = 110

# sheet order
order = ["Read me", "Variance report", "Book stock", "Count tags", "Tag control", "Item master", "Bin master", "Standard costs",
         "Goods-in dock log", "GRN postings", "Gatehouse log", "Transfer postings", "Scrap postings", "Plant 1 goods-in", "VMI", "Works orders", "BOM", "Count instructions", "Approval policy"]
wb._sheets = [wb[n] for n in order]
for s in wb.worksheets:
    s.freeze_panes = None
wb.save(OUT + ".tmp")

# ------------------------------------------------------------------ bake cached values
def sheet_paths(z):
    import xml.etree.ElementTree as ET
    W_ = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
    R_ = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
    wbx = ET.fromstring(z.read("xl/workbook.xml")); rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    tgt = {r.get("Id"): r.get("Target") for r in rels}
    out = {}
    for s in wbx.iter(W_ + "sheet"):
        t = tgt[s.get(R_ + "id")].lstrip("/")
        out["xl/" + t if not t.startswith("xl/") else t] = s.get("name")
    return out
def bake(xml, sheet):
    def rep(m):
        ref = m.group(1)
        key = (sheet, ref)
        if key not in CACHE:
            raise SystemExit(f"no cache for {key}")
        v = CACHE[key]
        attrs = re.sub(r'\st="[^"]*"', "", m.group(2))
        if isinstance(v, str):
            return f'<c r="{ref}"{attrs} t="str"><f>{m.group(3)}</f><v>{v}</v></c>'
        return f'<c r="{ref}"{attrs}><f>{m.group(3)}</f><v>{repr(float(v)) if not float(v).is_integer() else int(v)}</v></c>'
    return re.sub(r'<c r="([A-Z]+\d+)"([^>]*)><f>(.*?)</f><v\s*/?>(?:</v>)?</c>', rep, xml)
zin = zipfile.ZipFile(OUT + ".tmp"); paths = sheet_paths(zin)
zout = zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED)
n = 0
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename == "xl/workbook.xml":
        data = re.sub(rb'\s*fullCalcOnLoad="1"', b"", data)
    if item.filename in paths:
        x = data.decode("utf-8"); before = x.count("<f>")
        x = bake(x, paths[item.filename]); n += before
        assert "<v></v>" not in x and "<v/>" not in x
        data = x.encode("utf-8")
    zout.writestr(item, data)
zout.close(); zin.close(); os.remove(OUT + ".tmp")
assert n == len(CACHE), (n, len(CACHE))

REFS.update(
    vr_rows={c: VRROW[c] for c in X.var_items}, vr_net=VR_NET,
    sc_struck={c: STRUCK_ROW[c] for c in X.STRUCK}, sc_live={c: SCROW[c] for c in X.STRUCK},
    ct_rows={str(k): v for k, v in CTROW.items()}, gd_t1=GDROW[X.T1_GRN], gp_t1=GPROW[X.T1_GRN],
    gp_dup=[GPROW[g["grn"]] for g in X.grns if g["lot"] == X.DUP_LOT][0], gp_pv=[GPROW[g["grn"]] for g in X.grns if g["lot"] == X.PV_LOT][0],
    bm_r1403=BMROW["R14-03"], bm_r0712=BMROW["R07-12"], im_gk=IMROW["GK-220"], im_pv4471=IMROW["PV-4471"],
    p1_t6=P1ROW["TH-14 / seal 448812"], p1_t14=P1ROW["TH-11 / seal 446231"], tp_t14=TPROW[X.T14_TO],  gd_t10=GDROW[X.T10_GRN], wo_wip=WOROW[X.WIP_WO], bo_wip={c: BOROW[(X.WIP_PARENT, c)] for c in X.WIP_KIT}, gp_t10=GPROW[X.T10_GRN], vm_rows=VMROW, rc_rows=RC_ROWS, n_cached=len(CACHE),
    bk_rows={c: BKROW[c] for c in X.var_items}, sc_or=SCROW["OR-3150"], sp_t13=SPROW[X.T13_SCR])
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1)
print("wrote", OUT, "formulas", len(CACHE), json.dumps({k: v for k, v in REFS.items() if k != "ct_rows"}))
