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
    ["Contents", "Terms; Tariff; Meter statements; Correction notes; Revenue; Operating costs ledger; Output charges; Operating costs summary; Remittances; Debt service; Notes; FY25 certificate."],
]
terms = [
    ["Facility and PPA terms", "", ""], ["", "", ""],
    ["Item", "Definition", "Clause"],
    ["Metered export", "Metered export for a month is the figure on the meter operator's latest statement for that month.", "PPA 3.2"],
    ["Strike price", "Metered export is sold at the strike price for the month of generation, plus the shape adjustment in force for the quarter.", "PPA 4.1"],
    ["Shape adjustment", "Where no shape adjustment is in force for a quarter, the strike price applies on its own.", "PPA 4.4"],
    ["Availability fee", "The variable availability fee of GBP 1.60 is payable per MWh of metered export.", "SGRE contract 7"],
    ["CFADS", "Cash flow available for debt service = total revenue for the year less operating costs for the year, excluding non-cash items.", "Facility 9.1"],
    ["DSCR", "DSCR = CFADS / total debt service for the year.", "Facility 9.2"],
    ["DSCR covenant", "DSCR must be at least 1.20x.", "Facility 26.1(a)"],
    ["Distribution lock-up", "Distributions are locked up if DSCR is below 1.15x.", "Facility 26.1(b)"],
    ["Debt service", "Total debt service for a year is the principal and interest falling due under the Facility in that year.", "Facility 1.1"],
    ["Interest payment dates", "Interest is payable half-yearly in arrear on 30 June and 31 December.", "Facility 8.1"],
]

tariff = [["PPA price schedule — offtake by Northern Energy Supply Ltd", "", "", "", ""], ["", "", "", "", ""],
          ["Month", "Strike price (GBP/MWh)", "", "Quarter", "Shape adjustment (GBP/MWh)"]]
_sh = {4: ("Q1", .85), 5: ("Q2", -.40), 6: ("Q3", -.55), 7: ("Q4", -1.10)}
for m in range(1, 13):
    d = datetime.date(X.YEAR, m, 1); row = [mon(d), X.PRICE_H1 if m <= 6 else X.PRICE_H2, "", "", ""]
    if m + 3 in _sh:
        q, v = _sh[m + 3]
        row[3:] = [{"v": q, "strike": True}, {"v": v, "strike": True}] if q == "Q4" else [q, v]
    tariff.append(row)
TAR_FIRST, TAR_LAST = 4, 15
index = [["PPA Schedule 3 index (published monthly)", ""], ["", ""], ["Month", "Index"]]
for y in (2024, 2025, 2026):
    for m in range(1, 13):
        if (y, m) > (2026, 11): continue
        index.append([mon(datetime.date(y, m, 1)), X.IDX[(y, m)]])
IDX_LAST = len(index)
IDXROW = {k: i + 1 for i, row in enumerate(index) for k in [row[0]]}

_m = random.Random(9917)
def D(y, m, d): return datetime.date(y, m, d)
def nextm(m, d): return D(X.YEAR, m + 1, d) if m < 12 else D(X.YEAR + 1, 1, d)
NOTE = {}   # month -> (note no, raised)
st = []     # (statement no, month, issued, MWh, remarks)
no = 4011
first = {}
for m in range(1, 13):
    no += _m.randint(1, 3); w = X.REISSUE.get(m, X.MISDATED.get(m, X.true_m[m]))
    first[m] = (f"MS-{no}", nextm(m, 4 + _m.randint(0, 3))); st.append([first[m][0], m, first[m][1], w, "Routine monthly statement"])
    if m in X.REISSUE or m in X.MISDATED: no += 4
NOTEROWS = [("CN-311", 2, 9, "CT ratio correction, feeder 1"), ("CN-316", 5, 11, "Data gap 17-19 May filled from check meter"), ("CN-324", 8, 10, "Feeder 2 reading transposed"), ("CN-331", 11, 14, "CT ratio correction, feeder 2")]
CN = {m: (c, nextm(m, d), tx) for c, m, d, tx in NOTEROWS}
for m in sorted(CN):
    c, raised, tx = CN[m]; sup = first[m][0]; num = int(sup[3:]) + 2
    if m in X.REISSUE: issued = raised + datetime.timedelta(days=5)
    else: issued = first[m][1] - datetime.timedelta(days=2)        # misdated
    st.append([f"MS-{num}", m, issued, X.true_m[m], f"Replaces {sup}; correction note {c}"])
st.sort(key=lambda r: (r[1], r[0]))
msh = [["Statement", "Month", "Issued", "Metered export (MWh)", "Remarks"]]
for n, m, i_, w, rk in st: msh.append([n, mon(D(X.YEAR, m, 1)), fd(i_), w, rk])
cnote = [["Correction notes raised by the meter operator", "", "", ""], ["", "", "", ""], ["Note", "Raised", "Month", "Reason"]]
for m in sorted(CN): cnote.append([CN[m][0], fd(CN[m][1]), mon(D(X.YEAR, m, 1)), CN[m][2]])
def row_for(m, w): return next(i for i, r in enumerate(msh) if i and r[1] == mon(D(X.YEAR, m, 1)) and r[3] == w) + 1
litrow = {m: row_for(m, X.lit_m[m]) for m in range(1, 13)}
truerow = {m: row_for(m, X.true_m[m]) for m in range(1, 13)}
SHROW = {1: 4, 2: 5, 3: 6, 4: 7}
meter = [["Month", "Metered export (MWh)", "Quarter", "Price (GBP/MWh)", "Revenue (GBP)"]]
for m in range(1, 13):
    r = m + 1; q = (m - 1) // 3 + 1; p = X.month_price(m, False)
    meter.append([mon(D(X.YEAR, m, 1)), {"f": f"'Meter statements'!D{litrow[m]}", "v": X.lit_m[m]}, f"Q{q}",
                  {"f": f"VLOOKUP(A{r},Tariff!$A$4:$B$15,2,FALSE)+VLOOKUP(C{r},Tariff!$D$4:$E$7,2,FALSE)", "v": p, "fmt": "0.00"},
                  {"f": f"B{r}*D{r}", "v": X.lit_m[m] * p, "fmt": GBPFMT}])
LAST = 13
meter.append(["Total", {"f": "SUM(B2:B13)", "v": sum(X.lit_m.values())}, "", "", {"f": "SUM(E2:E13)", "v": sum(X.lit_m[m] * X.month_price(m, False) for m in range(1, 13)), "fmt": GBPFMT}])
LAST = len(meter) - 1

led = [["Date", "Type", "Ref", "Supplier / payee", "Description", "Category", "Amount"]]
_f = random.Random(4471)
GBP_FMTS = ['#,##0.00', '#,##0.00', '"£"#,##0.00', '0.00', '#,##0.00;[Red]-#,##0.00', '"£"#,##0.00;[Red]-"£"#,##0.00']
for d, ref, sup, desc, cat, amt, eur in X.L:
    led.append([fd(d), "JNL" if ref.startswith("JNL") else "INV", ref, sup, desc, cat, {"v": amt, "fmt": EURFMT if eur else GBPFMT}])
LN = len(led)

_g24 = sum(X.lit_m.values())
outch = [["Output-linked charges for the year", "", "", "", ""], ["", "", "", "", ""], ["Charge", "Payee", "Category", "GBP per MWh", "Charge (GBP)"]]
for i, (nm, pay, c, rt) in enumerate(X.OUTPUT):
    outch.append([nm, pay, c, rt, {"f": f"D{i+4}*SUM(Revenue!B2:B{LAST})", "v": _g24 * rt, "fmt": GBPFMT}])
summ = [["Category", "Total (GBP)"]]
for i, c in enumerate(X.CATS):
    raw = sum(r[5] for r in X.L if r[4] == c) + sum(_g24 * o[3] for o in X.OUTPUT if o[2] == c)
    summ.append([c, {"f": f"SUMIF('Operating costs ledger'!F2:F{LN},\"{c}\",'Operating costs ledger'!G2:G{LN})+SUMIF('Output charges'!C4:C4,\"{c}\",'Output charges'!E4:E4)", "v": raw, "fmt": GBPFMT}])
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
    (datetime.date(2026, 12, 14), "Marsh Ltd", "Return premium", "", 2340.00),
    (datetime.date(2026, 11, 5), "Lloyds Bank plc", "DSRA interest Q3 2026", "", 3301.06),
]
rem += [["", "", "", "", ""], ["Receipts", "", "", "", ""], ["Receipt date", "From", "Detail", "Invoice ref", "Amount (GBP)"]]
for d, frm, det, iref, amt in sorted(receipts):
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
         ["Message", "Hi both — pack for the FY26 certificate attached. The meter statements and correction notes are the operator's, and the revenue tab is our working from them. The output charge is worked out on its own tab and is not on the ledger. The cost ledger is the FY26 cost listing from the Sage nominal ledger, run on 9 January once the December invoices were in, and the remittances tab is the BACS advices we sent plus receipts. Debt service is the agent's statement of 2 January. The technical adviser would like the certificate by 31 January. Thanks, Jo"]]
prior = [["FY25 compliance certificate (as submitted 28 January 2026)", "GBP"], ["", ""],
         ["Total generation (MWh)", 104380], ["Total revenue", 5323380], ["Total operating costs", 2391460], ["CFADS", {"f": "B4-B5", "v": 2931920}],
         ["Interest", 712300], ["Principal", 1650000], ["Total debt service", {"f": "B7+B8", "v": 2362300}],
         ["DSCR", {"f": "B6/B9", "v": 2931920 / 2362300, "fmt": '0.00"x"'}],
         ["DSCR covenant", "pass"], ["Distribution lock-up", "no"], ["Signed", "Finance Director, Fellgate Wind Farm Ltd"]]
sheets = [{"name": n, "rows": r} for n, r in [
    ("Cover", cover), ("Terms", terms), ("Tariff", tariff), ("Meter statements", msh), ("Correction notes", cnote), ("Revenue", meter), ("Operating costs ledger", led),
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
    if sh["name"] == "Remittances": sh["image"] = {"png": os.path.join(os.path.dirname(os.path.abspath(__file__)), "notice.png"), "col": 6, "row": 2, "cx": 560 * 12700, "cy": 400 * 12700}
write_xlsx(OUT, sheets)
EURROWS = [i + 2 for i, r in enumerate(X.L) if r[6]]
NCROWS = [X.L.index(x) + 2 for x in X.NONCASH]
if __name__ == "__main__":
    print("wrote", OUT, os.path.getsize(OUT), "bytes | non-cash rows G", NCROWS, "| comments", len(comments), "| euro rows", EURROWS, 
          "| tariff H2 cells B10:B15")
