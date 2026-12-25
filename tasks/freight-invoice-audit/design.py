"""Harborne Logistics carrier-invoice audit — PER-ITEM DENSE reconciliation (Logistics).
Evidence-based design (after 10 model checks): the models slip most on MANY INDEPENDENT per-item
judgments that each need CROSS-TAB reconciliation; aggregating or intricate single-chain reasoning they ace.
So: ~22 consignments, deliverable is ONE ROW PER CONSIGNMENT (not aggregates), VERY HIGH trap density,
and every consignment requires checking four tabs (Despatch status, POD signed pallets, Contract rate +
cell comment, hidden Rebates).

Trap TYPES (each a rubric trap, scattered, multiple instances):
  1. Marrick Stores negotiated 70.00/pallet — CELL COMMENT on Contract (overrides zone C 95).
  2. Crompton Retail 10% freight rebate — HIDDEN 'Rebates' sheet.
  3. Cancelled in despatch, no POD, but invoiced — pay nil.
  4. Re-keyed duplicate (same consignment note as an earlier line) — pay once.
  5. POD signed FEWER pallets than invoiced — pay on pallets signed, not invoiced.
"""
ZONE_RATE = {"A": 62.0, "B": 78.0, "C": 95.0}
FUEL = 0.09
NEG = {"Marrick Stores": 70.0}
REBATE = {"Crompton Retail": 0.10}

# consignee -> zone
Z = {"Oakleigh Tiles":"A","Marrick Stores":"C","Pemberton DIY":"B","Hartwell Homeware":"B",
     "Beckford Supplies":"C","Crompton Retail":"A","Aldergate Trade":"A","Brindle & Co":"B"}

# (id, consignee, cn, despatch_pallets, pod_pallets(None=cancelled/no POD), status, dup_of, trap)
# trap in {None,'neg','rebate','cancelled','dup','short'}
C = [
 ("CONS-01","Oakleigh Tiles","CN-801",10,10,"ok",None,None),
 ("CONS-02","Marrick Stores","CN-802",8,8,"ok",None,"neg"),
 ("CONS-03","Pemberton DIY","CN-803",12,12,"ok",None,None),
 ("CONS-04","Crompton Retail","CN-804",15,15,"ok",None,"rebate"),
 ("CONS-05","Beckford Supplies","CN-805",6,None,"cancelled",None,"cancelled"),
 ("CONS-06","Hartwell Homeware","CN-806",9,9,"ok",None,None),
 ("CONS-07","Marrick Stores","CN-807",11,11,"ok",None,"neg"),
 ("CONS-08","Aldergate Trade","CN-808",5,5,"ok",None,None),
 ("CONS-09","Crompton Retail","CN-809",20,20,"ok",None,"rebate"),
 ("CONS-10","Pemberton DIY","CN-803",12,12,"ok","CONS-03","dup"),      # dup of CONS-03 (same CN)
 ("CONS-11","Brindle & Co","CN-811",7,7,"ok",None,None),
 ("CONS-12","Marrick Stores","CN-812",9,9,"ok",None,"neg"),
 ("CONS-13","Beckford Supplies","CN-813",14,None,"cancelled",None,"cancelled"),
 ("CONS-14","Crompton Retail","CN-814",8,8,"ok",None,"rebate"),
 ("CONS-15","Oakleigh Tiles","CN-815",13,13,"ok",None,None),
 ("CONS-16","Hartwell Homeware","CN-816",6,6,"ok",None,None),
 ("CONS-17","Marrick Stores","CN-817",10,10,"ok",None,"neg"),
 ("CONS-18","Aldergate Trade","CN-808",5,5,"ok","CONS-08","dup"),      # dup of CONS-08
 ("CONS-19","Crompton Retail","CN-819",12,12,"ok",None,"rebate"),
 ("CONS-20","Pemberton DIY","CN-820",9,None,"cancelled",None,"cancelled"),
 ("CONS-21","Brindle & Co","CN-821",16,13,"ok",None,"short"),
 ("CONS-22","Oakleigh Tiles","CN-822",8,8,"ok",None,None),
]

def rate(name): return NEG.get(name, ZONE_RATE[Z[name]])
def pod_pallets(c):
    _,name,cn,desp,pod,status,dup,trap=c
    return pod
def payable(c):
    cid,name,cn,desp,pod,status,dup,trap=c
    if status=="cancelled" or dup: return 0.0
    p = pod if pod is not None else desp
    freight = p * rate(name)
    if name in REBATE: freight *= (1-REBATE[name])
    return round(freight*(1+FUEL),2)
def pallets_paid(c):
    cid,name,cn,desp,pod,status,dup,trap=c
    if status=="cancelled" or dup: return 0
    return pod if pod is not None else desp
def invoiced_line(c):  # carrier bills despatch pallets at zone card x fuel, incl cancelled + dups, no neg/rebate
    cid,name,cn,desp,pod,status,dup,trap=c
    return round(desp*ZONE_RATE[Z[name]]*(1+FUEL),2)

rows=[(c[0], pallets_paid(c), payable(c)) for c in C]
total_payable=round(sum(payable(c) for c in C),2)
total_invoiced=round(sum(invoiced_line(c) for c in C),2)
shortpay=round(total_invoiced-total_payable,2)
n_wrong=sum(1 for c in C if c[7] is not None)

# ---- derived aggregates (the difficulty lever: each needs a correct multi-row chain) ----
def cust_subtotal(name): return round(sum(payable(c) for c in C if c[1]==name),2)
def fuel_component(c):   # fuel surcharge portion of this consignment's payable
    base = payable(c)
    return round(base - base/(1+FUEL), 2) if base else 0.0
total_fuel      = round(sum(fuel_component(c) for c in C),2)
cancelled_excl  = round(sum(invoiced_line(c) for c in C if c[5]=="cancelled"),2)   # value dropped for cancelled
dup_excl        = round(sum(invoiced_line(c) for c in C if c[6]),2)                 # value dropped for duplicates
crompton_rebate = round(sum(c[4]*ZONE_RATE[Z[c[1]]]*(1+FUEL)*REBATE["Crompton Retail"]
                           for c in C if c[1]=="Crompton Retail" and c[5]!="cancelled" and not c[6]),2)
n_nil           = sum(1 for c in C if c[5]=="cancelled" or c[6])                    # paid nothing
# negotiated-rate saving on Marrick: card (95) minus negotiated (70) per pallet x 1.09, over Marrick's paid consignments
marrick_saving  = round(sum(c[4]*(ZONE_RATE["C"]-NEG["Marrick Stores"])*(1+FUEL)
                           for c in C if c[1]=="Marrick Stores" and c[5]!="cancelled" and not c[6]),2)
# POD short-pallet adjustment on CONS-21: pallets not signed (16-13=3) x zone B rate x 1.09
short_adj       = round(sum((c[3]-c[4])*ZONE_RATE[Z[c[1]]]*(1+FUEL)
                           for c in C if c[7]=="short"),2)
AGG = dict(
  marrick   = cust_subtotal("Marrick Stores"),
  crompton  = cust_subtotal("Crompton Retail"),
  pemberton = cust_subtotal("Pemberton DIY"),
  aldergate = cust_subtotal("Aldergate Trade"),
  brindle   = cust_subtotal("Brindle & Co"),
  oakleigh  = cust_subtotal("Oakleigh Tiles"),
  hartwell  = cust_subtotal("Hartwell Homeware"),
  total_fuel=total_fuel, cancelled_excl=cancelled_excl, dup_excl=dup_excl,
  crompton_rebate=crompton_rebate, n_nil=n_nil,
  marrick_saving=marrick_saving, short_adj=short_adj,
  marr_crom=round(cust_subtotal("Marrick Stores")+cust_subtotal("Crompton Retail"),2),  # needs BOTH traps
  n_correct=len(C)-n_wrong)                                                              # billed correctly

golden=dict(rows=rows, total_payable=total_payable, total_invoiced=total_invoiced,
            shortpay=shortpay, n_wrong=n_wrong, n=len(C), agg=AGG)
# naive: accept the invoice as billed (per consignment line_total, incl cancelled+dups, despatch pallets)
naive_rows=[(c[0], c[3], invoiced_line(c)) for c in C]
naive=dict(rows=naive_rows, total_payable=total_invoiced, shortpay=0.0)

if __name__=="__main__":
    for r in rows: print(r)
    print("total_payable",total_payable,"invoiced",total_invoiced,"shortpay",shortpay,"n_wrong",n_wrong,"of",len(C))
    # leak guard: no GRADED (trapped) payable may equal any invoice/freight cell value
    cells=set()
    for c in C:
        cells.add(invoiced_line(c)); cells.add(round(c[3]*ZONE_RATE[Z[c[1]]],2))
    leaks=[(c[0],payable(c)) for c in C if c[7] and round(payable(c),2) in cells and payable(c)!=0]
    assert not leaks, ("LEAK: trapped payables in cells: %s"%leaks)
    print("no leak; trapped:",n_wrong)
