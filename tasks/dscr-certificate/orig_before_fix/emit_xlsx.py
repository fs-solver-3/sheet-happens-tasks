import design as X
from writer3 import write_xlsx
import os
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")
EURFMT = '"€"#,##0'   # euro number format; the ONLY signal the O&M line is in EUR
def fd(d): return d.strftime("%d %b %Y")

cover = [
    ["Fellgate Wind Farm — DSCR certificate working", ""],["", ""],
    ["Project", "Fellgate Wind Farm Ltd"], ["Facility", "Senior debt, Tranche A"],
    ["Period", "Year to 31 December 2026"], ["Prepared by", "Project finance team"],
    ["Status", "Draft — check before certifying"],
    ["Contents", "Terms; Meter log (daily generation and revenue); Operating costs ledger; Operating costs summary; Debt service."],
]
terms = [
    ["Facility terms", ""],["", ""],
    ["Item","Definition","Clause"],
    ["PPA strike price", "Generation is sold at GBP 52.00 per MWh for the whole year.", "4.1"],
    ["EUR to GBP", "Costs invoiced in euros are translated at 0.85 GBP per EUR.", "4.4"],
    ["CFADS", "Cash flow available for debt service = total revenue less total operating costs.", "9.1"],
    ["DSCR", "DSCR = CFADS / total debt service.", "9.2"],
    ["DSCR covenant", "DSCR must be at least 1.20x.", "26.1(a)"],
    ["Distribution lock-up", "Distributions are locked up if DSCR is below 1.15x.", "26.1(b)"],
]
# ---- Meter log: 365 daily rows; Revenue = gen*strike (formula); Total revenue cell is SHORT ----
STRIKE=X.STRIKE
meter=[["Date","Generation (MWh)","Revenue (GBP)"]]
for i,(d,gmwh) in enumerate(zip(X.days, X.gen_day)):
    r=i+2
    meter.append([fd(d), gmwh, {"f": f"B{r}*{STRIKE:g}", "v": round(gmwh*STRIKE,2)}])
TR=len(meter)+1  # total row index (header + 365 = 366; total = 367)
meter.append(["Total",
              {"f": f"SUM(B2:B{len(meter)})", "v": X.golden["total_gen"]},
              {"f": f"SUM(C2:C{X.SHORT_LAST_ROW})", "v": round(X.naive['total_revenue'],2)}])  # TRAP B: stops at row 320

# ---- Operating costs ledger: 205 lines; the EUR line (euro format) is buried ----
led=[["Date","Supplier","Category","Amount (GBP)"]]
for r in X.ledger:
    d,sup,cat,amt,is_eur = r
    led.append([fd(d), sup, cat, ({"v":amt,"fmt":EURFMT} if is_eur else amt)])

# ---- Operating costs summary: SUMIF per category (sums RAW -> euro line counted as GBP = decoy) ----
CATS=["O&M","Insurance","Land lease","Grid charges","Administration","Spares"]
raw_by_cat={c:0.0 for c in CATS}
for r in X.ledger: raw_by_cat[r[2]] += r[3]          # raw (EUR line as its euro number)
LN=len(X.ledger)+1   # ledger last row
summ=[["Category","Total (GBP)"]]
for i,c in enumerate(CATS):
    rr=i+2
    summ.append([c, {"f": f"SUMIF('Operating costs ledger'!C2:C{LN},\"{c}\",'Operating costs ledger'!D2:D{LN})",
                     "v": round(raw_by_cat[c],2)}])
summ.append(["Total operating costs", {"f": f"SUM(B2:B{len(CATS)+1})", "v": round(X.naive['total_opex'],2)}])  # decoy total (raw)

debt=[["Debt service","GBP"],["Interest",X.INTEREST],["Principal repayment",X.PRINCIPAL],
      ["Total debt service",{"f":"SUM(B2:B3)","v":X.golden['debt_service']}]]

sheets=[
    {"name":"Cover","rows":cover},
    {"name":"Terms","rows":terms},
    {"name":"Meter log","rows":meter},
    {"name":"Operating costs ledger","rows":led},
    {"name":"Operating costs summary","rows":summ},
    {"name":"Debt service","rows":debt},
]
write_xlsx(OUT, sheets)
eur_sheet_row = X.eur_row + 2   # header row1 + 0-based position
print("wrote", OUT, os.path.getsize(OUT), "bytes; meter total row C", TR,
      "| EUR line at 'Operating costs ledger'!D"+str(eur_sheet_row),
      "| rev short cell = C"+str(TR))
