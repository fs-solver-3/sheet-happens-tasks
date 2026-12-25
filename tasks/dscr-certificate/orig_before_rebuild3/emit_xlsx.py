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
    ["Contents", "Terms; Meter log (daily generation and revenue); Operating costs ledger; Operating costs summary; Debt service; Notes; FY25 certificate."],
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
import random as _r
_m=_r.Random(9917)   # SCADA side columns (informational; separate RNG so generation is unchanged)
meter=[["Date","Generation (MWh)","Revenue (GBP)","Availability (%)","Avg wind speed (m/s)","Turbines online (of 14)"]]
for i,(d,gmwh) in enumerate(zip(X.days, X.gen_day)):
    r=i+2
    avail=round(min(100.0, _m.uniform(93.0,100.0)),1); online=14 if avail>=97.5 else (13 if avail>=94.5 else 12)
    ws=round(3.2+gmwh/58+_m.uniform(-0.6,0.6),1)
    meter.append([fd(d), gmwh, {"f": f"B{r}*{STRIKE:g}", "v": round(gmwh*STRIKE,2)}, avail, ws, online])
TR=len(meter)+1  # total row index (header + 365 = 366; total = 367)
# revenue subtotal only (TRAP B: stops at row 320); no generation total, so line 1 needs real work
meter.append(["Total revenue","", {"f": f"SUM(C2:C{X.SHORT_LAST_ROW})", "v": round(X.naive['total_revenue'],2)},"","",""])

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

debt=[["Debt service (agent's notice, 2 January 2027)","GBP","Payment date"],["Interest — 30 June 2026",475000.0,"30 Jun 2026"],
      ["Interest — 31 December 2026",475000.0,"31 Dec 2026"],["Principal repayment — 30 June 2026",1150000.0,"30 Jun 2026"],
      ["Principal repayment — 31 December 2026",1150000.0,"31 Dec 2026"]]

prior=[["FY25 compliance certificate (as submitted 28 January 2026)","GBP"],["",""],
 ["Total generation (MWh)",104380],["Total revenue",5427760],["Total operating costs",1388215],["CFADS",4039545],
 ["Interest",1010000],["Principal",2200000],["Total debt service",3210000],["DSCR","1.26x"],
 ["DSCR covenant","pass"],["Distribution lock-up","no"],["Signed","Finance Director, Fellgate Wind Farm Ltd"]]
notes=[["Notes",""],["",""],
 ["From","Asset manager, Fellgate Wind Farm"],["To","Project finance team"],["Sent","12 January 2027"],
 ["Subject","FY26 compliance certificate — data pack"],
 ["Message","Hi both — pack for the FY26 certificate attached. The meter log is the daily SCADA export (settlement-metered MWh) with the availability and wind columns the technical adviser asked for. The cost ledger is the AP invoice listing run on 9 January from Sage, all FY26 invoices posted. Debt service is per the agent's notice of 2 January. The technical adviser would like the certificate by 31 January. Thanks, Jo"]]
sheets=[
    {"name":"Cover","rows":cover},
    {"name":"Terms","rows":terms},
    {"name":"Meter log","rows":meter},
    {"name":"Operating costs ledger","rows":led},
    {"name":"Operating costs summary","rows":summ},
    {"name":"Debt service","rows":debt},
    {"name":"Notes","rows":notes},
    {"name":"FY25 certificate","rows":prior},
]
write_xlsx(OUT, sheets)
eur_sheet_row = X.eur_row + 2   # header row1 + 0-based position
print("wrote", OUT, os.path.getsize(OUT), "bytes; meter total row C", TR,
      "| EUR line at 'Operating costs ledger'!D"+str(eur_sheet_row),
      "| rev short cell = C"+str(TR))
