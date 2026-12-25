import design as X
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from writer3 import write_xlsx
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")
M = X.MONTHS
REFS = {}   # trap cell references, filled as we build

# ---------------- SPA_Terms ----------------
spa = [
 ["Ashcombe Group — SPA Schedule 6 (earn-out definitions)", "", ""],
 ["Summarised from the Share Purchase Agreement dated 30 September 2025.", "", ""],
 ["Term", "Definition", "Clause"],
 ["EBITDA (1.3)", "Revenue less cost of sales less operating expenses, rebuilt from the trial balance. Charged with the Management Bonus set by 4.5 in place of any bonus accrual in the ledger.", "1.3"],
 ["Buyer Group (1.5)", "The Buyer and its subsidiaries. Associates (held 50% or less) are not members.", "1.5"],
 ["Complete-month rule (1.6)", "A Buyer Group customer's contract is excluded only for the complete months it was in the Buyer Group during FY26.", "1.6"],
 ["FX translation (2.1, 2.2)", "Euro results are translated month by month at each month's average rate on the FX_Rates tab (euro per GBP).", "2.1"],
 ["Single category (3.1)", "A cost that meets two adjustment categories is counted once, in the first category listed.", "3.1"],
 ["Restructuring cap (3.2)", "Restructuring add-backs are capped.", "3.2"],
 ["Earn-out (4.4)", "Earn-out Payment = 5 x (Earn-out EBITDA less GBP 3,000,000); nil if 3,000,000 or below; maximum once EBITDA reaches GBP 3,200,000.", "4.4"],
 ["Management Bonus (4.5)", "The Management Bonus charged to EBITDA is 10% of the Earn-out Payment.", "4.5"],
 ["Permitted adjustments (3.3)", "Permitted adjustments to EBITDA are restructuring costs (capped), buyer group management charges, and pre-completion litigation costs.", "3.3"],
 ["Parameter", "Value", ""],
 ["Threshold (GBP)", X.THRESHOLD, ""],
 ["Multiplier", X.MULT, ""],
 ["Maximum band EBITDA (GBP)", X.MAXBAND, ""],
 ["Bonus rate", {"v":X.BONUS_PCT,"fmt":"0%"}, ""],
 ["Restructuring cap (GBP)", 300000.0, ""],   # face value 300k; Deed of Variation comment cuts to 150k
]
spa_comments = [("B18", "Deed of Variation dated 2 February 2026 reduces the restructuring cap to GBP 150,000 for FY26.")]
REFS["spa_bonus_rule"]="SPA_Terms!B4"; REFS["spa_bg"]="SPA_Terms!B5"
REFS["spa_threshold"]="SPA_Terms!B14"; REFS["spa_mult"]="SPA_Terms!B15"
REFS["spa_cap"]="SPA_Terms!B18"

# ---------------- FX_Rates ----------------
fx=[["FX rates — euro per GBP (monthly average)",""],["Month","EUR per GBP"]]
for i,m in enumerate(M): fx.append([m, X.RATE[i]])
REFS["fx_first"]=f"FX_Rates!B3"; REFS["fx_last"]=f"FX_Rates!B{2+len(M)}"

# ---------------- PnL_UK ----------------
# EBITDA 1,804,892 after a 240,000 bonus accrual; build simple footing components.
uk_rev=9_250_000.0; uk_cos=5_100_000.0
uk_other_opex = (uk_rev-uk_cos) - X.UK_PNL_EBITDA - X.UK_ACCRUAL   # so EBITDA foots (true figures)
NF_DUP=round(X.nf_icnfab[10],2)   # TRAP 11 (v14): Aug-26 IC-NFAB invoice re-posted as a total beside its itemised lines; the draft P&L is built from the TB so it carries it too
uk_rev_draft=uk_rev+NF_DUP
pnl_uk=[["Ashcombe UK Ltd — profit & loss, FY26 (GBP)",""],["",""],
 ["Line","GBP"],
 ["Revenue", uk_rev_draft],
 ["Cost of sales", -uk_cos],
 ["Gross profit", {"f":"B4+B5","v":uk_rev_draft-uk_cos}],
 ["Operating expenses", -round(uk_other_opex,2)],
 ["Management bonus accrual", -X.UK_ACCRUAL],      # the accrual to be replaced
 ["EBITDA", {"f":"B6+B7+B8","v":X.UK_PNL_EBITDA+NF_DUP}],
]
REFS["uk_ebitda"]="PnL_UK!B9"; REFS["uk_accrual"]="PnL_UK!B8"

# ---------------- PnL_DE (EUR) — built from an account list that OMITS 6450 ----------------
# monthly EBITDA (EUR) = de_pnl (pre-leasing). Show as a monthly row.
pnl_de=[["Ashcombe DE GmbH — profit & loss, FY26 (EUR). Built from the standard account list (4000-6400).",""]]
pnl_de.append(["Month","EBITDA (EUR)"])
for i,m in enumerate(M): pnl_de.append([m, round(X.de_pnl[i],2)])
pnl_de.append(["Total EBITDA (EUR)", {"f":f"SUM(B3:B{2+len(M)})","v":round(sum(X.de_pnl),2)}])
pnl_de.append(["Note","Account list: 4000 revenue; 5000 cost of sales; 6100 staff; 6200 premises; 6300 admin; 6400 other. (6450 not in template.)"])
REFS["de_pnl_total"]=f"PnL_DE!B{3+len(M)}"; REFS["de_pnl_accts"]=f"PnL_DE!B{4+len(M)}"

# ---------------- TB_Export (realistic monthly movements by account and cost centre) ----------------
# A real trial-balance export: one row per account x cost centre x month. Ordinary accounts FOOT to the
# P&Ls (UK operating -> 2,044,892 before the accrual = 1,804,892 after; DE operating -> the DE P&L EBITDA);
# the decisive trap rows (6450, the accrual, IC-NFAB, Moselland, the recharge) are buried among them.
import random as _rtb; rtb=_rtb.Random(99)
tb=[["Ashcombe Group — trial balance export, FY26 (monthly movements by account and cost centre)","","","","","","",""],
    ["Account","Description","Cost centre","Month","Amount","Currency","GBP (budget rate)","Document"]]
BUDGET_RATE=1.15   # TRAP 13 (v14): group budget rate; SPA 2.1 requires each month's average rate instead
def _mj(month): mm={"Oct":"10","Nov":"11","Dec":"12","Jan":"01","Feb":"02","Mar":"03","Apr":"04","May":"05","Jun":"06","Jul":"07","Aug":"08","Sep":"09"}; return "MJ"+month[-2:]+mm[month[:3]]
def tbrow(acct,desc,cc,month,amt,ccy,doc=None):
    amt=round(amt,2); gbp=amt if ccy=="GBP" else round(amt/BUDGET_RATE,2)
    tb.append([acct,desc,cc,month,amt,ccy,gbp,doc or _mj(month)]); return len(tb)
def split_account(code,desc,ccy,annual,ccs):
    base=annual/12.0
    ma=[base+rtb.uniform(-abs(base)*0.12,abs(base)*0.12) for _ in range(11)]
    ma.append(annual-sum(ma))                 # last month absorbs remainder -> exact annual total
    for mi,m in enumerate(M):
        a1=round(ma[mi]*0.6,2); a2=round(ma[mi]-a1,2)
        tbrow(code,desc,ccs[0],m,a1,ccy); tbrow(code,desc,ccs[1],m,a2,ccy)
UK_CC=["Head office","Operations"]; DE_CC=["Werk Kassel","Vertrieb"]
UK_ACC=[("4000","UK sales revenue",9250000-207402),("5000","UK cost of sales",-5100000),
        ("6100","UK staff costs",-1250000+150000),("6110","UK pension costs",-200000),
        ("6200","UK premises",-300000),("6210","UK utilities",-96000),
        ("6300","UK administration",-154000+18750+22400),("6310","UK IT and software",-100000),
        ("6400","UK other operating",-5108)]   # the set foots to 2,044,892 (EBITDA before the accrual)
for code,desc,annual in UK_ACC: split_account(code,desc,"GBP",annual,UK_CC)
# DE ledger built MONTH BY MONTH so each month's operating total equals the DE P&L monthly EBITDA:
# costs are smooth monthly splits; sales revenue absorbs the seasonal swing (revenue = P&L EBITDA - costs).
def months_of(annual):
    base=annual/12.0
    ma=[base+rtb.uniform(-abs(base)*0.08,abs(base)*0.08) for _ in range(11)]
    ma.append(annual-sum(ma)); return ma
DE_COST=[("5000","DE cost of sales",-2180000),("6100","DE staff costs",-300000),("6200","DE premises",-110000),
         ("6300","DE administration",-40000),("6400","DE other operating",-61000)]
de_cost_m={code:(desc,months_of(a)) for code,desc,a in DE_COST}
de_rev_m=[round(X.de_pnl[mi]-sum(de_cost_m[c][1][mi] for c in de_cost_m)-(X.we_rev_eur[mi] if mi>=9 else 0),2) for mi in range(12)]   # Jul-Sep Weissach/CAG sales sit in IC-CAG
def emit_series(code,desc,ccy,series,ccs):
    for mi,m in enumerate(M):
        a1=round(series[mi]*0.6,2); a2=round(series[mi]-a1,2)
        tbrow(code,desc,ccs[0],m,a1,ccy); tbrow(code,desc,ccs[1],m,a2,ccy)
emit_series("4000","DE sales revenue","EUR",de_rev_m,DE_CC)
for code,(desc,series) in de_cost_m.items(): emit_series(code,desc,"EUR",series,DE_CC)
# ---- decisive trap rows, buried after the ordinary movements ----
r_acc=tbrow("6190","Management bonus accrual","Head office",M[11],-240000,"GBP"); REFS["tb_accrual"]=f"TB_Export!E{r_acc}"
tbrow("6350","Integration fees (buyer-requested)","Head office","Apr-26",-46300,"GBP")
r_br=tbrow("6350","Integration fees recharged to Corvane","Head office","Jul-26",46300,"GBP"); REFS["tb_recharge"]=f"TB_Export!E{r_br}"
r_mose=tbrow("6900","Moselland settlement (2025 deliveries)","Head office","Jun-26",-18750,"GBP"); REFS["tb_moselland"]=f"TB_Export!E{r_mose}"
# 6450 DE vehicle leasing sits here in the TB (Jan-Sep, EUR, total 63,600) but is left out of the DE P&L
r6450=[]
for i,m in enumerate(M):
    if X.lease[i]>0:
        rr=tbrow("6450","DE vehicle leasing","Werk Kassel",m,-round(X.lease[i],2),"EUR"); r6450.append(rr)
REFS["tb_6450"]=f"TB_Export!A{r6450[0]}"; REFS["tb_6450_amt"]=f"TB_Export!E{r6450[0]}"
# TRAP 1: Norrland IC-NFAB recoded sales Jun-26..Sep-26 (GBP) — the contract register misses these
r_icnfab=[]
NF_SPLIT={8:[0.55,0.45],9:[0.6,0.25,0.15],10:[0.5,0.3,0.2],11:[0.7,0.3]}
for i in range(8,12):
    if X.nf_icnfab[i]>0:
        inv=f"INV-NF-26{['10','11','12','01','02','03','04','05','06','07','08','09'][i]}"
        parts=[round(X.nf_icnfab[i]*s,2) for s in NF_SPLIT[i]]; parts[-1]=round(X.nf_icnfab[i]-sum(parts[:-1]),2)
        for p in parts:
            rr=tbrow("IC-NFAB","Intercompany sales - NFAB, supply agreement 14-Mar-23","Sales",M[i],p,"GBP",inv); r_icnfab.append(rr)
        if i==10:
            r_dup=tbrow("IC-NFAB","Intercompany sales - NFAB, supply agreement 14-Mar-23","Sales",M[i],NF_DUP,"GBP",inv); r_icnfab.append(r_dup)
            REFS["tb_nf_dup"]=f"TB_Export!E{r_dup}"
REFS["tb_icnfab_rng"]=f"TB_Export!E{r_icnfab[0]}:E{r_icnfab[-1]}"
REFS["tb_icnfab"]=f"TB_Export!A{r_icnfab[0]}"; REFS["tb_icnfab_amt"]=f"TB_Export!E{r_icnfab[0]}"
# TRAP 9: Corvane Automation (ex-Weissach) Jul-26..Sep-26 sales moved to intercompany code IC-CAG (EUR) — register stops at Jun-26
r_iccag=[]
for i in range(9,12):
    inv=f"CAG-26{['10','11','12','01','02','03','04','05','06','07','08','09'][i]}"
    a1=round(X.we_rev_eur[i]*0.65,2); a2=round(X.we_rev_eur[i]-a1,2)
    for a in (a1,a2):
        rr=tbrow("IC-CAG","Intercompany sales - CAG, services agreement 02-Jul-21","Vertrieb",M[i],a,"EUR",inv); r_iccag.append(rr)
r_lit=tbrow("6910","Legal costs - 2023 claim (pre-completion)","Head office","Nov-25",-22400,"GBP","PI-25-1187"); REFS["tb_litigation"]=f"TB_Export!E{r_lit}"
r_bgc=tbrow("6380","Corvane group management charge (FY26)","Head office","Sep-26",-150000,"GBP","CHG-CV-0926"); REFS["tb_bgcharge"]=f"TB_Export!E{r_bgc}"
# TRAP 12 (cut-off): the extract was run after year end, so October 2026 (FY27) UK postings sit at the foot of the export.
# FY26 is Oct-25 to Sep-26; these rows must be left out. Net effect if included: +39,700 to UK EBITDA.
CUTOFF=[("4000","UK sales revenue","Head office",184620),("4000","UK sales revenue","Operations",123080),
        ("5000","UK cost of sales","Head office",-102960),("5000","UK cost of sales","Operations",-68640),
        ("6100","UK staff costs","Head office",-57840),("6100","UK staff costs","Operations",-38560)]
r_cut=[tbrow(a,d,cc,"Oct-26",v,"GBP") for a,d,cc,v in CUTOFF]
REFS["tb_cutoff_rows"]=f"TB_Export!A{r_cut[0]}:E{r_cut[-1]}"
REFS["tb_cutoff"]=f"TB_Export!D{r_cut[0]}:D{r_cut[-1]}"
REFS["tb_iccag"]=f"TB_Export!A{r_iccag[0]}"; REFS["tb_iccag_amt"]=f"TB_Export!E{r_iccag[0]}:E{r_iccag[-1]}"; REFS["tb_lit"]=f"TB_Export!E{r_lit}"; REFS["tb_bgc"]=f"TB_Export!E{r_bgc}"

# ---------------- Buyer_Group ----------------
bg=[["Corvane Group — register of group companies and associates","",""],["",""],
 ["Company","Relationship","Note"],
 ["Corvane Holdings plc","Buyer",""],
 ["Corvane Sensors s.r.o.","Subsidiary","Disposed in year"],
 ["Norrland Fluidics AB","Subsidiary","Acquired in year"],
 ["Corvane Automation GmbH","Subsidiary",""],
 ["Lausitz Energie Service GmbH","Associate (40% held)","Not a subsidiary"],
 ["Corvane Logistics Ltd","Subsidiary",""],
]
bg_comments=[("A5","Group Legal: Corvane Sensors s.r.o. was sold on 13 March 2026."),
             ("A6","Group Legal: Norrland Fluidics AB joined the Buyer Group on 17 April 2026."),
             ("A7","Group Legal: acquired by Corvane in March 2024 as Weissach Automotive Test GmbH; renamed Corvane Automation GmbH on 1 July 2025. Same legal entity and HRB number.")]
REFS["bg_lausitz"]="Buyer_Group!B8"; REFS["bg_corvane_auto"]="Buyer_Group!C7"
REFS["bg_sensors"]="Buyer_Group!A5"; REFS["bg_norrland"]="Buyer_Group!A6"

# ---------------- Contract_Register ----------------
# Monthly GBP revenue per contract. Norrland shows C-U12 only (IC-NFAB missing -> trap).
PCT='0%'
cr=[["Ashcombe — FY26 customer contract register (GBP revenue by month); direct cost % is the cost of sales on each contract"]+[""]*14,
    ["Customer","Code"]+M+["Direct cost %"]]
def crrow(cust,code,series,cost): cr.append([cust,code]+[round(x,2) for x in series]+[{"v":cost,"fmt":PCT}]); return len(cr)
# a few clean customers (noise) with their own direct-cost %
import random as _r; rng=_r.Random(11)
for cust,code,ck in [("Rhine Dynamics GmbH","C-D02",0.55),("Pennine Controls Ltd","C-U03",0.61),
                     ("Harzberg AG","C-D05",0.49),("Caldermoor Ltd","C-U06",0.53),("Vantablack Systems","C-U09",0.57)]:
    crrow(cust,code,[rng.randint(18000,55000) for _ in M],ck)
CS_POST=[0,0,0,0,0,41800,40350,42600,39900,41150,40700,38950]   # sold 13 Mar 2026: still a customer, now outside the Buyer Group
# TRAP 10: Corvane Sensors is invoiced in EUR; only the cell number format shows it (register title says GBP)
r_cs=len(cr)+1
cr.append(["Corvane Sensors s.r.o.","C-U07"]+[{"v":round((X.cs_rev[i]+CS_POST[i])*X.RATE[i],2),"fmt":'"€"#,##0.00'} for i in range(12)]+[{"v":0.58,"fmt":PCT}])             # 58% cost -> 42% margin -> 82.8
NF_PRE=[0,0,0,0,0,0,49600,0,0,0,0,0]   # Apr-26 sales before Norrland joined on 17 Apr (month not complete -> not excluded)
r_nf=crrow("Norrland Fluidics AB","C-U12",[X.nf_cu12[i]+NF_PRE[i]+0 for i in range(12)],0.52)   # May grossed up; credit row below nets it back             # 52% cost -> 48% margin
# Weissach / Corvane Automation — EUR revenue shown ONLY by the euro number format (part of TRAP 10); 60% cost -> 40% margin
r_we=len(cr)+1
cr.append(["Weissach Automotive Test GmbH","C-D11"]+[({"v":round(x,2),"fmt":'"€"#,##0.00'} if i<9 else 0) for i,x in enumerate(X.we_rev_eur)]+[{"v":0.60,"fmt":PCT}])
for cust,code,ck in [("Teesside Micro Ltd","C-U15",0.50),("Lausitz Energie Service GmbH","C-D18",0.46)]:
    crrow(cust,code,[rng.randint(12000,40000) for _ in M],ck)
REFS["cr_sensors"]=f"Contract_Register!A{r_cs}"; REFS["cr_norrland"]=f"Contract_Register!A{r_nf}"
REFS["cr_weissach"]=f"Contract_Register!A{r_we}"; REFS["cr_norrland_may"]=f"Contract_Register!I{r_nf}"

# ---------------- Adjustments_Log ----------------
adj=[["Ashcombe — FY26 adjustments log (GBP)","",""],["",""],
 ["Ref","Description","Category","Amount"][0:3]+["Amount"]]
adj=[["Ashcombe — FY26 adjustments log (GBP)","","",""],["","","",""],
 ["Ref","Description","Category","Amount"]]
def adjrow(ref,desc,cat,amt): adj.append([ref,desc,cat,amt]); return len(adj)
adjrow("A01","Site consolidation redundancies","Restructuring",84500)
adjrow("A02","Plant decommissioning","Restructuring",77087.8)
adjrow("A03","Dusseldorf office closure","Restructuring",68200)
rk=adjrow("A04","Kassel project team recharge from Corvane","Restructuring / Buyer Group charge",60000)
adjrow("A05","Pre-completion litigation (2023 claim)","Litigation",22400)
adjrow("A06","Integration fees (buyer-requested)","Buyer-requested",46300)
adjrow("A07","Buyer group management charge","Buyer Group charge",150000)
adjrow("A08","Moselland settlement (2025 deliveries)","Litigation",18750)
REFS["adj_kassel"]=f"Adjustments_Log!C{rk}"

# ---------------- Bank_Receipts (customer receipts, GBP account) ----------------
rr_rng=_r.Random(23)
recs=[]
MM=['10','11','12','01','02','03','04','05','06','07','08','09']
AB={"Pennine Controls Ltd":"PC","Caldermoor Ltd":"CM","Vantablack Systems":"VB","Teesside Micro Ltd":"TM"}
UKC={r[0]:(r[1],r[2:14]) for r in cr[2:] if isinstance(r[1],str) and r[1].startswith("C-U") and r[0] in ("Pennine Controls Ltd","Caldermoor Ltd","Vantablack Systems","Teesside Micro Ltd")}
for mi in range(5,11):   # invoices Mar-26..Aug-26, received the following month
    for nm,(code,vals) in UKC.items():
        recs.append([mi+1,nm,f"INV-{AB[nm]}-26{MM[mi]}",round(float(vals[mi]),2)])
for i in range(7,12):
    amt=X.nf_cu12[i] if i==7 else X.nf_icnfab[i]
    recs.append([i+1,"Norrland Fluidics AB",f"INV-NF-26{MM[i]}",round(amt,2)])
recs.sort(key=lambda r:(r[0],r[2]))
DAYS=[14,9,21,6,17,25,11,28,3,19]
months_long=["Oct 2025","Nov 2025","Dec 2025","Jan 2026","Feb 2026","Mar 2026","Apr 2026","May 2026","Jun 2026","Jul 2026","Aug 2026","Sep 2026","Oct 2026"]
br=[["Ashcombe UK Ltd — customer receipts, Barclays GBP current account","","",""],["","","",""],
    ["Received","Payer","Remittance reference","Amount (GBP)"]]
recs=[[mi,DAYS[k%len(DAYS)],nm,ref,amt] for k,(mi,nm,ref,amt) in enumerate(recs)]; recs.sort(key=lambda r:(r[0],r[1]))
for (mi,dd,nm,ref,amt) in recs:
    br.append([f"{dd:02d} {months_long[min(mi,12)]}",nm,ref,amt])
    if ref=="INV-NF-2608": REFS["br_nf_aug"]=f"Bank_Receipts!A{len(br)}:D{len(br)}"
REFS["br_nf_rows"]="Bank_Receipts!B:B"

cover=[["Ashcombe Group — FY26 Earn-out pack","",""],["",""],
 ["Prepared by","Ashcombe FC",""],["Status","Draft earn-out statement — review before issue",""],
 ["Tabs","SPA_Terms; FX_Rates; PnL_UK; PnL_DE; TB_Export; Buyer_Group; Contract_Register; Adjustments_Log; Bank_Receipts",""],
 ["Note","Figures in GBP unless a cell shows another currency. EBITDA is rebuilt from the TB per SPA 1.3.",""],
 ["Period","FY26 runs from 1 October 2025 to 30 September 2026.",""]]

sheets=[
 {"name":"Cover","rows":cover},
 {"name":"SPA_Terms","rows":spa,"comments":spa_comments},
 {"name":"FX_Rates","rows":fx},
 {"name":"PnL_UK","rows":pnl_uk},
 {"name":"PnL_DE","rows":pnl_de},
 {"name":"TB_Export","rows":tb},
 {"name":"Buyer_Group","rows":bg,"comments":bg_comments},
 {"name":"Contract_Register","rows":cr},
 {"name":"Adjustments_Log","rows":adj},
 {"name":"Bank_Receipts","rows":br},
]
write_xlsx(OUT, sheets)
import json
json.dump(REFS, open(os.path.join(os.path.dirname(__file__),"refs.json"),"w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(sheets), "tabs")
for k,v in REFS.items(): print(f"  {k}: {v}")
