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
    ["Contents", "Terms; Tariff; Meter log; Operating costs ledger; Operating costs summary; Remittances; Debt service; Notes; FY25 certificate."],
]
terms = [
    ["Facility and PPA terms", "", ""], ["", "", ""],
    ["Item", "Definition", "Clause"],
    ["PPA strike price", "Metered export is sold to the offtaker at the PPA strike price per MWh for the month of generation.", "PPA 4.1"],
    ["Strike price reset", "The strike price is reset on 1 July each year to the price the offtaker notifies in writing.", "PPA 4.2"],
    ["EUR to GBP", "Costs invoiced in euros are translated at 0.85 GBP per EUR.", "Facility 1.4"],
    ["CFADS", "Cash flow available for debt service = total revenue less the company's own operating costs for the year. A cost that is recharged to another company, or recovered under the project insurances, is not one of the company's own operating costs.", "Facility 9.1"],
    ["DSCR", "DSCR = CFADS / total debt service for the year.", "Facility 9.2"],
    ["DSCR covenant", "DSCR must be at least 1.20x.", "Facility 26.1(a)"],
    ["Distribution lock-up", "Distributions are locked up if DSCR is below 1.15x.", "Facility 26.1(b)"],
]

tariff = [["PPA price schedule — offtake by Northern Energy Supply Ltd", ""], ["", ""],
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
meter = [["Date", "Month", "Generation (MWh)", "Revenue (GBP)", "Availability (%)", "Avg wind speed (m/s)", "Turbines online (of 14)"]]
for i, (d, g) in enumerate(zip(X.days, X.gen_day)):
    r = i + 2
    avail = round(min(100.0, _m.uniform(93.0, 100.0)), 1); online = 14 if avail >= 97.5 else (13 if avail >= 94.5 else 12)
    ws = round(3.2 + g / 58 + _m.uniform(-0.6, 0.6), 1)
    meter.append([fd(d), mon(d), g,
                  {"f": f"C{r}*VLOOKUP(B{r},Tariff!$A${TAR_FIRST}:$B${TAR_LAST},2,FALSE)", "v": round(g * X.price(d.month, False), 2), "fmt": GBPFMT},
                  avail, ws, online])
LAST = len(meter)
meter.append(["Total revenue", "", "", {"f": f"SUM(D2:D{LAST})", "v": X.naive["rev"], "fmt": GBPFMT}, "", "", ""])

led = [["Date", "Invoice ref", "Supplier", "Description", "Category", "Amount"]]
_f = random.Random(4471)
GBP_FMTS = ['#,##0.00', '#,##0.00', '"£"#,##0.00', '0.00', '#,##0.00;[Red]-#,##0.00', '"£"#,##0.00;[Red]-"£"#,##0.00']
for d, ref, sup, desc, cat, amt, eur in X.L:
    led.append([fd(d), ref, sup, desc, cat, {"v": amt, "fmt": EURFMT if eur else GBPFMT}])
LN = len(led)

summ = [["Category", "Total (GBP)"]]
for i, c in enumerate(X.CATS):
    raw = round(sum(r[5] for r in X.L if r[4] == c), 2)
    summ.append([c, {"f": f"SUMIF('Operating costs ledger'!E2:E{LN},\"{c}\",'Operating costs ledger'!F2:F{LN})", "v": raw, "fmt": GBPFMT}])
summ.append(["Total operating costs", {"f": f"SUM(B2:B{len(X.CATS)+1})", "v": round(sum(r[5] for r in X.L), 2), "fmt": GBPFMT}])

# remittances: payments matched to ledger invoice refs (Q3 DUoS paid once, at the invoice total)
def inv_total(ref): return round(sum(r[5] for r in X.L if r[1] == ref and not X.is_dup(r)), 2)
def refs(sup, cat=None):
    seen = []
    for r in X.L:
        if r[2] == sup and (cat is None or r[4] == cat) and not r[6] and r[1] not in seen: seen.append(r[1])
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
rem_rows.sort(key=lambda x: x[0])
rem = [["Remittance advices sent (BACS)", "", "", "", ""], ["", "", "", "", ""],
       ["Payment date", "Payee", "Payment ref", "Invoices paid", "Amount (GBP)"]]
for i, (d, payee, rs) in enumerate(rem_rows):
    rem.append([fd(d), payee, f"BACS-{26110 + 7 * i}", ", ".join(rs), {"v": round(sum(inv_total(r) for r in rs), 2), "fmt": GBPFMT}])
INS_REF = X.INSURED[1]
receipts = [
    (datetime.date(2026, 2, 6), "Lloyds Bank plc", "DSRA interest Q4 2025", "", 2984.17),
    (datetime.date(2026, 4, 21), "HMRC", "VAT repayment 01/26", "", 38410.55),
    (datetime.date(2026, 5, 7), "Lloyds Bank plc", "DSRA interest Q1 2026", "", 3102.40),
    (datetime.date(2026, 7, 22), "HMRC", "VAT repayment 04/26", "", 41226.80),
    (datetime.date(2026, 8, 6), "Lloyds Bank plc", "DSRA interest Q2 2026", "", 3215.88),
    (datetime.date(2026, 10, 12), "Marsh Ltd (client account)", "Claim FW-26-07 settled - T07 main bearing", INS_REF, X.INSURED[5]),
    (datetime.date(2026, 10, 21), "HMRC", "VAT repayment 07/26", "", 39874.12),
    (datetime.date(2026, 11, 5), "Lloyds Bank plc", "DSRA interest Q3 2026", "", 3301.06),
]
rem += [["", "", "", "", ""], ["Receipts", "", "", "", ""], ["Receipt date", "From", "Detail", "Invoice ref", "Amount (GBP)"]]
for d, frm, det, iref, amt in receipts:
    rem.append([fd(d), frm, det, iref, {"v": amt, "fmt": GBPFMT}])
INSREM = next(i + 1 for i, row in enumerate(rem) if row[3] == INS_REF)

debt = [["Debt service (agent's notice, 2 January 2027)", "GBP", "Payment date"],
        ["Interest — 30 June 2026", X.INTEREST[0], "30 Jun 2026"], ["Interest — 31 December 2026", X.INTEREST[1], "31 Dec 2026"],
        ["Principal repayment — 30 June 2026", X.PRINCIPAL[0], "30 Jun 2026"], ["Principal repayment — 31 December 2026", X.PRINCIPAL[1], "31 Dec 2026"]]
notes = [["Notes", ""], ["", ""],
         ["From", "Asset manager, Fellgate Wind Farm"], ["To", "Project finance team"], ["Sent", "12 January 2027"],
         ["Subject", "FY26 compliance certificate — data pack"],
         ["Message", "Hi both — pack for the FY26 certificate attached. The meter log is the daily SCADA export (settlement-metered MWh) with the availability and wind columns the technical adviser asked for, priced off the tariff tab. The cost ledger is the AP invoice listing run on 9 January from Sage, all FY26 invoices posted, and the remittances tab is the BACS advices we sent. Debt service is per the agent's notice of 2 January. The technical adviser would like the certificate by 31 January. Thanks, Jo"]]
prior = [["FY25 compliance certificate (as submitted 28 January 2026)", "GBP"], ["", ""],
         ["Total generation (MWh)", 104380], ["Total revenue", 5323380], ["Total operating costs", 2391460], ["CFADS", 2931920],
         ["Interest", 712300], ["Principal", 1650000], ["Total debt service", 2362300], ["DSCR", "1.24x"],
         ["DSCR covenant", "pass"], ["Distribution lock-up", "no"], ["Signed", "Finance Director, Fellgate Wind Farm Ltd"]]
sheets = [{"name": n, "rows": r} for n, r in [
    ("Cover", cover), ("Terms", terms), ("Tariff", tariff), ("Meter log", meter), ("Operating costs ledger", led),
    ("Operating costs summary", summ), ("Remittances", rem), ("Debt service", debt), ("Notes", notes), ("FY25 certificate", prior)]]
RCHROW = X.L.index(X.RECHARGE) + 2
_c = random.Random(6021)
ROUTINE = ["JT {d}: approved, within budget line", "MR {d}: PO {po} matched to GRN {g}", "JT {d}: coded per asset manager email",
           "MR {d}: paid in BACS run {b}", "JT {d}: price query with supplier resolved, invoice correct",
           "JT {d}: approved over GBP 5k limit (FD sign-off on file)", "MR {d}: matched to delivery note {g}",
           "JT {d}: recurring charge, no PO needed", "MR {d}: approved by phone, signed copy on file",
           "JT {d}: credit terms 30 days agreed", "MR {d}: duplicate check done - not a duplicate"]
SOLAR = ["JT {d}: SSA review - wind-only work, stays with Fellgate Wind (no recharge to Fellgate Solar)",
         "MR {d}: checked for Fellgate Solar share under SSA - none, Fellgate Wind cost",
         "JT {d}: shared site visit; Fellgate Solar portion already billed to them direct, this invoice is Fellgate Wind only"]
def _fmt(t): return t.format(d=f"{_c.randint(1,28):02d}/{_c.randint(1,12):02d}", po=f"22-{_c.randint(100,999)}", g=_c.randint(6000,6999), b=_c.randint(3,24))
cands = [i + 2 for i, r in enumerate(X.L) if not r[6] and r is not X.RECHARGE]
crow = _c.sample(cands, 57)
comments = [(f"F{r}", _fmt(_c.choice(ROUTINE))) for r in crow[:54]]
solar_rows = [i + 2 for i, r in enumerate(X.L) if r[4] == "Administration" and not r[6] and r is not X.RECHARGE and r[2] in ("Burges Salmon LLP", "DNV Services UK", "Pennine Accountancy")]
taken = {c[0] for c in comments}
solar_rows = [r for r in solar_rows if f"F{r}" not in taken][:3]
comments += [(f"F{r}", _fmt(t)) for r, t in zip(solar_rows, SOLAR)]
comments.append((f"F{RCHROW}", "JT 30/11: recharged 100% to Fellgate Solar Ltd under SSA (their grid application) - repaid by FS 30/11"))
comments.sort(key=lambda c: int(c[0][1:]))
for sh in sheets:
    if sh["name"] == "Operating costs ledger": sh["comments"] = comments
    if sh["name"] == "Tariff": sh["image"] = {"png": os.path.join(os.path.dirname(os.path.abspath(__file__)), "notice.png"), "col": 3, "row": 1, "cx": 560 * 12700, "cy": 400 * 12700}
write_xlsx(OUT, sheets)
EURROWS = [i + 2 for i, r in enumerate(X.L) if r[6]]
if __name__ == "__main__":
    print("wrote", OUT, os.path.getsize(OUT), "bytes | recharge row F", RCHROW, "| insured row F", X.L.index(X.INSURED) + 2, "| insurer receipt Remittances row", INSREM, "| comments", len(comments), "| euro rows", EURROWS, 
          "| tariff H2 cells B10:B15")
