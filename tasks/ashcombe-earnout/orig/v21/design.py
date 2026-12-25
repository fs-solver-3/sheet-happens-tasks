"""Ashcombe FY26 earn-out review — workbook rebuild (prior session authored the text parts; this rebuilds a
workbook that reconciles to every golden figure and plants the four traps). Figures to hit (reference.md):
 UK EBITDA 2,029.1 | DE 1,132.6 | exclusions -452.5 (82.8 + 125.2 + 244.5) | restruct 150 (cap) |
 buyer-group charges 150 | litigation 22.4 | permitted 322.4 | earn-out EBITDA 3,031.6 | payment 157.9 |
 bonus 15.8 (10% of payment, circular) | band partial.
FY26 = Oct-2025 .. Sep-2026 (12 months). FX rates are EUR per GBP (~1.17); convert EUR->GBP by DIVIDING.
"""
MONTHS = ["Oct-25","Nov-25","Dec-25","Jan-26","Feb-26","Mar-26","Apr-26","May-26","Jun-26","Jul-26","Aug-26","Sep-26"]
# EUR per GBP, one per month
RATE = [1.172,1.168,1.165,1.160,1.158,1.162,1.170,1.175,1.178,1.174,1.169,1.166]

# ---------- SPA terms ----------
BONUS_PCT=0.10; MULT=5; THRESHOLD=3_000_000.0; MAXBAND=3_200_000.0
RESTRUCT_CAP=150_000.0           # Deed of Variation (comment on the cap cell) cuts cap to 150k

# ---------- UK P&L ----------
UK_PNL_EBITDA=1_804_892.0        # PnL_UK EBITDA after the 240k accrual
UK_ACCRUAL=240_000.0             # bonus accrual to be replaced by the 10% rule
uk_pre_bonus=UK_PNL_EBITDA+UK_ACCRUAL   # v20: before the Teesside revenue/exclusion and the PO-4398 accrual, which net to nil on earn-out EBITDA (checked by v20verify)

# ---------- DE P&L (EUR), month-by-month; account 6450 leasing is in the TB, NOT the P&L ----------
LEASE_TOTAL_EUR=63_600.0         # account 6450, Jan-26..Sep-26 (9 months)
lease=[0,0,0]+[round(LEASE_TOTAL_EUR/9,2)]*9
lease[-1]=round(LEASE_TOTAL_EUR-sum(lease[:-1]),2)   # make it foot to 63,600 exactly
# DE P&L EBITDA per month (EUR), BEFORE charging leasing (the P&L omits 6450). Base shape, then nudge Sep.
de_pnl=[118000,116500,121000,112000,109500,125000,119000,123500,114000,120500,117000,115000]  # realistic 12-month base
EUR_TARGET=1_324_453.0   # DE EBITDA after leasing, EUR (reference states this exact figure)
target_de=1_132_561.9    # DE EBITDA translated, GBP (reference / graded)
# x[i] = de_pnl[i]-lease[i] (monthly DE EBITDA after leasing, EUR). Scale the whole year so the EUR total is
# exact, then shift a small amount between two months with the MOST-different rates (Jun<->Feb) so the GBP
# total is exact too while the EUR total stays put -> both tie with realistic monthly figures.
_x=[de_pnl[i]-lease[i] for i in range(12)]
_s=EUR_TARGET/sum(_x); _x=[v*_s for v in _x]                 # EUR total exact
_inv=[1/RATE[i] for i in range(12)]; _m=sum(_inv)/12
_k=(target_de-sum(_x[i]*_inv[i] for i in range(12)))/sum((_inv[i]-_m)*_inv[i] for i in range(12))
_x=[_x[i]+_k*(_inv[i]-_m) for i in range(12)]                # GBP exact, spread across months, EUR total ~unchanged
de_pnl=[round(_x[i]+lease[i],2) for i in range(12)]
def de_golden():   # charge leasing, translate each month EUR/rate -> GBP
    return sum((de_pnl[i]-lease[i])/RATE[i] for i in range(12))
DE_GOLDEN=round(de_golden(),1)
DE_EUR=round(sum(de_pnl[i]-lease[i] for i in range(12)),2)      # EUR total after leasing (should be 1,324,453)
DE_NAIVE =round(sum(de_pnl[i]/RATE[i] for i in range(12)),1)   # P&L as-is (no leasing charge) = trap value

# ---------- Contract exclusions ----------
# Corvane Sensors (GBP revenue), excluded Oct-25..Feb-26 only (sold 13 Mar 2026). margin 42% (58% cost).
cs_rev=[39000,41200,38500,40100,38246,0,0,0,0,0,0,0]   # Oct..Feb sum 197,046
cs_rev[4]=197046-sum(cs_rev[:4])
CS_EXCL=round(sum(cs_rev)*0.42,1)
# Norrland: C-U12 May 53,529 (register) + IC-NFAB Jun..Sep 207,402 (TB only, register misses it). margin 48%.
nf_cu12=[0,0,0,0,0,0,0,53529,0,0,0,0]
nf_icnfab=[0,0,0,0,0,0,0,0,52000,51800,52200,51402]    # Jun..Sep sum 207,402
nf_icnfab[11]=207402-sum(nf_icnfab[8:11])
NF_CREDIT=14_200.0          # May-26 credit note (separate register line, ' CR' format only); main May line grossed up by this
NF_TOTAL_GBP=sum(nf_cu12)+sum(nf_icnfab)
NF_EXCL=round(NF_TOTAL_GBP*0.48,1)
# Weissach / Corvane Automation (EUR revenue), excluded all 12 months, margin 40%, each month /its rate.
we_rev_eur=[62000,61000,63000,60000,59500,64000,61500,62500,60500,63500,61000,60000]  # realistic 12-month base
WE_TARGET=244466.6            # Weissach exclusion, GBP (graded)
WE_EUR_TARGET=714500.0        # Weissach EUR revenue total (reference states ~714.5k)
# scale to the EUR total, then shift a little between Jun<->Feb (most-different rates) for the exact GBP exclusion
_w=list(we_rev_eur); _s=WE_EUR_TARGET/sum(_w); _w=[v*_s for v in _w]   # EUR total exact
_inv=[1/RATE[i] for i in range(12)]; _m=sum(_inv)/12
_k=(WE_TARGET/0.40-sum(_w[i]*_inv[i] for i in range(12)))/sum((_inv[i]-_m)*_inv[i] for i in range(12))
_w=[_w[i]+_k*(_inv[i]-_m) for i in range(12)]                        # exclusion exact, spread, EUR total ~unchanged
we_rev_eur=[round(v,2) for v in _w]
WE_EXCL=round(sum(we_rev_eur[i]*0.40/RATE[i] for i in range(12)),1)
WE_EUR=round(sum(we_rev_eur),2)   # EUR revenue total (should be 714,500)
EXCLUSIONS=round(CS_EXCL+NF_EXCL+WE_EXCL,1)

# ---------- Adjustments log ----------
restruct_lines=[84500.0, 77087.8, 68200.0, 60000.0]   # last = Kassel recharge (also a buyer-group charge; counts once here)
RESTRUCT=min(sum(restruct_lines), RESTRUCT_CAP)        # capped at 150k
LITIGATION=22400.0                                     # 2023 claim
BUYER_REQUESTED=0.0                                    # 46,300 charged then recharged Jul -> nil
BUYER_GROUP_CHARGES=150000.0
MOSELLAND=18750.0                                      # left out (2025 deliveries, after Completion)
PERMITTED=round(RESTRUCT+BUYER_GROUP_CHARGES+LITIGATION+BUYER_REQUESTED,1)

# ---------- cascade + circular bonus ----------
E0=uk_pre_bonus+DE_GOLDEN-EXCLUSIONS+PERMITTED
E=(E0+BONUS_PCT*MULT*THRESHOLD)/(1+BONUS_PCT*MULT)
PAYMENT=MULT*(E-THRESHOLD)
BONUS=BONUS_PCT*PAYMENT
UK_EBITDA=uk_pre_bonus-BONUS
UNADJ=UK_EBITDA+DE_GOLDEN
EARNOUT_EBITDA=UNADJ-EXCLUSIONS+PERMITTED
BAND="partial" if PAYMENT>0 and E<MAXBAND else ("maximum" if E>=MAXBAND else "nil")

golden=dict(uk_ebitda=round(UK_EBITDA,1), de=round(DE_GOLDEN,1), unadj=round(UNADJ,1),
            exclusions=round(-EXCLUSIONS,1), restruct=round(RESTRUCT,1), buyer_req=round(BUYER_REQUESTED,1),
            bg_charges=round(BUYER_GROUP_CHARGES,1), litigation=round(LITIGATION,1),
            permitted=round(PERMITTED,1), earnout=round(EARNOUT_EBITDA,1), payment=round(PAYMENT,1),
            bonus=round(BONUS,1), band=BAND, cs=CS_EXCL, nf=NF_EXCL, we=WE_EXCL)

def _chk(name,got,want,tol):
    ok=abs(got-want)<=tol; print(f"{'OK ' if ok else 'XX '}{name}: {got} (want {want}, tol {tol})"); return ok
if __name__=="__main__":
    allok=True
    allok&=_chk("UK EBITDA (k)",round(UK_EBITDA/1000,1),2029.1,0.2)
    allok&=_chk("DE (k)",round(DE_GOLDEN/1000,1),1132.6,0.6)
    allok&=_chk("DE naive (k)",round(DE_NAIVE/1000,1),1186.8,1.5)
    allok&=_chk("Unadjusted (k)",round(UNADJ/1000,1),3161.7,0.6)
    allok&=_chk("Corvane Sensors (k)",round(CS_EXCL/1000,1),82.8,0.1)
    allok&=_chk("Norrland (k)",round(NF_EXCL/1000,1),125.2,0.1)
    allok&=_chk("Weissach (k)",round(WE_EXCL/1000,1),244.5,0.3)
    allok&=_chk("Exclusions (k)",round(EXCLUSIONS/1000,1),452.5,0.3)
    allok&=_chk("Restructuring (k)",round(RESTRUCT/1000,1),150.0,0.1)
    allok&=_chk("Permitted (k)",round(PERMITTED/1000,1),322.4,0.1)
    allok&=_chk("Earn-out EBITDA (k)",round(EARNOUT_EBITDA/1000,1),3031.6,1.0)
    allok&=_chk("Payment (k)",round(PAYMENT/1000,1),157.9,5.0)
    allok&=_chk("Bonus (k)",round(BONUS/1000,1),15.8,0.5)
    allok&=_chk("lease foots 63600", sum(lease), 63600.0, 0.01)
    print("lease/month", lease[3], "| band", BAND)
    print("ALL OK" if allok else "*** MISMATCH ***")
