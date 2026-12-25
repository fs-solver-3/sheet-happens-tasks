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
 ["EBITDA (1.3)", "Revenue less cost of sales less operating expenses, rebuilt from the trial balance under UK GAAP (FRS 102). Charged with the Management Bonus set by 4.5 in place of any bonus accrual in the ledger.", "1.3"],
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
UP=151_940.5-24_600.0-12_360.0   # v20: 4th contract exclusion less the accrual correction
uk_rev=9_250_000.0+UP; uk_cos=5_100_000.0
uk_other_opex = (uk_rev-uk_cos) - (X.UK_PNL_EBITDA+UP) - X.UK_ACCRUAL   # so EBITDA foots
pnl_uk=[["Ashcombe UK Ltd — profit & loss, FY26 (GBP)",""],["",""],
 ["Line","GBP"],
 ["Revenue", uk_rev],
 ["Cost of sales", -uk_cos],
 ["Gross profit", {"f":"B4+B5","v":uk_rev-uk_cos}],
 ["Operating expenses", -round(uk_other_opex,2)],
 ["Management bonus accrual", -X.UK_ACCRUAL],      # the accrual to be replaced
 ["EBITDA", {"f":"B6+B7+B8","v":X.UK_PNL_EBITDA+UP}],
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
tb=[["Ashcombe Group — trial balance export, FY26 (monthly movements by account and cost centre)","","","","",""],
    ["Account","Description","Cost centre","Month","Amount","Currency"]]
def tbrow(acct,desc,cc,month,amt,ccy): tb.append([acct,desc,cc,month,round(amt,2),ccy]); return len(tb)
def split_account(code,desc,ccy,annual,ccs):
    base=annual/12.0
    ma=[base+rtb.uniform(-abs(base)*0.12,abs(base)*0.12) for _ in range(11)]
    ma.append(annual-sum(ma))                 # last month absorbs remainder -> exact annual total
    for mi,m in enumerate(M):
        a1=round(ma[mi]*0.6,2); a2=round(ma[mi]-a1,2)
        tbrow(code,desc,ccs[0],m,a1,ccy); tbrow(code,desc,ccs[1],m,a2,ccy)
UK_CC=["Head office","Operations"]; DE_CC=["Werk Kassel","Vertrieb"]
UK_ACC=[("4000","UK sales revenue",9250000+UP-207402),("5000","UK cost of sales",-5100000),
        ("6100","UK staff costs",-1250000+150000+84500+60000),("6110","UK pension costs",-200000),
        ("6200","UK premises",-300000+77087.8+68200),("6210","UK utilities",-96000),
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
for i in range(8,12):
    if X.nf_icnfab[i]>0:
        rr=tbrow("IC-NFAB","Intercompany sales - NFAB, supply agreement 14-Mar-23","Sales",M[i],round(X.nf_icnfab[i],2),"GBP"); r_icnfab.append(rr)
REFS["tb_icnfab"]=f"TB_Export!A{r_icnfab[0]}"; REFS["tb_icnfab_amt"]=f"TB_Export!E{r_icnfab[0]}"
# TRAP 9: Corvane Automation (ex-Weissach) Jul-26..Sep-26 sales moved to intercompany code IC-CAG (EUR) — register stops at Jun-26
r_iccag=[]
for i in range(9,12):
    rr=tbrow("IC-CAG","Intercompany sales - CAG, services agreement 02-Jul-21","Vertrieb",M[i],X.we_rev_eur[i],"EUR"); r_iccag.append(rr)
r_lit=tbrow("6910","Legal costs - 2023 claim (pre-completion)","Head office","Nov-25",-22400,"GBP"); REFS["tb_litigation"]=f"TB_Export!E{r_lit}"
r_bgc=tbrow("6380","Corvane group management charge (FY26)","Head office","Sep-26",-150000,"GBP"); REFS["tb_bgcharge"]=f"TB_Export!E{r_bgc}"
# Restructuring costs claimed in Adjustments_Log A01-A04, charged in the UK ledger (carved out of 6100/6200, totals unchanged)
r_rs=[tbrow("6700",d,"Head office",m,-v,"GBP") for d,m,v in
      [("Site consolidation redundancies","Jan-26",84500),("Plant decommissioning","Mar-26",77087.8),
       ("Dusseldorf office closure","Apr-26",68200),("Kassel project team recharge from Corvane","Jun-26",60000)]]
REFS["tb_restructuring"]=f"TB_Export!E{r_rs[0]}:E{r_rs[-1]}"
# TRAP 12 (cut-off): the extract was run after year end, so October 2026 (FY27) UK postings sit at the foot of the export.
# FY26 is Oct-25 to Sep-26; these rows must be left out. Net effect if included: +39,700 to UK EBITDA.
CUTOFF=[("4000","UK sales revenue","Head office",184620),("4000","UK sales revenue","Operations",123080),
        ("IC-NFAB","Intercompany sales - NFAB, supply agreement 14-Mar-23","Sales",50600),
        ("5000","UK cost of sales","Head office",-102960),("5000","UK cost of sales","Operations",-68640),
        ("6100","UK staff costs","Head office",-57840),("6100","UK staff costs","Operations",-38560)]
r_cut=[tbrow(a,d,cc,"Oct-26",v,"GBP") for a,d,cc,v in CUTOFF]   # v16: includes an Oct-26 IC-NFAB sale (FY27) so a cut-off miss also hits the Norrland exclusion
REFS["tb_cutoff"]=f"TB_Export!D{r_cut[0]}:D{r_cut[-1]}"
REFS["tb_iccag"]=f"TB_Export!A{r_iccag[0]}"; REFS["tb_iccag_amt"]=f"TB_Export!E{r_iccag[0]}:E{r_iccag[-1]}"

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
BGNO={"Corvane Holdings plc":("04471902","GB 791 4402 18"),"Corvane Sensors s.r.o.":("27183344","CZ27183344"),"Norrland Fluidics AB":("556718-2204","SE556718220401"),
 "Corvane Automation GmbH":("HRB 73518","DE268114073"),"Lausitz Energie Service GmbH":("HRB 11207","DE301775420"),"Corvane Logistics Ltd":("06418277","GB 918 2745 06")}
bg=[(list(r)+["",""]) if r[0] not in BGNO else list(r)+list(BGNO[r[0]]) for r in bg]
for r in bg:
    if r[0]=="Company": r[-2:]=["Company no.","VAT no."]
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


# ---------------- Customer_Master ----------------
_c=_r.Random(77)
CM=[("C-D02","Rhine Dynamics GmbH","HRB 50933","DE811204518"),("C-D05","Harzberg AG","HRB 20418","DE114206733"),("C-D11","Weissach Automotive Test GmbH","HRB 73518","DE268114073"),
 ("C-D18","Lausitz Energie Service GmbH","HRB 11207","DE301775420"),("C-U03","Pennine Controls Ltd","02988145","GB 604 1183 52"),("C-U06","Caldermoor Ltd","03617720","GB 712 9036 41"),
 ("C-U07","Corvane Sensors s.r.o.","27183344","CZ27183344"),("C-U09","Vantablack Systems","05120366","GB 840 2217 65"),("C-U12","Norrland Fluidics AB","556718-2204","SE556718220401"),("C-U15","Teesside Micro Ltd","06418277","GB 918 2745 06")]
for k,n in enumerate(["Alder Pumps Ltd","Brigg Instruments Ltd","Colne Valley Foods Ltd","Dunmore Packaging Ltd","Eskdale Water Ltd","Farndale Motors Ltd","Garstang Textiles Ltd","Holme Printing Ltd","Irwell Plastics Ltd","Kirkby Forge Ltd","Lune Aerospace Ltd","Marske Marine Ltd","Nidd Optics Ltd","Ouse Ceramics Ltd","Pickering Glass Ltd","Ribble Cranes Ltd","Swale Robotics Ltd","Tarn Bearings Ltd"]):
    CM.append((f"C-U{20+k}",n,f"0{_c.randint(1500000,9899999)}",f"GB {_c.randint(600,990)} {_c.randint(1000,9999)} {_c.randint(10,97)}"))
for k,n in enumerate(["Bergwerk Pumpen GmbH","Donau Messtechnik GmbH","Eifel Antriebe GmbH","Fulda Hydraulik GmbH","Isar Sensorik GmbH","Neckar Getriebe GmbH"]):
    CM.append((f"C-D{21+k}",n,f"HRB {_c.randint(10000,99999)}",f"DE{_c.randint(110000000,320000000)}"))
CM.sort(key=lambda r:r[1])
cmrows=[["Ashcombe — customer master, extracted 6 October 2026","","","",""],["Code","Customer","Company no.","VAT no.","Terms"]]
for code,n,no,v in CM:
    cmrows.append([code,n,no,v,_c.choice(["30 days","45 days","60 days"])])
    if code=="C-U15": REFS["cm_teesside"]=f"Customer_Master!C{len(cmrows)}"
# ---------------- Purchase_Ledger (UK cost of sales 5000, FY26): ties to TB by month and cost centre ----------------
_p=_r.Random(4471)
SUP=["Alvaston Castings Ltd","Brookhey Metals Ltd","Carr Vale Electronics Ltd","Denholme Fasteners Ltd","Elland Bearings Ltd","Firth Polymers Ltd","Gomersal Tooling Ltd","Hebble Wire Ltd"]
pl=[]; po=4400; grn=33010; inv=[1]
def ino(s): inv[0]+=_p.randint(1,9); return f"{''.join(w[0] for w in s.split()[:2])}-{26000+inv[0]}"
tbc={(r[2],r[3]):r[4] for r in tb if r[0]=="5000" and r[1]=="UK cost of sales" and r[3] in M}
mv={k:[] for k in tbc}   # (type,supplier,doc,po,grn,amount)
for ci,cc in enumerate(UK_CC):
    for mi,m in enumerate(M):
        if mi==0:
            for _ in range(2):
                po+=1; grn+=1; s=_p.choice(SUP); a=round(_p.uniform(9000,26000),2); d=round(a*_p.uniform(0.97,1.03),2)
                mv[(cc,m)]+= [("REV",s,"Reverse Sep-25 accrual",f"PO-{po}",f"GRN {grn}",-a),("INV",s,ino(s),f"PO-{po}",f"GRN {grn}",d)]
        for _ in range(2 if ci==0 else 1):
            po+=1; grn+=1; s=_p.choice(SUP); a=round(_p.uniform(9000,26000),2)
            mv[(cc,m)].append(("ACC",s,"Goods received accrual",f"PO-{po}",f"GRN {grn}",a))
            if mi<11:
                d=round(a*_p.uniform(0.97,1.03),2); lag=1 if (mi>9 or _p.random()<0.75) else 2
                mv[(cc,M[mi+lag])]+= [("REV",s,f"Reverse {m} accrual",f"PO-{po}",f"GRN {grn}",-a),("INV",s,ino(s),f"PO-{po}",f"GRN {grn}",d)]
# TRAP: accrual never reversed; invoice booked in Apr-26 under another cost centre and as one line
for g,a in zip((33007,33008,33009),(9640.0,8215.0,6745.0)):
    mv[("Operations","Feb-26")].append(("ACC","Denholme Fasteners Ltd","Goods received accrual","PO-4398",f"GRN {g}",a))
mv[("Head office","Apr-26")].append(("INV","Denholme Fasteners Ltd",ino("Denholme Fasteners Ltd"),"PO-4398","GRN 33007-33009",25180.0))
# Supplier credit notes: seven posted as negatives, one (Firth Polymers, May-26) keyed without its minus sign
_q=_r.Random(19); CRN_BAD=6180.0
for k,(cc,m,s,a) in enumerate([("Head office","Nov-25","Alvaston Castings Ltd",4215.6),("Operations","Dec-25","Hebble Wire Ltd",2860.0),("Head office","Jan-26","Elland Bearings Ltd",7340.25),("Operations","Mar-26","Firth Polymers Ltd",3975.0),
      ("Head office","May-26","Firth Polymers Ltd",CRN_BAD),("Head office","Jun-26","Carr Vale Electronics Ltd",5120.4),("Operations","Jul-26","Brookhey Metals Ltd",6645.0),("Head office","Aug-26","Gomersal Tooling Ltd",4480.9)]):
    po+=1; grn+=1; o=f"PO-{po}"; g=f"GRN {grn}"; i0=ino(s); gross=round(a*_q.uniform(3.1,4.6),2)
    pm=M[M.index(m)-1]
    mv[(cc,pm)].append(("INV",s,i0,o,g,gross))
    bad=(a==CRN_BAD)
    mv[(cc,m)].append(("CRN",s,f"Goods returned, {i0}",o,g,a if bad else -a))
PLR=[["Ashcombe UK Ltd — purchase ledger, account 5000 cost of sales, FY26 (GBP)"]+[""]*7,["Month","Cost centre","Type","Supplier","Document","Order","Goods received","Amount"]]
for m in M:
    for cc in UK_CC:
        L=mv[(cc,m)]; need=round(-tbc[(cc,m)]-sum(x[5] for x in L),2); k=5 if cc=="Head office" else 3; w=[_p.uniform(0.7,1.3) for _ in range(k)]; parts=[round(need*x/sum(w),2) for x in w]; parts[-1]=round(need-sum(parts[:-1]),2)
        for q in parts:
            assert q>0; s=_p.choice(SUP); po+=1; grn+=1; L.append(("INV",s,ino(s),f"PO-{po}",f"GRN {grn}",q))
        _p.shuffle(L)
        for ty,s,d,o,gr,x in L:
            PLR.append([m,cc,ty,s,d,o,gr,x])
            if ty=="CRN" and x>0: REFS["pl_crn"]=f"Purchase_Ledger!H{len(PLR)}"; REFS["pl_crn_doc"]=d
            if o=="PO-4398":
                REFS.setdefault("pl_dup",[]).append(f"Purchase_Ledger!H{len(PLR)} {ty}")
assert all(abs(sum(r[7] for r in PLR[2:] if r[0]==m and r[1]==cc)+tbc[(cc,m)])<0.005 for (cc,m) in tbc)
CLX=sum(r[2+k] for r in cr if r[0]=="Teesside Micro Ltd" for k in range(12))*0.5
print("Teesside exclusion",CLX)
cover=[["Ashcombe Group — FY26 Earn-out pack","",""],["",""],
 ["Prepared by","Ashcombe FC",""],["Status","Draft earn-out statement — review before issue",""],
 ["Tabs","SPA_Terms; FX_Rates; PnL_UK; PnL_DE; TB_Export; Buyer_Group; Contract_Register; Adjustments_Log; Customer_Master; Purchase_Ledger",""],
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
 {"name":"Customer_Master","rows":cmrows},
 {"name":"Purchase_Ledger","rows":PLR},
]
write_xlsx(OUT, sheets)
import json
json.dump(REFS, open(os.path.join(os.path.dirname(__file__),"refs.json"),"w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(sheets), "tabs")
for k,v in REFS.items(): print(f"  {k}: {v}")
