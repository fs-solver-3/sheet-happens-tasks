"""Emit workbook.xlsx for the Halloway Foods / Corrin November 2026 gas invoice check.
openpyxl for cells, styles and formulas; then a zip post-pass bakes cached values into formula cells
(the platform's recalculation check compares them). Writes refs.json with every evidence row."""
import os, re, sys, zipfile, shutil, html, json, random, datetime as dt
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
from openpyxl.cell.rich_text import CellRichText, TextBlock
from openpyxl.cell.text import InlineFont
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import design as X

OUT = os.path.join(HERE, "workbook.xlsx")
DF = "dd/mm/yyyy"; DTF = "dd/mm/yyyy hh:mm"; GBP = '#,##0.00'; KWH = "#,##0"; CVF = "0.00"; VOLF = "#,##0.00"
HFONT = Font(name="Calibri", bold=True, color="FFFFFF"); HFILL = PatternFill("solid", fgColor="2F4858")
TFONT = Font(name="Calibri", bold=True, size=13); NOTE = Font(name="Arial", italic=True, size=9, color="595959")
CACHE = {}
rng = random.Random(512)
wb = openpyxl.Workbook(); wb.remove(wb.active)

def header(ws, row, cols, widths=None):
    for j, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=j, value=c); cell.font = HFONT; cell.fill = HFILL
        cell.alignment = Alignment(wrap_text=True, vertical="center")
    if widths:
        for j, w in enumerate(widths, 1): ws.column_dimensions[get_column_letter(j)].width = w

def put(ws, r, c, v, fmt=None, cached=None, font=None):
    cell = ws.cell(row=r, column=c, value=v)
    if fmt: cell.number_format = fmt
    if font: cell.font = font
    if isinstance(v, str) and v.startswith("="): CACHE[(ws.title, cell.coordinate)] = cached
    return cell

def readfmt(dials, mult=1): return '0000"0"' if (dials == "x10" or mult == 10) else "0" * dials
X10 = {X.BY["HF06"]["serial"]}
REFS = {}

# ======================= Read me =======================
rm = wb.create_sheet("Read me")
rm.column_dimensions["A"].width = 24; rm.column_dimensions["B"].width = 100
rm["A1"] = "Halloway Foods Ltd - gas invoice checking pack, November 2026"; rm["A1"].font = Font(bold=True, size=14)
rm["A2"] = "Energy & Facilities  |  prepared for the November 2026 bill run"; rm["A2"].font = NOTE
rows = [
    ("Purpose", "Working pack for checking Corrin Gas Supply's November 2026 invoices for the Halloway sites on the Corrin contract before they are approved for payment."),
    ("Supplier", "Corrin Gas Supply Ltd takes over supply of the contract sites from Pennant Energy from 1 October 2026 (contract HFL-CGS-2026). Halloway's other sites stay with their existing suppliers."),
    ("Billing month", "1 November 2026 to 30 November 2026."),
    ("", ""),
    ("Tabs", ""),
    ("Supply contract", "Corrin contract: site schedule with unit rates and standing charges, and the billing terms."),
    ("Corrin Nov invoices", "Corrin's November 2026 invoices as keyed from the PDFs, with the invoice arithmetic rebuilt in formulas."),
    ("Meter points", "Gas meter point extract for every Halloway site (all suppliers), taken from the industry data portal on 2 December 2026."),
    ("Read history", "All meter reads held for the Corrin contract sites, 2026, as exported from Corrin's customer portal (in the order received)."),
    ("Invoice history", "Gas invoices from January 2026 for the contract sites, Pennant and Corrin, up to the November bill run."),
    ("Daily CV", "Daily calorific values by LDZ, gas days 1 September to 30 November 2026, as published, with monthly averages."),
    ("", ""),
    ("Conventions", "Amounts in GBP, before Climate Change Levy and VAT. Volumes in cubic metres unless a meter says otherwise. Dates dd/mm/yyyy."),
    ("", ""),
    ("Version log", ""),
    ("v1 02/12/2026", "Pack set up; meter point extract and read export pulled."),
    ("v2 03/12/2026", "Corrin November invoices keyed in; Daily CV table updated to 30 November."),
]
for i, (a, b) in enumerate(rows, 4):
    rm.cell(row=i, column=1, value=a).font = Font(bold=bool(a and not a.startswith("v")))
    rm.cell(row=i, column=2, value=b).alignment = Alignment(wrap_text=True, vertical="top")

# ======================= Supply contract =======================
sc = wb.create_sheet("Supply contract")
sc["A1"] = "Gas Supply Agreement HFL-CGS-2026 - Corrin Gas Supply Ltd and Halloway Foods Ltd"; sc["A1"].font = TFONT
sc["A2"] = "Signed 18 August 2026. Supply start 1 October 2026, fixed prices for 24 months."; sc["A2"].font = NOTE
header(sc, 4, ["Site", "Site name", "MPRN", "Unit rate (p/kWh)", "Standing charge (p/day)", "Prices from"], [10, 30, 14, 18, 22, 12])
SCHED = [(s, s["rate"], dt.date(2026, 10, 1), False) for s in X.SITES]
SCHED += [(X.BY[c], X.BY[c]["var_rate"], dt.date(2026, 11, 1), True) for c in ("HF02", "HF03", "HF07")]   # variation 1, withdrawn
SCHED.sort(key=lambda t: (t[0]["code"], t[2]))
SC_ROW, SC_VAR_ROW = {}, {}
STRUCK = Font(name="Calibri", strike=True)
for i, (s, rate, frm, struck) in enumerate(SCHED, 5):
    f = STRUCK if struck else None
    put(sc, i, 1, s["code"], font=f); put(sc, i, 2, s["name"], font=f); put(sc, i, 3, s["mprn"], font=f)
    put(sc, i, 4, float(rate), "0.000", font=f); put(sc, i, 5, float(s["sc"]), "0.00", font=f); put(sc, i, 6, frm, DF, font=f)
    (SC_VAR_ROW if struck else SC_ROW)[s["code"]] = i
TERMS = [
    ("3.1", "Billing period", "Corrin bills each supply point monthly in arrears, for the calendar month, from the meter read at the end of the previous month to the meter read at the end of the month."),
    ("3.2", "Meter reads", "Reads may come from Halloway, an automated meter reading (AMR) service or Corrin's meter readers. Halloway's AMR service also logs its own private sub-meters. Where no read is available for the end of a month, Corrin may estimate one."),
    ("3.3", "Energy", "Energy is calculated under the Gas (Calculation of Thermal Energy) Regulations 1996 as amended: kWh = converted volume x calorific value (MJ/m3) / 3.6, rounded to the nearest whole kWh."),
    ("3.4", "Converted volume", "For a meter connected to a volume conversion system, the converted volume is the volume registered by that system. Otherwise it is the volume registered by the meter, in cubic metres, multiplied by 1.02264. A meter registering in hundreds of cubic feet is converted at 2.83 cubic metres per hundred cubic feet. A meter whose index has a fixed zero on its last drum registers in tens of cubic metres: its volume is the advance on the full index, fixed zero included."),
    ("3.5", "Calorific value", "The average of the daily calorific values published for the LDZ in which the supply point sits, over the gas days in the billing period, to two decimal places."),
    ("3.6", "Standing charge", CellRichText("Charged per day for each day in the billing period. ",
        TextBlock(InlineFont(rFont="Calibri", sz=11, strike=True), "From 1 November 2026 the standing charge for each supply point with an annual quantity above 300,000 kWh rises by 18.00p per day."))),
    ("3.7", "Rounding", "Each charge is rounded to the nearest penny."),
    ("3.8", "Levies and VAT", "Climate Change Levy and VAT are added to each invoice at the rates in force and are not part of the net charge."),
    ("4.1", "Payment", "Invoices are payable within 14 days of the invoice date. Halloway may withhold any amount it disputes in good faith within 28 days."),
    ("4.2", "Adjustments", "Any under- or over-charge found after payment is corrected on the next invoice. Meter reads and meter data keyed in error are corrected to what actually happened before the charge is worked out."),
]
r0 = 5 + len(SCHED) + 2
put(sc, r0 - 1, 1, "Billing terms (Schedule 2)", font=Font(bold=True))
header(sc, r0, ["Clause", "Heading", "Term"]); sc.column_dimensions["C"].width = 14
for i, (c, h, t) in enumerate(TERMS, r0 + 1):
    put(sc, i, 1, c); put(sc, i, 2, h)
    sc.merge_cells(start_row=i, start_column=3, end_row=i, end_column=8)
    cell = put(sc, i, 3, t); cell.alignment = Alignment(wrap_text=True, vertical="top"); sc.row_dimensions[i].height = 45
TERM_ROW = {c: r0 + 1 + i for i, (c, _, _) in enumerate(TERMS)}

# ======================= Daily CV =======================
cvs = wb.create_sheet("Daily CV")
cvs["A1"] = "Daily calorific values (MJ/m3) by LDZ, gas days 1 September - 30 November 2026"; cvs["A1"].font = TFONT
header(cvs, 3, ["Gas day"] + X.LDZS, [12] + [9] * len(X.LDZS))
CV_ROW = {}
for i, d in enumerate(X.CV_DAYS, 4):
    put(cvs, i, 1, d, DF); CV_ROW[d] = i
    for j, z in enumerate(X.LDZS, 2): put(cvs, i, j, X.CV[z][d], CVF)
# monthly average block
put(cvs, 3, 9, "Monthly average", font=Font(bold=True)); cvs.column_dimensions["I"].width = 16
for j, z in enumerate(X.LDZS, 10):
    c = cvs.cell(row=3, column=j, value=z); c.font = HFONT; c.fill = HFILL
CVAVG = {}
for k, (m, a, b) in enumerate([("Sep 2026", dt.date(2026, 9, 1), dt.date(2026, 9, 30)), ("Oct 2026", dt.date(2026, 10, 1), dt.date(2026, 10, 31)),
                               ("Nov 2026", dt.date(2026, 11, 1), dt.date(2026, 11, 30))]):
    r = 4 + k; put(cvs, r, 9, m)
    for j, z in enumerate(X.LDZS, 10):
        col = get_column_letter(2 + X.LDZS.index(z))
        ref = put(cvs, r, j, f"=ROUND(AVERAGE({col}{CV_ROW[a]}:{col}{CV_ROW[b]}),2)", CVF, float(X.cv_avg(z, a, b)))
        CVAVG[(m, z)] = f"'Daily CV'!${get_column_letter(j)}${r}"
NOV_CV_ROW = 6

# ======================= Corrin Nov invoices =======================
inv = wb.create_sheet("Corrin Nov invoices")
inv["A1"] = "Corrin Gas Supply - invoices for November 2026 (keyed from PDF)"; inv["A1"].font = TFONT
inv["A2"] = "Account HFL-0042. Invoice date 02/12/2026. Columns M onward rebuild Corrin's arithmetic; amounts agree to the PDFs. Each invoice's net charge is energy charge plus standing charge."; inv["A2"].font = NOTE
cols = ["Invoice no", "Site", "MPRN", "Meter serial", "LDZ", "Period from", "Period to", "Opening read", "Read type", "Closing read date",
        "Closing read", "Read type", "Units", "Volume (m3)", "Correction factor", "CV (MJ/m3)", "Energy (kWh)", "Unit rate (p/kWh)",
        "Energy charge (£)", "Days", "Standing charge (p/day)", "Standing charge (£)"]
header(inv, 4, cols, [12, 7, 12, 15, 6, 11, 11, 11, 6, 12, 11, 6, 9, 11, 10, 9, 12, 10, 12, 6, 11, 12])
INV_ROW = {}
for i, s in enumerate(X.SITES, 5):
    c = s["code"]; k = X.CORRIN[c]; t = X.TRAP[c]; INV_ROW[c] = i
    put(inv, i, 1, "CGS-%06d" % (318240 + i)); put(inv, i, 2, c); put(inv, i, 3, s["mprn"]); put(inv, i, 4, s["serial"]); put(inv, i, 5, k["ldz"])
    put(inv, i, 6, X.P_FROM, DF); put(inv, i, 7, X.P_TO, DF)
    put(inv, i, 8, k["open"], readfmt(s["dials"], s.get("mult", 1))); put(inv, i, 9, k["otype"])
    put(inv, i, 10, X.CLOSE_DATE, DF)
    put(inv, i, 11, k["close"], readfmt(s["dials"], s.get("mult", 1))); put(inv, i, 12, k["ctype"])
    put(inv, i, 13, f"=MOD(K{i}-H{i},10^{s['dials']})", "#,##0", t["units"])
    put(inv, i, 14, f"=M{i}", VOLF, t["units"])
    put(inv, i, 15, float(X.CF), "0.00000")
    lz = X.LDZS.index(k["ldz"]); cvref = f"'Daily CV'!{get_column_letter(10 + lz)}{NOV_CV_ROW}"
    put(inv, i, 16, f"={cvref}", CVF, float(t["cv"]))
    put(inv, i, 17, f"=ROUND(N{i}*O{i}*P{i}/3.6,0)", KWH, t["kwh"])
    put(inv, i, 18, f"='Supply contract'!D{SC_VAR_ROW.get(c, SC_ROW[c])}", "0.000", float(t["rate"]))
    put(inv, i, 19, f"=ROUND(Q{i}*R{i}/100,2)", GBP, float(t["energy"]))
    put(inv, i, 20, f"=G{i}-F{i}+1", "0", X.DAYS)
    upl = s["aq"] > X.SC_UPLIFT_AQ
    put(inv, i, 21, f"='Supply contract'!E{SC_VAR_ROW.get(c, SC_ROW[c])}" + ("+18" if upl else ""), "0.00", float(s["sc"] + (X.SC_UPLIFT if upl else 0)))
    put(inv, i, 22, f"=ROUND(T{i}*U{i}/100,2)", GBP, float(t["stand"]))
# second meter line on HF06's invoice: the private sub-meter
i = 5 + len(X.SITES); s = X.BY["HF06"]; sb = s["sub"]; INV_ROW["HF06sub"] = i
su = sb["close"] - sb["open"]; cv6 = X.TRAP["HF06"]["cv"]
from decimal import Decimal as Dm
k2 = X.q0(Dm(su) * X.CF * cv6 / Dm("3.6")); e2 = X.q2(k2 * X.TRAP["HF06"]["rate"] / 100)
put(inv, i, 1, inv.cell(row=INV_ROW["HF06"], column=1).value); put(inv, i, 2, "HF06"); put(inv, i, 3, s["mprn"]); put(inv, i, 4, sb["serial"]); put(inv, i, 5, X.CORRIN["HF06"]["ldz"])
put(inv, i, 6, X.P_FROM, DF); put(inv, i, 7, X.P_TO, DF); put(inv, i, 8, sb["open"], "00000"); put(inv, i, 9, "A")
put(inv, i, 10, X.CLOSE_DATE, DF); put(inv, i, 11, sb["close"], "00000"); put(inv, i, 12, "A")
put(inv, i, 13, f"=MOD(K{i}-H{i},10^5)", "#,##0", su); put(inv, i, 14, f"=M{i}", VOLF, su); put(inv, i, 15, float(X.CF), "0.00000")
put(inv, i, 16, f"=P{INV_ROW['HF06']}", CVF, float(cv6)); put(inv, i, 17, f"=ROUND(N{i}*O{i}*P{i}/3.6,0)", KWH, int(k2))
put(inv, i, 18, f"=R{INV_ROW['HF06']}", "0.000", float(X.TRAP["HF06"]["rate"])); put(inv, i, 19, f"=ROUND(Q{i}*R{i}/100,2)", GBP, float(e2))
put(inv, i, 20, 0, "0"); put(inv, i, 21, 0, "0.00"); put(inv, i, 22, f"=ROUND(T{i}*U{i}/100,2)", GBP, 0.0)
# main HF06 line must carry only the main meter's figures
m = INV_ROW["HF06"]; mu = s["close"] - s["open"]
k1 = X.TRAP["HF06"]["kwh"] - int(k2); e1 = X.TRAP["HF06"]["energy"] - e2
CACHE[("Corrin Nov invoices", f"M{m}")] = mu; CACHE[("Corrin Nov invoices", f"N{m}")] = mu
CACHE[("Corrin Nov invoices", f"Q{m}")] = k1; CACHE[("Corrin Nov invoices", f"S{m}")] = float(e1)
tr = 6 + len(X.SITES)
put(inv, tr, 1, "Total", font=Font(bold=True))
put(inv, tr, 17, f"=SUM(Q5:Q{tr-1})", KWH, sum(X.TRAP[s["code"]]["kwh"] for s in X.SITES))  # includes the sub-meter line
put(inv, tr, 19, f"=SUM(S5:S{tr-1})", GBP, float(sum(X.TRAP[s["code"]]["energy"] for s in X.SITES)))
put(inv, tr, 22, f"=SUM(V5:V{tr-1})", GBP, float(sum(X.TRAP[s["code"]]["stand"] for s in X.SITES)))

# ======================= Meter points =======================
mp = wb.create_sheet("Meter points")
mp["A1"] = "Gas meter point extract - Halloway Foods Ltd (all sites)"; mp["A1"].font = TFONT
mp["A2"] = "Source: industry data portal, extracted 02/12/2026 09:14. One row per meter at each supply point."; mp["A2"].font = NOTE
mcols = ["Site", "Site name", "Town", "MPRN", "Supplier", "Supply start", "Exit zone", "Market sector", "AQ (kWh)",
         "Meter serial", "Meter model", "Dials", "Metric/Imperial indicator", "Corrector serial", "Meter fitted", "Read at fit", "Meter removed", "Read at removal", "Status"]
header(mp, 4, mcols, [7, 28, 12, 12, 18, 11, 8, 13, 12, 15, 14, 6, 11, 14, 11, 10, 11, 10, 11])
EXIT = {"NW": "NW2", "WN": "WN1", "WS": "WS1", "WM": "WM3", "NO": "NO1"}
others = []
TOWNS = [("Preston", "NW"), ("Chester", "NW"), ("Leigh", "NW"), ("Wigan", "NW"), ("Bolton", "NW"), ("Mold", "WN"), ("Rhyl", "WN"),
         ("Newport", "WS"), ("Cardiff", "WS"), ("Telford", "WM"), ("Wolverhampton", "WM"), ("Durham", "NO"), ("Sunderland", "NO"),
         ("Lancaster", "NW"), ("Southport", "NW"), ("Crewe", "NW"), ("Stoke", "WM"), ("Shrewsbury", "WM"), ("Bangor", "WN"), ("Swansea", "WS"),
         ("Gateshead", "NO"), ("Blackburn", "NW"), ("Burnley", "NW"), ("Widnes", "NW"), ("Ellesmere Port", "NW"), ("Birkenhead", "NW"),
         ("Hartlepool", "NO"), ("Wrexham", "WN"), ("Barry", "WS"), ("Kidderminster", "WM")]
KINDS = ["Store", "Store", "Store", "Depot", "Bakery", "Kitchen", "Office"]
SUPP = ["Pennant Energy", "Pennant Energy", "Arden Gas", "Arden Gas", "Velta Business Gas"]
for n, (town, z) in enumerate(TOWNS, 9):
    kind = KINDS[n % len(KINDS)]
    big = kind == "Bakery" and n % 2 == 0
    imp = "I" if n in (11, 23, 31) else "M"
    corr = ("VC-%02d-%05d" % (rng.randint(20, 34), rng.randint(10000, 99999))) if (big or n in (19, 33)) else ""
    aq = rng.randint(900000, 6000000) if corr else rng.randint(60000, 420000)
    status = "Disconnected" if n in (14, 29) else "Live"
    others.append(dict(code="HF%02d" % n, name="%s %s" % (town, kind), town=town, mprn=str(2140000000 + rng.randint(1000000, 29999999)),
                       supplier=SUPP[n % len(SUPP)], start=dt.date(rng.choice([2021, 2022, 2023, 2024, 2025]), rng.choice([1, 4, 10]), 1), ldz=z,
                       aq=aq, serial=("RM%03d-%07d" % (rng.choice([40, 65, 100]), rng.randint(100000, 9999999))) if corr else
                       ("G%d%s%07d" % (rng.choice([4, 6, 10, 16]), rng.choice("ABCDEFGHJKLMN"), rng.randint(1000000, 9999999))),
                       model=("G%d rotary" % rng.choice([40, 65, 100])) if corr else rng.choice(["U6 diaphragm", "U16 diaphragm", "G4 diaphragm", "U25 diaphragm"]),
                       dials=7 if corr else rng.choice([4, 5, 5, 5]), imp=imp, corr=corr,
                       fitted=dt.date(rng.randint(2006, 2022), rng.randint(1, 12), rng.randint(1, 28)), removed=None, status=status))
mrows = []
for s in X.SITES:
    fitted = dt.date(2012 + (int(s["mprn"][-2:]) % 10), 1 + int(s["mprn"][-3]) % 12, 3 + int(s["mprn"][-1]))
    base = dict(code=s["code"], name=s["name"], town=s["town"], mprn=s["mprn"], supplier="Corrin Gas Supply", start=X.COS_SHOWN if s["code"] == "HF08" else dt.date(2026, 10, 1),
                ldz=s["ldz"], aq=s.get("aq_shown", s["aq"]), serial=s["serial"], model=s["model"], dials=s["dials"], imp=s["imp"], corr=s["corr"],
                fitted=dt.date(1998, 6, 17) if s["code"] == "HF01" else fitted, removed=None, status="Live")
    if s["code"] == "HF05":
        mrows.append(dict(base, removed=X.EXCH_SHOWN, rem_read=s["removal"], status="Removed"))
        mrows.append(dict(base, serial=s["new_serial"], fitted=X.EXCH_SHOWN, fit_read=s["install"], model="U16 diaphragm"))
    else:
        mrows.append(base)
allrows = mrows + others
FITR = {d["serial"]: rng.randint(0, 40) for d in allrows}
allrows.sort(key=lambda d: (d["code"], d["fitted"]))
MP_ROW = {}
for i, d in enumerate(allrows, 5):
    MP_ROW.setdefault(d["code"], []).append(i)
    vals = [d["code"], d["name"], d["town"], d["mprn"], d["supplier"], d["start"], EXIT[d["ldz"]], "Non-domestic", d["aq"], d["serial"], d["model"],
            d["dials"], d["imp"], d["corr"], d["fitted"], d.get("fit_read", FITR[d["serial"]]), d["removed"], d.get("rem_read"), d["status"]]
    for j, v in enumerate(vals, 1):
        fmt = DF if isinstance(v, dt.date) else ("#,##0" if j == 9 else None)
        if j in (16, 18) and v is not None: fmt = readfmt("x10" if d["serial"] in X10 else d["dials"])
        if v is not None: put(mp, i, j, v, fmt)

# ======================= Read history =======================
rh = wb.create_sheet("Read history")
rh["A1"] = "Meter reads - Corrin customer portal export, account HFL-0042 (and readings migrated from Pennant)"; rh["A1"].font = TFONT
rh["A2"] = "Exported 03/12/2026 08:02, in the order the reads were received."; rh["A2"].font = NOTE
header(rh, 4, ["Received", "Site", "MPRN", "Device serial", "Read date", "Reading", "Read type", "Source", "Reason", "Validation"],
       [16, 7, 12, 15, 11, 11, 9, 9, 18, 30])
reads = []
SRC = {"HF01": "MR", "HF02": "CUST", "HF03": "CUST", "HF04": "AMR", "HF05": "CUST", "HF06": "CUST", "HF07": "MR", "HF08": "CUST"}
for s in X.SITES:
    c = s["code"]; dev = s["corr"] or s["serial"]
    for d, v in X.HIST[c]:
        lag = 0 if SRC[c] == "AMR" else rng.randint(1, 4)
        when = dt.datetime.combine(d + dt.timedelta(days=lag), dt.time(rng.randint(6, 19), rng.randint(0, 59)))
        reason = "Change of supplier" if (d == dt.date(2026, 9, 30) and c != "HF08") else "Routine"
        if c == "HF03" and d == X.OPEN_DATE:
            continue
        reads.append([when, c, s["mprn"], dev, d, v, "A", SRC[c], reason, "Passed", s["dials"]])
    # November
    if c == "HF06":
        sb = s["sub"]
        reads.append([dt.datetime(2026, 10, 31, 23, 30), c, s["mprn"], sb["serial"], X.OPEN_DATE, sb["open"], "A", "AMR", "Routine", "Passed", 5])
        reads.append([dt.datetime(2026, 11, 30, 23, 30), c, s["mprn"], sb["serial"], X.CLOSE_DATE, sb["close"], "A", "AMR", "Routine", "Passed", 5])
    if c == "HF02":
        reads.append([dt.datetime(2026, 12, 1, 7, 41), c, s["mprn"], dev, X.CLOSE_DATE, s["close"], "A", "CUST", "Routine", "Failed - lower than previous read", 4])
        reads.append([dt.datetime(2026, 12, 2, 2, 15), c, s["mprn"], dev, X.CLOSE_DATE, X.CORRIN[c]["close"], "E", "EST", "Routine", "Passed", 4])
    elif c == "HF08":
        reads.append([dt.datetime(2026, 11, 10, 8, 47), c, s["mprn"], dev, s["cos"], s["cos_read"], "A", "CUST", "Change of supplier", "Passed", 5])
        reads.append([dt.datetime(2026, 12, 1, 9, 26), c, s["mprn"], dev, X.CLOSE_DATE, s["close"], "A", "CUST", "Routine", "Passed", 5])
    elif c == "HF05":
        reads.append([dt.datetime(2026, 12, 1, 18, 4), c, s["mprn"], s["new_serial"], X.CLOSE_DATE, s["close"], "A", "CUST", "Routine", "Failed - serial not registered to MPRN", 5])
        reads.append([dt.datetime(2026, 12, 2, 2, 15), c, s["mprn"], s["serial"], X.CLOSE_DATE, X.CORRIN[c]["close"], "E", "EST", "Routine", "Passed", 5])
    else:
        when = dt.datetime(2026, 11, 30, 23, 30) if SRC[c] == "AMR" else dt.datetime(2026, 12, 1 + rng.randint(0, 1), rng.randint(7, 18), rng.randint(0, 59))
        reads.append([when, c, s["mprn"], dev, X.CLOSE_DATE, s["close"], "A", SRC[c], "Routine", "Passed", s["dials"]])
s3 = X.BY["HF03"]
reads.append([dt.datetime(2026, 11, 1, 3, 10), "HF03", s3["mprn"], s3["serial"], X.OPEN_DATE, X.HF03_OCT_EST, "E", "EST", "Routine", "Passed", 5])
reads.append([dt.datetime(2026, 11, 6, 9, 52), "HF03", s3["mprn"], s3["serial"], X.OPEN_DATE, s3["open"], "A", "CUST", "Routine", "Passed", 5])
for r in reads:
    if r[3] in X10: r[10] = "x10"
reads.sort(key=lambda r: r[0])
RH_ROW = {}
for i, r in enumerate(reads, 5):
    RH_ROW[(r[1], r[4].isoformat(), r[6], r[8])] = i
    for j, v in enumerate(r[:10], 1):
        fmt = DTF if j == 1 else DF if j == 5 else readfmt(r[10]) if j == 6 else None
        put(rh, i, j, v, fmt)

# ======================= Invoice history =======================
ih = wb.create_sheet("Invoice history")
ih["A1"] = "Gas invoices 2026 to date, Corrin contract sites"; ih["A1"].font = TFONT
header(ih, 3, ["Supplier", "Invoice no", "Site", "MPRN", "Period from", "Period to", "Opening read", "Read type", "Closing read", "Read type",
               "Units", "Volume (m3)", "Correction factor", "CV (MJ/m3)", "Energy (kWh)", "Net charge (£)"],
       [18, 12, 7, 12, 11, 11, 11, 6, 11, 6, 9, 12, 10, 9, 12, 12])
hist = X.hist_invoices(); hist.sort(key=lambda h: (h["pto"], h["site"]))
IH_ROW = {}
for i, h in enumerate(hist, 4):
    IH_ROW[(h["site"], h["pto"].isoformat())] = i
    num = ("PEN-%07d" % (4402100 + i * 7)) if h["supplier"].startswith("Pennant") else ("CGS-%06d" % (317990 + i))
    dials = "x10" if X.BY[h["site"]].get("mult") else X.BY[h["site"]]["dials"]
    vals = [h["supplier"], num, h["site"], h["mprn"], h["pfrom"], h["pto"], h["oread"], h["otype"], h["cread"], h["ctype"], h["units"],
            float(h["vol"]), float(h["cf"]) if h["cf"] else None, float(h["cv"]), h["kwh"], float(h["net"])]
    fm = [None, None, None, None, DF, DF, readfmt(dials), None, readfmt(dials), None, "#,##0", VOLF, "0.00000", CVF, KWH, GBP]
    for j, (v, f) in enumerate(zip(vals, fm), 1):
        if v is not None: put(ih, i, j, v, f)

wb.save(OUT)

# ======================= post-pass: bake cached values =======================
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
        attrs = re.sub(r' t="[^"]*"', "", attrs)
        if isinstance(v, str): return f'<c{attrs} t="str"><f>{f}</f><v>{html.escape(v)}</v></c>'
        return f'<c{attrs}><f>{f}</f><v>{repr(float(v))}</v></c>'
    return re.sub(r'<c((?: [a-z]+="[^"]*")*? r="([A-Z]+\d+)"((?: [a-z]+="[^"]*")*))><f>(.*?)</f>(?:<v\s*/>|<v></v>|<v>[^<]*</v>)?</c>', rep, xml)

tmp = OUT + ".tmp"
with zipfile.ZipFile(OUT) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    rev = {v: k for k, v in sheet_paths(zin).items()}
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename in rev: data = bake(data.decode(), rev[item.filename]).encode()
        if item.filename == "xl/workbook.xml": data = data.decode().replace(' fullCalcOnLoad="1"', '').encode()
        zout.writestr(item, data)
shutil.move(tmp, OUT)

REFS = dict(sc_row=SC_ROW, sc_var_row=SC_VAR_ROW, term_row=TERM_ROW, inv_row=INV_ROW, mp_row=MP_ROW, rh_row={"|".join(k): v for k, v in RH_ROW.items()},
            ih_row={"|".join(k): v for k, v in IH_ROW.items()}, nov_cv_row=NOV_CV_ROW, cv_row={k.isoformat(): v for k, v in CV_ROW.items()},
            n_cached=len(CACHE), n_meter_rows=len(allrows), n_reads=len(reads), n_hist=len(hist))
json.dump(REFS, open(os.path.join(HERE, "refs.json"), "w"), indent=1, default=str)
print("wrote", OUT, "cached formulas:", len(CACHE), "meter rows", len(allrows), "reads", len(reads), "hist", len(hist))
