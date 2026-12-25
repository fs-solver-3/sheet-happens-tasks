import design as X
from writer3 import write_xlsx
import os, datetime, random
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")
GBPFMT = '#,##0.00'
EURFMT = '"€"#,##0.00'
def fd(d): return d.strftime("%d %b %Y")
def mon(d): return d.strftime("%b %Y")

cover = [
    ["Fellgate Wind Farm — FY26 DSCR certificate working", ""], ["", ""],
    ["Project", "Fellgate Wind Farm Ltd (14 x 3.2 MW)"], ["Facility", "Senior debt, Tranche A"],
    ["Period", "Year to 31 December 2026"], ["Prepared by", "Project finance team"],
    ["Status", "Draft — check before certifying"],
    ["Contents", "Terms; Tariff; Meter log; Operating costs ledger; Output charges; Operating costs summary; Remittances; Debt service; Notes; FY25 certificate."],
]
terms = [
    ["Facility and PPA terms", "", ""], ["", "", ""],
    ["Item", "Definition", "Clause"],
    ["Metering", "Export is metered at the Fellgate 33 kV connection point and settled by settlement day under the Balancing and Settlement Code.", "PPA 3.2"],
    ["PPA strike price", "Metered export is sold to the offtaker at the PPA strike price per MWh for the month of generation.", "PPA 4.1"],
    ["Strike price reset", "From 1 July each year the strike price is the indexed price determined by the calculation agent under Schedule 3.", "PPA 4.2"],
    [{"v": "Reset cap", "strike": True}, {"v": "A reset may not take the strike price more than 3% above the price it replaces.", "strike": True}, {"v": "PPA 4.3", "strike": True}],
    ["Output charges", "The variable availability fee (GBP 1.60) and the community benefit contribution (GBP 1.90) are payable per MWh of metered export.", "Project contracts"],
    ["CFADS", "Cash flow available for debt service = total revenue for the year less operating costs for the year, excluding non-cash items.", "Facility 9.1"],
    ["DSCR", "DSCR = CFADS / total debt service for the year.", "Facility 9.2"],
    ["DSCR covenant", "DSCR must be at least 1.20x.", "Facility 26.1(a)"],
    ["Distribution lock-up", "Distributions are locked up if DSCR is below 1.15x.", "Facility 26.1(b)"],
    ["Debt service", "Total debt service for a year is the principal and interest falling due under the Facility in that year.", "Facility 1.1"],
    ["Interest payment dates", "Interest is payable half-yearly in arrear on 30 June and 31 December.", "Facility 8.1"],
]

tariff = [["PPA price schedule — offtake by Northern Energy Supply Ltd (set up 16 March 2026)", ""], ["", ""],
          ["Month", "Strike price (GBP/MWh)"]]
for m in range(1, 13):
    d = datetime.date(X.YEAR, m, 1)
    tariff.append([mon(d), X.PRICE_H1 if m <= 6 else X.PRICE_H2_TABLE])
TAR_FIRST, TAR_LAST = 4, 15
index = [["PPA Schedule 3 index (published monthly)", ""], ["", ""], ["Month", "Index"]]
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if (y, m) > (2026, 11): continue
        index.append([mon(datetime.date(y, m, 1)), X.IDX[(y, m)]])
IDX_LAST = len(index)
IDXROW = {k: i + 1 for i, row in enumerate(index) for k in [row[0]]}

_m = random.Random(9917)
meter = [["Settlement day", "Month", "Generation (MWh)", "Revenue (GBP)", "Availability (%)", "Avg wind speed (m/s)", "Turbines online (of 14)", "Average export (MW)"]]
for i, (d, g, m) in enumerate(zip(X.days, X.gen24, X.mw)):
    r = i + 2
    avail = round(min(100.0, _m.uniform(93.0, 100.0)), 1); online = 14 if avail >= 97.5 else (13 if avail >= 94.5 else 12)
    ws = round(3.2 + g / 58 + _m.uniform(-0.6, 0.6), 1)
    meter.append([fd(d), mon(d), {"f": f"H{r}*24", "v": g, "fmt": "0.00"},
                  {"f": f"C{r}*VLOOKUP(B{r},Tariff!$A${TAR_FIRST}:$B${TAR_LAST},2,FALSE)", "v": g * X.price(d.month, False), "fmt": GBPFMT},
                  avail, ws, online, {"v": m, "fmt": "0.00"}])
LAST = len(meter)
meter.append(["Total revenue", "", "", {"f": f"SUM(D2:D{LAST})", "v": sum(g * X.price(d.month, False) for d, g in zip(X.days, X.gen24)), "fmt": GBPFMT}, "", "", "", ""])

led = [["Date", "Type", "Ref", "Supplier / payee", "Description", "Category", "Amount"]]
_f = random.Random(4471)
GBP_FMTS = ['#,##0.00', '#,##0.00', '"£"#,##0.00', '0.00', '#,##0.00;[Red]-#,##0.00', '"£"#,##0.00;[Red]-"£"#,##0.00']
for d, ref, sup, desc, cat, amt, eur in X.L:
    led.append([fd(d), "JNL" if ref.startswith("JNL") else "INV", ref, sup, desc, cat, {"v": amt, "fmt": EURFMT if eur else GBPFMT}])
LN = len(led)

_g24 = round(sum(X.gen24), 2)
outch = [["Output-linked charges for the year", "", "", "", ""], ["", "", "", "", ""], ["Charge", "Payee", "Category", "GBP per MWh", "Charge (GBP)"]]
for i, (nm, pay, c, rt) in enumerate(X.OUTPUT):
    outch.append([nm, pay, c, rt, {"f": f"D{i+4}*SUM('Meter log'!C2:C{LAST})", "v": _g24 * rt, "fmt": GBPFMT}])
summ = [["Category", "Total (GBP)"]]
for i, c in enumerate(X.CATS):
    raw = sum(r[5] for r in X.L if r[4] == c) + sum(_g24 * o[3] for o in X.OUTPUT if o[2] == c)
    summ.append([c, {"f": f"SUMIF('Operating costs ledger'!F2:F{LN},\"{c}\",'Operating costs ledger'!G2:G{LN})+SUMIF('Output charges'!C4:C5,\"{c}\",'Output charges'!E4:E5)", "v": raw, "fmt": GBPFMT}])
summ.append(["Total operating costs", {"f": f"SUM(B2:B{len(X.CATS)+1})", "v": sum(r[5] for r in X.L) + sum(_g24 * o[3] for o in X.OUTPUT), "fmt": GBPFMT}])

# remittances: payments matched to ledger invoice refs (Q3 DUoS paid once, at the invoice total)
def inv_total(ref): return round(sum(r[5] for r in X.L if r[1] == ref), 2)
def refs(sup, cat=None):
    seen = []
    for r in X.L:
        if r[2] == sup and (cat is None or r[4] == cat) and not r[6] and not r[1].startswith("JNL") and r[1] not in seen: seen.append(r[1])
    return seen
rem_rows = []
for q in (1, 2, 3, 4):
    ref, d, parts = X.NPG[q]
    rem_rows.append((d + datetime.timedelta(days=30), "Northern Powergrid", [ref]))
fe = refs("Fellgate Estates"); rem_rows += [(datetime.date(2026, 1, 15), "Fellgate Estates", fe[:1]), (datetime.date(2026, 7, 15), "Fellgate Estates", fe[2:3])]
mr = refs("Marsh Ltd"); rem_rows.append((datetime.date(2026, 11, 30), "Marsh Ltd", mr[:2]))
k2 = refs("K2 Management Ltd"); rem_rows += [(datetime.date(2026, 4, 2), "K2 Management Ltd", k2[0:3]), (datetime.date(2026, 10, 2), "K2 Management Ltd", k2[6:9])]
sg = refs("Siemens Gamesa Renewable Energy Ltd"); rem_rows.append((datetime.date(2026, 3, 31), "Siemens Gamesa Renewable Energy Ltd", sg[0:2]))
cs = refs("Clyde Spares"); rem_rows.append((datetime.date(2026, 6, 30), "Clyde Spares", cs[3:7]))
STMT_REFS = {r[1] for r in X.OUT}
rem_rows = [r for r in rem_rows if not (r[1] == "Clyde Spares" and r[0] == datetime.date(2026, 6, 30))]
_q = random.Random(1907)
_paid = {x for r in rem_rows for x in r[2]}
_bysup = {}
for r in X.L:
    if r[6] or r[1].startswith("JNL") or not r[2] or r[1] in _paid or r[2] in ("Northern Powergrid", "Fellgate Estates", "Lloyds Bank plc"): continue
    _bysup.setdefault((r[2], (r[0].month - 1) // 2), []).append(r)
for (sup, p), rows_ in sorted(_bysup.items()):
    ids = []
    for r in rows_:
        if r[1] not in ids: ids.append(r[1])
    if len(ids) < 2 or _q.random() > 0.55: continue
    ids = ids[:_q.randint(2, 4)]
    last = max(r[0] for r in X.L if r[1] in ids)
    rem_rows.append((last + datetime.timedelta(days=_q.randint(18, 32)), sup, ids))
rem_rows.sort(key=lambda x: x[0])
rem = [["Remittance advices sent (BACS)", "", "", "", ""], ["", "", "", "", ""],
       ["Payment date", "Payee", "Payment ref", "Invoices paid", "Amount (GBP)"]]
for i, (d, payee, rs) in enumerate(rem_rows):
    rem.append([fd(d), payee, f"BACS-{26110 + 7 * i}", ", ".join(rs), {"v": round(sum(inv_total(r) for r in rs), 2), "fmt": GBPFMT}])
receipts = [
    (datetime.date(2026, 2, 6), "Lloyds Bank plc", "DSRA interest Q4 2025", "", 2984.17),
    (datetime.date(2026, 4, 21), "HMRC", "VAT repayment 01/26", "", 38410.55),
    (datetime.date(2026, 5, 7), "Lloyds Bank plc", "DSRA interest Q1 2026", "", 3102.40),
    (datetime.date(2026, 7, 22), "HMRC", "VAT repayment 04/26", "", 41226.80),
    (datetime.date(2026, 8, 6), "Lloyds Bank plc", "DSRA interest Q2 2026", "", 3215.88),
    (datetime.date(2026, 10, 21), "HMRC", "VAT repayment 07/26", "", 39874.12),
    (datetime.date(2026, 11, 5), "Lloyds Bank plc", "DSRA interest Q3 2026", "", 3301.06),
]
rem += [["", "", "", "", ""], ["Receipts", "", "", "", ""], ["Receipt date", "From", "Detail", "Invoice ref", "Amount (GBP)"]]
for d, frm, det, iref, amt in receipts:
    rem.append([fd(d), frm, det, iref, {"v": amt, "fmt": GBPFMT}])

debt = [["Facility agent — payments received under the Facility, 1 January to 31 December 2026 (statement of 2 January 2027)", "", "", ""], ["", "", "", ""],
        ["Value date", "Payment", "GBP", "Agent ref"],
        ["02 Jan 2026", "Interest", {"v": X.INT_PRIOR, "fmt": GBPFMT}, "FA/TA/0412"],
        ["30 Jun 2026", "Interest", {"v": X.INTEREST[0], "fmt": GBPFMT}, "FA/TA/0436"],
        ["30 Jun 2026", "Principal repayment", {"v": X.PRINCIPAL[0], "fmt": GBPFMT}, "FA/TA/0437"],
        ["31 Dec 2026", "Interest", {"v": X.INTEREST[1], "fmt": GBPFMT}, "FA/TA/0461"],
        ["31 Dec 2026", "Principal repayment", {"v": X.PRINCIPAL[1], "fmt": GBPFMT}, "FA/TA/0462"],
        ["Total received", "", {"f": "SUM(C4:C8)", "v": round(X.DS + X.INT_PRIOR, 2), "fmt": GBPFMT}, ""]]
notes = [["Notes", ""], ["", ""],
         ["From", "Asset manager, Fellgate Wind Farm"], ["To", "Project finance team"], ["Sent", "12 January 2027"],
         ["Subject", "FY26 compliance certificate — data pack"],
         ["Message", "Hi both — pack for the FY26 certificate attached. The meter log has the average export for each settlement day, with the availability and wind columns the technical adviser asked for. Output charges are worked out on their own tab and are not on the ledger. The cost ledger is the FY26 cost listing from the Sage nominal ledger, run on 9 January once the December invoices were in, and the remittances tab is the BACS advices we sent plus receipts. Debt service is the agent's statement of 2 January. The technical adviser would like the certificate by 31 January. Thanks, Jo"]]
prior = [["FY25 compliance certificate (as submitted 28 January 2026)", "GBP"], ["", ""],
         ["Total generation (MWh)", 104380], ["Total revenue", 5323380], ["Total operating costs", 2391460], ["CFADS", {"f": "B4-B5", "v": 2931920}],
         ["Interest", 712300], ["Principal", 1650000], ["Total debt service", {"f": "B7+B8", "v": 2362300}],
         ["DSCR", {"f": "B6/B9", "v": 2931920 / 2362300, "fmt": '0.00"x"'}],
         ["DSCR covenant", "pass"], ["Distribution lock-up", "no"], ["Signed", "Finance Director, Fellgate Wind Farm Ltd"]]
sheets = [{"name": n, "rows": r} for n, r in [
    ("Cover", cover), ("Terms", terms), ("Tariff", tariff), ("Meter log", meter), ("Operating costs ledger", led),
    ("Output charges", outch), ("Operating costs summary", summ), ("Remittances", rem), ("Debt service", debt), ("Notes", notes), ("FY25 certificate", prior)]]
_c = random.Random(6021)
ROUTINE = ["JT {d}: approved, within budget line", "MR {d}: PO {po} matched to GRN {g}", "JT {d}: coded per asset manager email",
           "MR {d}: paid in BACS run {b}", "JT {d}: price query with supplier resolved, invoice correct",
           "JT {d}: approved over GBP 5k limit (FD sign-off on file)", "MR {d}: matched to delivery note {g}",
           "JT {d}: recurring charge, no PO needed", "MR {d}: approved by phone, signed copy on file",
           "JT {d}: credit terms 30 days agreed", "MR {d}: duplicate check done - not a duplicate"]
def _fmt(t): return t.format(d=f"{_c.randint(1,28):02d}/{_c.randint(1,12):02d}", po=f"22-{_c.randint(100,999)}", g=_c.randint(6000,6999), b=_c.randint(3,24))
cands = [i + 2 for i, r in enumerate(X.L) if not r[6] and not X.is_noncash(r) and not r[1].startswith("JNL") and r[1] not in STMT_REFS]
crow = _c.sample(cands, 57)
comments = [(f"G{r}", _fmt(_c.choice(ROUTINE))) for r in crow[:54]]
comments.sort(key=lambda c: int(c[0][1:]))
for sh in sheets:
    if sh["name"] == "Operating costs ledger": sh["comments"] = comments
    if sh["name"] == "Terms": sh["widths"] = {1: 20, 2: 175, 3: 16}
    if sh["name"] == "Tariff": sh["image"] = {"png": os.path.join(os.path.dirname(os.path.abspath(__file__)), "notice.png"), "col": 3, "row": 1, "cx": 560 * 12700, "cy": 400 * 12700}
write_xlsx(OUT, sheets)
EURROWS = [i + 2 for i, r in enumerate(X.L) if r[6]]
NCROWS = [X.L.index(x) + 2 for x in X.NONCASH]
if __name__ == "__main__":
    print("wrote", OUT, os.path.getsize(OUT), "bytes | non-cash rows G", NCROWS, "| comments", len(comments), "| euro rows", EURROWS, 
          "| tariff H2 cells B10:B15")
