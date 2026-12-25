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
    ["Contents", "Terms; Tariff; Feeder A; Feeder B; Meter statements; Correction notes; Revenue; Operating costs ledger; Output charges; Operating costs summary; Remittances; Debt service; Notes; FY25 certificate."],
]
S = lambda t: {"v": t, "strike": True}
terms = [
    ["Facility and PPA terms", "", ""], ["", "", ""],
    ["Item", "Definition", "Clause"],
    ["Feeder A (T01 to T05)", "Export is measured by the main meter register.", "PPA 3.2(a)"],
    ["Feeder B (T06 to T10)", "Export is the recorded average export over the settlement day, settled under the Balancing and Settlement Code.", "PPA 3.2(b)"],
    ["Feeder C (T11 to T14)", "Export for a month is the figure on the meter operator's latest statement for that month.", "PPA 3.2(c)"],
    ["Metered export", "Metered export is the total of Feeders A, B and C.", "PPA 3.2"],
    ["PPA strike price", {"runs": [("Metered export is sold at the strike price for the month of generation, plus the shape adjustment in force for the quarter", False), (", less a balancing charge of GBP 1.20 per MWh", True), (".", False)]}, "PPA 4.1"],
    ["Strike price reset", "From 1 July each year the strike price is the indexed price determined by the calculation agent under Schedule 3.", "PPA 4.2"],
    [S("Reset cap"), S("A reset may not take the strike price more than 3% above the price it replaces."), S("PPA 4.3")],
    ["Shape adjustment", "Where no shape adjustment is in force for a quarter, the strike price applies on its own.", "PPA 4.4"],
    ["Availability fee", "The variable availability fee of GBP 1.60 is payable per MWh of metered export.", "SGRE contract 7"],
    ["Currency", "Amounts in a currency other than sterling are translated at the Agent's rates for the year: EUR 0.85, USD 0.79, NOK 0.074 (GBP per unit).", "Facility 1.4"],
    ["Project", "The wind farm at Fellgate comprising turbines T01 to T14.", "Facility 1.1"],
    ["Operating costs", "Operating costs for a year are the costs of goods and services received for the Project in that year.", "Facility 1.1"],
    ["CFADS", {"runs": [("Cash flow available for debt service = total revenue for the year less operating costs for the year, excluding non-cash items, any cost recharged to another company or recovered under the project insurances", False), (" and any cost met from the Maintenance Reserve Account", True), (".", False)]}, "Facility 9.1"],
    ["DSCR", "DSCR = CFADS / total debt service for the year.", "Facility 9.2"],
    ["DSCR covenant", "DSCR must be at least 1.20x.", "Facility 26.1(a)"],
    ["Distribution lock-up", "Distributions are locked up if DSCR is below 1.15x.", "Facility 26.1(b)"],
    ["Debt service", "Total debt service for a year is the principal and interest falling due under the Facility in that year.", "Facility 1.1"],
    ["Interest payment dates", "Interest is payable half-yearly in arrear on 30 June and 31 December.", "Facility 8.1"],
]

tariff = [["PPA price schedule — offtake by Northern Energy Supply Ltd (set up 16 March 2026)", "", "", "", ""], ["", "", "", "", ""],
          ["Month", "Strike price (GBP/MWh)", "", "Quarter", "Shape adjustment (GBP/MWh)"]]
_sh = {4: ("Q1", .85), 5: ("Q2", -.40), 6: ("Q3", -.55), 7: ("Q4", -1.10)}
for m in range(1, 13):
    d = datetime.date(X.YEAR, m, 1); row = [mon(d), X.PRICE_H1 if m <= 6 else X.PRICE_H2_TABLE, "", "", ""]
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
fa = [["Date", "Month", "Generation (MWh)", "Availability (%)", "Avg wind speed (m/s)", "Turbines online (of 5)", "Main meter closing register (MWh)"]]
fb = [["Settlement day", "Month", "Generation (MWh)", "Availability (%)", "Avg wind speed (m/s)", "Turbines online (of 5)", "Average export (MW)"]]
for i, d in enumerate(X.days):
    ws = round(3.2 + X.gen_day[i] / 58 + _m.uniform(-0.6, 0.6), 1)
    av = round(min(100.0, _m.uniform(93.0, 100.0)), 1); bv = round(min(100.0, _m.uniform(93.0, 100.0)), 1)
    fa.append([fd(d), mon(d), X.A_SCADA[i], av, ws, 5 if av >= 95 else 4, X.REGCLOSE[i]])
    fb.append([fd(d), mon(d), {"f": f"G{i+2}*24", "v": round(X.B_MW[i] * 24, 2), "fmt": "0.00"}, bv, ws, 5 if bv >= 95 else 4, X.B_MW[i]])
NV = dict(reg=False, clock=False, rec=False)
meter = [["Month", "Feeder A (MWh)", "Feeder B (MWh)", "Feeder C (MWh)", "Metered export (MWh)", "Quarter", "Price (GBP/MWh)", "Revenue (GBP)"]]
_rv = []
for m in range(1, 13):
    r = m + 1; a, b, c = X.feeders(m, **NV); t = round(a + b + c, 2); p = round((X.PRICE_H1 if m <= 6 else X.PRICE_H2_TABLE) + X.SHAPE[(m - 1) // 3 + 1], 2); _rv.append(t * p)
    meter.append([mon(D(X.YEAR, m, 1)), {"f": f"SUMIF('Feeder A'!$B$2:$B$366,A{r},'Feeder A'!$C$2:$C$366)", "v": a}, {"f": f"SUMIF('Feeder B'!$B$2:$B$366,A{r},'Feeder B'!$C$2:$C$366)", "v": b, "fmt": "0.00"},
                  {"f": f"'Meter statements'!D{litrow[m]}", "v": c}, {"f": f"SUM(B{r}:D{r})", "v": t, "fmt": "0.00"}, f"Q{(m-1)//3+1}",
                  {"f": f"VLOOKUP(A{r},Tariff!$A$4:$B$15,2,FALSE)+VLOOKUP(F{r},Tariff!$D$4:$E$7,2,FALSE)", "v": p, "fmt": "0.00"},
                  {"f": f"E{r}*G{r}", "v": t * p, "fmt": GBPFMT}])
_g24 = X.naive["gen"]
meter.append(["Total", "", "", "", {"f": "SUM(E2:E13)", "v": _g24, "fmt": "0.00"}, "", "", {"f": "SUM(H2:H12)", "v": sum(_rv[:11]), "fmt": GBPFMT}])
LAST = 13

led = [["Date", "Type", "Ref", "Supplier / payee", "Description", "Category", "Amount"]]
_f = random.Random(4471)
GBP_FMTS = ['#,##0.00', '#,##0.00', '"£"#,##0.00', '0.00', '#,##0.00;[Red]-#,##0.00', '"£"#,##0.00;[Red]-"£"#,##0.00']
for d, ref, sup, desc, cat, amt, eur in X.L:
    led.append([fd(d), "JNL" if ref.startswith("JNL") else "INV", ref, sup, desc, cat, {"v": amt, "fmt": EURFMT if eur else GBPFMT}])
LN = len(led)

outch = [["Output-linked charges for the year", "", "", "", ""], ["", "", "", "", ""], ["Charge", "Payee", "Category", "GBP per MWh", "Charge (GBP)"]]
for i, (nm, pay, c, rt) in enumerate(X.OUTPUT):
    outch.append([nm, pay, c, rt, {"f": f"D{i+4}*SUM(Revenue!E2:E{LAST})", "v": _g24 * rt, "fmt": GBPFMT}])
summ = [["Category", "Total (GBP)"]]
for i, c in enumerate(X.CATS):
    raw = sum(r[5] for r in X.L if r[4] == c) + sum(_g24 * o[3] for o in X.OUTPUT if o[2] == c)
    summ.append([c, {"f": f"SUMIF('Operating costs ledger'!F2:F{LN},\"{c}\",'Operating costs ledger'!G2:G{LN})+SUMIF('Output charges'!C4:C4,\"{c}\",'Output charges'!E4:E4)", "v": raw, "fmt": GBPFMT}])
summ.append(["Total operating costs", {"f": f"SUM(B2:B{len(X.CATS)+1})", "v": sum(r[5] for r in X.L) + sum(_g24 * o[3] for o in X.OUTPUT), "fmt": GBPFMT}])

# remittances: payments matched to ledger invoice refs (Q3 DUoS paid once, at the invoice total)
def inv_total(ref): return X.DUP_TOTAL if ref == X.DUP_REF else round(sum(r[5] for r in X.L if r[1] == ref), 2)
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
STMT_REFS = {r[1] for x, y in X.STMT for r in [x] + y} | {X.RECHARGE[1], X.INSURED[1], X.MRA[1]}
rem_rows = [r for r in rem_rows if not (r[1] == "Clyde Spares" and r[0] == datetime.date(2026, 6, 30))]
rem_rows = [(d, p, [x for x in rs if x not in STMT_REFS]) for d, p, rs in rem_rows]
STROWS = [(x[0] + datetime.timedelta(days=24), x[2], [r[1] for r in y] + [x[1]]) for x, y in X.STMT]
rem_rows += STROWS
_q = random.Random(1907)
_paid = {x for r in rem_rows for x in r[2]}
_bysup = {}
for r in X.L:
    if r[6] or r[1].startswith("JNL") or not r[2] or r[1] in _paid or r[1] in STMT_REFS or r[2] in ("Northern Powergrid", "Fellgate Estates", "Lloyds Bank plc"): continue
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
    rem.append([fd(d), payee, f"BACS-{26110 + 7 * i}", ", ".join(rs), {"v": round(sum(inv_total(r) for r in rs if not any(r == x[1] for x, _ in X.STMT)), 2), "fmt": GBPFMT}])
receipts = [
    (datetime.date(2026, 10, 12), "Marsh Ltd (client account)", "Claim FW-26-07 settled - T07 main bearing", X.INSURED[1], X.INSURED[5]),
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
         ["Message", "Hi both — pack for the FY26 certificate attached. The two feeder logs have the availability and wind columns the technical adviser asked for, the meter statements and correction notes are the operator's, and the revenue tab is our working from them. The output charge is worked out on its own tab and is not on the ledger. The cost ledger is the FY26 cost listing from the Sage nominal ledger, run on 9 January once the December invoices were in, and the remittances tab is the BACS advices we sent plus receipts. Debt service is the agent's statement of 2 January. The technical adviser would like the certificate by 31 January. Thanks, Jo"]]
prior = [["FY25 compliance certificate (as submitted 28 January 2026)", "GBP"], ["", ""],
         ["Total generation (MWh)", 104380], ["Feeder A closing register, 31 December 2025 (MWh)", X.REG_OPEN], ["Total revenue", 5323380], ["Total operating costs", 2391460], ["CFADS", {"f": "B5-B6", "v": 2931920}],
         ["Interest", 712300], ["Principal", 1650000], ["Total debt service", {"f": "B8+B9", "v": 2362300}],
         ["DSCR", {"f": "B7/B10", "v": 2931920 / 2362300, "fmt": '0.00"x"'}],
         ["DSCR covenant", "pass"], ["Distribution lock-up", "no"], ["Signed", "Finance Director, Fellgate Wind Farm Ltd"]]
sheets = [{"name": n, "rows": r} for n, r in [
    ("Cover", cover), ("Terms", terms), ("Tariff", tariff), ("Feeder A", fa), ("Feeder B", fb), ("Meter statements", msh), ("Correction notes", cnote), ("Revenue", meter), ("Operating costs ledger", led),
    ("Output charges", outch), ("Operating costs summary", summ), ("Remittances", rem), ("Debt service", debt), ("Notes", notes), ("FY25 certificate", prior)]]
_c = random.Random(6021)
ROUTINE = ["JT {d}: approved, within budget line", "MR {d}: PO {po} matched to GRN {g}", "JT {d}: coded per asset manager email",
           "MR {d}: paid in BACS run {b}", "JT {d}: price query with supplier resolved, invoice correct",
           "JT {d}: approved over GBP 5k limit (FD sign-off on file)", "MR {d}: matched to delivery note {g}",
           "JT {d}: recurring charge, no PO needed", "MR {d}: approved by phone, signed copy on file",
           "JT {d}: credit terms 30 days agreed", "MR {d}: duplicate check done - not a duplicate"]
def _fmt(t): return t.format(d=f"{_c.randint(1,28):02d}/{_c.randint(1,12):02d}", po=f"22-{_c.randint(100,999)}", g=_c.randint(6000,6999), b=_c.randint(3,24))
cands = [i + 2 for i, r in enumerate(X.L) if not r[6] and not X.is_(r, X.NONCASH + X.PRIOR + X.HALL + [X.MRA, X.DUP, X.INSURED, X.RECHARGE]) and not r[1].startswith("JNL") and r[1] not in STMT_REFS]
crow = _c.sample(cands, 57)
comments = [(f"G{r}", _fmt(_c.choice(ROUTINE))) for r in crow[:54]]
SOLAR = ["JT {d}: SSA review - wind-only work, stays with Fellgate Wind (no recharge to Fellgate Solar)", "MR {d}: checked for Fellgate Solar share under SSA - none, Fellgate Wind cost",
         "JT {d}: shared site visit; Fellgate Solar portion already billed to them direct, this invoice is Fellgate Wind only"]
_tk = {c[0] for c in comments}
_sol = [i + 2 for i, r in enumerate(X.L) if r[2] in ("Burges Salmon LLP", "DNV Services UK", "Pennine Accountancy") and not r[6] and r is not X.RECHARGE and r[1] not in STMT_REFS and not X.is_(r, X.PRIOR) and f"G{i+2}" not in _tk][:3]
comments += [(f"G{r}", _fmt(t)) for r, t in zip(_sol, SOLAR)]
RCHROW = X.L.index(X.RECHARGE) + 2
comments.append((f"G{RCHROW}", "JT 30/11: recharged 100% to Fellgate Solar Ltd under SSA (their grid application) - repaid by FS 30/11"))
comments.sort(key=lambda c: int(c[0][1:]))
for sh in sheets:
    if sh["name"] == "Operating costs ledger": sh["comments"] = comments
    if sh["name"] == "Terms": sh["widths"] = {1: 20, 2: 175, 3: 16}
    if sh["name"] == "Remittances": sh["image"] = {"png": os.path.join(os.path.dirname(os.path.abspath(__file__)), "marsh_notice.png"), "col": 6, "row": 2, "cx": 560 * 12700, "cy": 400 * 12700}
for sh in sheets:
    if sh["name"] == "Tariff": sh["image"] = {"png": os.path.join(os.path.dirname(os.path.abspath(__file__)), "tariff_notice.png"), "col": 6, "row": 2, "cx": 560 * 12700, "cy": 400 * 12700}
write_xlsx(OUT, sheets)
EURROWS = [i + 2 for i, r in enumerate(X.L) if r[6]]
NCROWS = [X.L.index(x) + 2 for x in X.NONCASH]
if __name__ == "__main__":
    print("wrote", OUT, os.path.getsize(OUT), "bytes | non-cash rows G", NCROWS, "| comments", len(comments), "| euro rows", EURROWS, 
          "| tariff H2 cells B10:B15")
