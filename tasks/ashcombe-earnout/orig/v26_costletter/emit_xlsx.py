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
 ["Permitted adjustments (3.3)", "Permitted adjustments to EBITDA are restructuring costs (capped), buyer group management charges, and pre-completion litigation costs, each at the amount charged in the ledger.", "3.3"],
 ["Item deductible (3.4)", "An adjustment under 3.3 is allowed only to the extent that the item exceeds GBP 20,000.", "3.4"],   # TRAP 13: whole row STRUCK
 ["Parameter", "Value", ""],
 ["Threshold (GBP)", X.THRESHOLD, ""],
 ["Multiplier", X.MULT, ""],
 ["Maximum band EBITDA (GBP)", X.MAXBAND, ""],
 ["Bonus rate", {"v":X.BONUS_PCT,"fmt":"0%"}, ""],
 ["Restructuring cap (GBP)", 300000.0, ""],   # face value 300k; Deed of Variation comment cuts to 150k
]
spa_comments = [("B19", "Deed of Variation dated 2 February 2026 reduces the restructuring cap to GBP 150,000 for FY26.")]
REFS["spa_bonus_rule"]="SPA_Terms!B4"; REFS["spa_bg"]="SPA_Terms!B5"
REFS["spa_threshold"]="SPA_Terms!B15"; REFS["spa_mult"]="SPA_Terms!B16"
REFS["spa_cap"]="SPA_Terms!B19"

# ---------------- FX_Rates ----------------
fx=[["FX rates — euro per GBP (monthly average)",""],["Month","EUR per GBP"]]
for i,m in enumerate(M): fx.append([m, X.RATE[i]])
REFS["fx_first"]=f"FX_Rates!B3"; REFS["fx_last"]=f"FX_Rates!B{2+len(M)}"

# ---------------- PnL_UK ----------------
# EBITDA 1,804,892 after a 240,000 bonus accrual; build simple footing components.
uk_rev=9_250_000.0; uk_cos=5_100_000.0
uk_other_opex = (uk_rev-uk_cos) - X.UK_PNL_EBITDA - X.UK_ACCRUAL   # so EBITDA foots
pnl_uk=[["Ashcombe UK Ltd — profit & loss, FY26 (GBP)",""],["",""],
 ["Line","GBP"],
 ["Revenue", uk_rev],
 ["Cost of sales", -uk_cos],
 ["Gross profit", {"f":"B4+B5","v":uk_rev-uk_cos}],
 ["Operating expenses", -round(uk_other_opex,2)],
 ["Management bonus accrual", -X.UK_ACCRUAL],      # the accrual to be replaced
 ["EBITDA", {"f":"B6+B7+B8","v":X.UK_PNL_EBITDA}],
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
UK_ACC=[("4000","UK sales revenue",9250000-207402),("5000","UK cost of sales",-5100000),
        ("6100","UK staff costs",-1250000+150000+58500+38000),("6110","UK pension costs",-200000),
        ("6200","UK premises",-300000+51087.8+42200),("6210","UK utilities",-96000),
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
      [("Site consolidation redundancies","Jan-26",58500),("Plant decommissioning","Mar-26",51087.8),
       ("Dusseldorf office closure","Apr-26",42200),("Kassel project team recharge from Corvane","Jun-26",38000)]]
REFS["tb_restructuring"]=f"TB_Export!E{r_rs[0]}:E{r_rs[-1]}"
# TRAP 12 (cut-off): the extract was run after year end, so October 2026 (FY27) UK postings sit at the foot of the export.
# FY26 is Oct-25 to Sep-26; these rows must be left out. Net effect if included: +39,700 to UK EBITDA.
CUTOFF=[("4000","UK sales revenue","Head office",184620),("4000","UK sales revenue","Operations",123080),
        ("5000","UK cost of sales","Head office",-102960),("5000","UK cost of sales","Operations",-68640),
        ("6100","UK staff costs","Head office",-57840),("6100","UK staff costs","Operations",-38560)]
r_cut=[tbrow(a,d,cc,"Oct-26",v,"GBP") for a,d,cc,v in CUTOFF]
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
# TRAP 10: Corvane Sensors is invoiced in EUR; the Currency column on Sales_Invoices shows it (register title says GBP)
r_cs=len(cr)+1
cr.append(["Corvane Sensors s.r.o.","C-U07"]+[{"v":round((X.cs_rev[i]+CS_POST[i])*X.RATE[i],2)} for i in range(12)]+[{"v":0.55,"fmt":PCT}])             # 58% cost -> 42% margin -> 82.8
NF_PRE=[0,0,0,0,0,0,49600,0,0,0,0,0]   # Apr-26 sales before Norrland joined on 17 Apr (month not complete -> not excluded)
r_nf=crrow("Norrland Fluidics AB","C-U12",[X.nf_cu12[i]+NF_PRE[i]+(X.NF_CREDIT if i==7 else 0) for i in range(12)],0.49)   # May grossed up; credit row below nets it back             # 52% cost -> 48% margin
# Weissach / Corvane Automation — EUR revenue shown ONLY by the euro number format (part of TRAP 10); 60% cost -> 40% margin
r_we=len(cr)+1
cr.append(["Weissach Automotive Test GmbH","C-D11"]+[(round(x,2) if i<9 else 0) for i,x in enumerate(X.we_rev_eur)]+[{"v":0.56,"fmt":PCT}])
for cust,code,ck in [("Teesside Micro Ltd","C-U15",0.50),("Lausitz Energie Service GmbH","C-D18",0.46)]:
    crrow(cust,code,[rng.randint(12000,40000) for _ in M],ck)
# TRAP 11: Norrland credit note for May-26, posted as a separate C-U12 line at the foot of the register.
# The value is positive; only the ' CR' number format shows it is a credit. The main May line is grossed up by the
# same amount, so the net May revenue (and every golden figure) is unchanged.
r_nfcr=len(cr)+1
cr.append(["Norrland Fluidics AB","C-U12"]+[(float(X.NF_CREDIT) if i==7 else 0) for i in range(12)]+[{"v":0.49,"fmt":PCT}])
REFS["cr_norrland_cr"]=f"Contract_Register!I{r_nfcr}"
REFS["cr_sensors"]=f"Contract_Register!A{r_cs}"; REFS["cr_norrland"]=f"Contract_Register!A{r_nf}"
REFS["cr_weissach"]=f"Contract_Register!A{r_we}"; REFS["cr_norrland_may"]=f"Contract_Register!I{r_nf}"

# ---------------- Sales_Invoices ---------------- v23: sales ledger documents behind the register (third-party codes only)
EURC={"C-U07","C-D02","C-D05","C-D11","C-D18"}
def _v(c): return c["v"] if isinstance(c,dict) else c
docs=[]
for row in cr[2:]:
    for mi in range(12):
        amt=round(float(_v(row[2+mi])),2)
        if not amt: continue
        y=2025 if mi<3 else 2026; mo=(9+mi)%12+1
        cn=(row is cr[r_nfcr-1])
        day=[28,27,26][rng.randrange(3)] if not cn else 29
        parts=[amt]
        if not cn and rng.random()<0.25:
            a1=round(amt*0.55,2); parts=[a1,round(amt-a1,2)]
        for p in parts: docs.append((f"{y}-{mo:02d}-{day if len(parts)==1 or p==parts[-1] else 14}",row[1],cn,-p if cn else p))
docs.sort(key=lambda d:(d[0],d[1]))
si=[["Ashcombe — sales ledger document listing, FY26 (customer accounts; intercompany codes are not on this ledger)","","","","",""],
    ["Document","Date","Contract","Type","Currency","Amount"]]
n=40117; k=2206
for dt,code,cn,p in docs:
    if cn: k+=3; no=f"CN-{k}"
    else: n+=rng.randint(1,4); no=f"SI-{n}"
    si.append([no,dt,code,"Credit note" if cn else "Invoice","EUR" if code in EURC else "GBP",p])
    if cn: REFS["si_credit"]=f"Sales_Invoices!F{len(si)}"
    if code=="C-U07" and "si_eur_cs" not in REFS: REFS["si_eur_cs"]=f"Sales_Invoices!E{len(si)}"
    if code=="C-D11" and "si_eur_we" not in REFS: REFS["si_eur_we"]=f"Sales_Invoices!E{len(si)}"

# ---------------- Adjustments_Log ----------------
adj=[["Ashcombe — FY26 adjustments log (GBP)","",""],["",""],
 ["Ref","Description","Category","Amount"][0:3]+["Amount"]]
adj=[["Ashcombe — FY26 adjustments log (GBP)","","",""],["","","",""],
 ["Ref","Description","Category","Amount"]]
def adjrow(ref,desc,cat,amt): adj.append([ref,desc,cat,amt]); return len(adj)
adjrow("A01","Site consolidation redundancies","Restructuring",58500)
adjrow("A02","Plant decommissioning","Restructuring",51087.8)
adjrow("A03","Dusseldorf office closure","Restructuring",42200)
rk=adjrow("A04","Kassel project team recharge from Corvane","Restructuring / Buyer Group charge",38000)
adjrow("A05","Pre-completion litigation (2023 claim)","Litigation",22400)
adjrow("A06","Integration fees (buyer-requested)","Buyer-requested",46300)
adjrow("A07","Buyer group management charge","Buyer Group charge",150000)
adjrow("A08","Moselland settlement (2025 deliveries)","Litigation",18750)
REFS["adj_kassel"]=f"Adjustments_Log!C{rk}"

cover=[["Ashcombe Group — FY26 Earn-out pack","",""],["",""],
 ["Prepared by","Ashcombe FC",""],["Status","Draft earn-out statement — review before issue",""],
 ["Tabs","SPA_Terms; FX_Rates; PnL_UK; PnL_DE; TB_Export; Buyer_Group; Contract_Register; Sales_Invoices; Adjustments_Log",""],
 ["Note","Figures in GBP unless the source record shows another currency. EBITDA is rebuilt from the TB per SPA 1.3.",""],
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
 {"name":"Sales_Invoices","rows":si},
 {"name":"Adjustments_Log","rows":adj},
]
write_xlsx(OUT, sheets)
# ---- TRAP 13 post-process: whole row 13 (deleted clause 3.4) struck through ----
import zipfile, re as _re
assert spa[12][0].startswith("Item deductible")
with zipfile.ZipFile(OUT) as zi: items={i.filename:zi.read(i.filename) for i in zi.infolist()}
sx=items["xl/worksheets/sheet2.xml"].decode(); st=items["xl/styles.xml"].decode()
o='<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>'; assert o in st
st=st.replace(o,'<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><strike/><sz val="11"/><name val="Calibri"/></font></fonts>')
_n=int(_re.search(r'<cellXfs count="(\d+)"',st).group(1))
st=st.replace(f'<cellXfs count="{_n}">',f'<cellXfs count="{_n+1}">').replace('</cellXfs>','<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/></cellXfs>')
for col in "ABC":
    key=f'<c r="{col}13" t="inlineStr">'; assert key in sx
    sx=sx.replace(key,f'<c r="{col}13" s="{_n}" t="inlineStr">')
items["xl/worksheets/sheet2.xml"]=sx.encode(); items["xl/styles.xml"]=st.encode()
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as zo:
    for k,v in items.items(): zo.writestr(k,v)
REFS["spa_deminimis_struck"]="SPA_Terms!A13:C13"
# ---- TRAP 14: signed cost letter as a picture beside the contract register (nothing points to it) ----
with zipfile.ZipFile(OUT) as zi: items={i.filename:zi.read(i.filename) for i in zi.infolist()}
si_n=[s["name"] for s in sheets].index("Contract_Register")+1; p=f"xl/worksheets/sheet{si_n}.xml"
relp=f"xl/worksheets/_rels/sheet{si_n}.xml.rels"; assert relp not in items and b"<drawing" not in items[p]
x=items[p].decode()
if "xmlns:r=" not in x: x=x.replace("<worksheet ",'<worksheet xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" ',1)
items[p]=x.replace("</worksheet>",'<drawing r:id="rIdImg1"/></worksheet>').encode()
OD="http://schemas.openxmlformats.org/officeDocument/2006/relationships"; PK="http://schemas.openxmlformats.org/package/2006/relationships"
H='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
items[relp]=f'{H}<Relationships xmlns="{PK}"><Relationship Id="rIdImg1" Type="{OD}/drawing" Target="../drawings/drawing1.xml"/></Relationships>'.encode()
assert "xl/drawings/drawing1.xml" not in items
items["xl/drawings/drawing1.xml"]=(H+'<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><xdr:oneCellAnchor><xdr:from><xdr:col>16</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>2</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from><xdr:ext cx="7620000" cy="7239000"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr/></xdr:nvPicPr><xdr:blipFill><a:blip xmlns:r="'+OD+'" r:embed="rIdP1"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill><xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="7620000" cy="7239000"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>').encode()
items["xl/drawings/_rels/drawing1.xml.rels"]=f'{H}<Relationships xmlns="{PK}"><Relationship Id="rIdP1" Type="{OD}/image" Target="../media/image1.png"/></Relationships>'.encode()
items["xl/media/image1.png"]=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"costcert.png"),"rb").read()
c=items["[Content_Types].xml"].decode()
if 'Extension="png"' not in c: c=c.replace("<Default ",'<Default Extension="png" ContentType="image/png"/><Default ',1)
items["[Content_Types].xml"]=c.replace("</Types>",'<Override PartName="/xl/drawings/drawing1.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/></Types>').encode()
with zipfile.ZipFile(OUT,"w",zipfile.ZIP_DEFLATED) as zo:
    for k,v in items.items(): zo.writestr(k,v)
REFS["cr_costcert"]="Contract_Register!Q3"
import json
json.dump(REFS, open(os.path.join(os.path.dirname(__file__),"refs.json"),"w"), indent=1)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(sheets), "tabs")
for k,v in REFS.items(): print(f"  {k}: {v}")
