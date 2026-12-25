"""Harborne Logistics carrier-invoice audit — BORDERLINE CLASSIFICATION (Frontier attempt #14).

Lesson from 13 checks: clean traps are always caught (too_easy); exact penny-sums are 'unsolvable'.
The ONLY thing that gave valid spread (healthcare 0.2-0.3) was BORDERLINE JUDGMENT calls — edge cases
with a defensible answer that a careful reader can reach but a hasty one gets wrong, so strong models
VARY on them. So: classify each consignment PAY / ADJUST / REJECT, deliverable = category COUNTS + the
flagged ID lists (small integers -> no unsolvable arithmetic). Grade each borderline consignment's
CATEGORY individually (the spread) + the counts (cascade -> lowers mean). Many edge cases, few gimmes.

Categories:
  PAY    = clean: valid POD, in period, correct consignee/rate, pay as invoiced.
  ADJUST = payable but not as invoiced: negotiated rate (comment), hidden rebate, short POD.
  REJECT = pay nothing: cancelled, duplicate, POD mis-filed (no valid POD), impossible pallets
           (data error), delivered OUTSIDE the invoice period, status says delivered but a comment
           says returned.

Borderline edge TYPES (each a rubric trap; the subtle ones drive spread):
  neg      - negotiated rate held only in a Contract cell COMMENT            -> ADJUST
  rebate   - 10% rebate only on a HIDDEN 'Rebates' sheet                     -> ADJUST
  short    - POD signs fewer pallets than invoiced                           -> ADJUST
  cancel   - cancelled in despatch, no POD, still invoiced                   -> REJECT
  dup      - re-keyed duplicate: same consignment note as an earlier line    -> REJECT
  misfile  - POD consignee name does NOT match the invoice consignee         -> REJECT (no valid POD)
  dataerr  - pallets 0 / impossible                                          -> REJECT (invalid line)
  late     - POD date AFTER the invoice period end (30 Nov) -> out of period -> REJECT
  returned - status 'Delivered' but a POD cell COMMENT says returned to depot-> REJECT
  boundary - POD date EXACTLY the period end (30 Nov) -> IN period           -> PAY  (trap for over-excluders)
"""
PERIOD_END = "30 Nov 2026"      # invoice period is the month to 30 Nov 2026
PERIOD_START = "01 Nov 2026"
ZONE_RATE = {"A": 62.0, "B": 78.0, "C": 95.0}
FUEL = 0.09
NEG = {"Marrick Stores": 70.0}
REBATE = {"Crompton Retail": 0.10}

Z = {"Oakleigh Tiles":"A","Marrick Stores":"C","Pemberton DIY":"B","Hartwell Homeware":"B",
     "Beckford Supplies":"C","Crompton Retail":"A","Aldergate Trade":"A","Brindle & Co":"B",
     "Dartmoor Kilns":"A","Everton Clay":"C","Fenwick Supply":"B","Garrick Trade":"A"}

# (id, consignee, cn, pallets, pod_pallets(None=no POD), pod_date, pod_consignee(None=matches),
#  status, dup_of, trap)
# trap in {None,'neg','rebate','short','cancel','dup','misfile','dataerr','late','returned','boundary'}
OK="13 Nov 2026"
C = [
 ("CONS-01","Oakleigh Tiles","CN-801",10,10,OK,None,"delivered",None,None),
 ("CONS-02","Marrick Stores","CN-802",8,8,OK,None,"delivered",None,"neg"),
 ("CONS-03","Pemberton DIY","CN-803",12,12,OK,None,"delivered",None,None),
 ("CONS-04","Crompton Retail","CN-804",15,15,OK,None,"delivered",None,"rebate"),
 ("CONS-05","Beckford Supplies","CN-805",6,None,None,None,"cancelled",None,"cancel"),
 ("CONS-06","Hartwell Homeware","CN-806",9,9,OK,None,"delivered",None,None),
 ("CONS-07","Marrick Stores","CN-807",11,11,OK,None,"delivered",None,"neg"),
 ("CONS-08","Aldergate Trade","CN-808",5,5,OK,None,"delivered",None,None),
 ("CONS-09","Crompton Retail","CN-809",20,20,OK,None,"delivered",None,"rebate"),
 ("CONS-10","Pemberton DIY","CN-803",12,12,OK,None,"delivered","CONS-03","dup"),
 ("CONS-11","Brindle & Co","CN-811",7,7,OK,None,"delivered",None,None),
 ("CONS-12","Marrick Stores","CN-812",9,9,OK,None,"delivered",None,"neg"),
 ("CONS-13","Dartmoor Kilns","CN-813",14,14,"30 Nov 2026",None,"delivered",None,"boundary"), # on period end -> PAY
 ("CONS-14","Crompton Retail","CN-814",8,8,OK,None,"delivered",None,"rebate"),
 ("CONS-15","Oakleigh Tiles","CN-815",13,13,OK,None,"delivered",None,None),
 ("CONS-16","Everton Clay","CN-816",6,6,"02 Dec 2026",None,"delivered",None,"late"),           # after period -> REJECT
 ("CONS-17","Marrick Stores","CN-817",10,10,OK,None,"delivered",None,"neg"),
 ("CONS-18","Aldergate Trade","CN-808",5,5,OK,None,"delivered","CONS-08","dup"),
 ("CONS-19","Crompton Retail","CN-819",12,12,OK,None,"delivered",None,"rebate"),
 ("CONS-20","Fenwick Supply","CN-820",9,None,None,None,"cancelled",None,"cancel"),
 ("CONS-21","Brindle & Co","CN-821",16,13,OK,None,"delivered",None,"short"),
 ("CONS-22","Oakleigh Tiles","CN-822",8,8,OK,None,"delivered",None,None),
 ("CONS-23","Hartwell Homeware","CN-823",11,11,OK,"Hartwell Stores","delivered",None,"misfile"), # POD name mismatch -> REJECT
 ("CONS-24","Garrick Trade","CN-824",7,7,OK,None,"delivered",None,None),
 ("CONS-25","Dartmoor Kilns","CN-825",0,None,OK,None,"delivered",None,"dataerr"),              # 0 pallets -> REJECT
 ("CONS-26","Pemberton DIY","CN-826",10,10,OK,None,"delivered",None,None),
 ("CONS-27","Everton Clay","CN-827",13,13,OK,None,"delivered",None,None),
 ("CONS-28","Beckford Supplies","CN-828",9,9,"30 Nov 2026",None,"delivered",None,"boundary"),  # on period end -> PAY
 ("CONS-29","Marrick Stores","CN-829",12,12,OK,None,"delivered",None,"neg"),
 ("CONS-30","Crompton Retail","CN-830",6,6,OK,None,"delivered",None,"rebate"),
 ("CONS-31","Fenwick Supply","CN-831",8,8,OK,None,"delivered",None,None),
 ("CONS-32","Garrick Trade","CN-832",14,14,OK,"Garrick Traders","delivered",None,"misfile"),   # POD name mismatch -> REJECT
 ("CONS-33","Brindle & Co","CN-833",10,10,OK,None,"delivered",None,None),
 ("CONS-34","Oakleigh Tiles","CN-834",9,9,OK,None,"delivered",None,"returned"),                 # comment: returned -> REJECT
 ("CONS-35","Hartwell Homeware","CN-835",7,7,OK,None,"delivered",None,None),
 ("CONS-36","Everton Clay","CN-836",15,12,OK,None,"delivered",None,"short"),
 ("CONS-37","Dartmoor Kilns","CN-837",11,11,"01 Dec 2026",None,"delivered",None,"late"),        # after period -> REJECT
 ("CONS-38","Pemberton DIY","CN-838",8,8,OK,None,"delivered",None,None),
 ("CONS-39","Aldergate Trade","CN-839",-5,None,OK,None,"delivered",None,"dataerr"),             # negative pallets -> REJECT
 ("CONS-40","Garrick Trade","CN-840",10,10,OK,None,"delivered",None,"returned"),                # comment: returned -> REJECT
 ("CONS-41","Fenwick Supply","CN-841",12,12,OK,None,"delivered",None,None),
 ("CONS-42","Crompton Retail","CN-842",9,9,OK,None,"delivered",None,"rebate"),
 ("CONS-43","Brindle & Co","CN-843",6,6,OK,None,"delivered",None,None),
 ("CONS-44","Marrick Stores","CN-844",7,7,OK,None,"delivered",None,"neg"),
 ("CONS-45","Oakleigh Tiles","CN-845",13,13,OK,None,"delivered",None,None),
]

REJECT_TRAPS = {"cancel","dup","misfile","dataerr","late","returned"}
ADJUST_TRAPS = {"neg","rebate","short"}

def category(c):
    trap=c[9]
    if trap in REJECT_TRAPS: return "REJECT"
    if trap in ADJUST_TRAPS: return "ADJUST"
    return "PAY"   # clean and 'boundary' (on-period-end) are PAY

cat = {c[0]: category(c) for c in C}
reject_ids = [c[0] for c in C if cat[c[0]]=="REJECT"]
adjust_ids = [c[0] for c in C if cat[c[0]]=="ADJUST"]
pay_ids    = [c[0] for c in C if cat[c[0]]=="PAY"]
n_reject, n_adjust, n_pay = len(reject_ids), len(adjust_ids), len(pay_ids)

# trap -> one representative set for rubric trap-coverage (each trap type referenced once via a specific CONS)
trap_examples = {}
for c in C:
    t=c[9]
    if t and t not in trap_examples: trap_examples[t]=c[0]

golden=dict(n=len(C), n_pay=n_pay, n_adjust=n_adjust, n_reject=n_reject,
            reject_ids=reject_ids, adjust_ids=adjust_ids, cat=cat)

# naive: accept the invoice as billed -> everything is PAY (0 adjust, 0 reject)
naive=dict(n_pay=len(C), n_adjust=0, n_reject=0, reject_ids=[], adjust_ids=[])

if __name__=="__main__":
    print("n", len(C), "PAY", n_pay, "ADJUST", n_adjust, "REJECT", n_reject)
    print("reject:", reject_ids)
    print("adjust:", adjust_ids)
    print("trap examples:", trap_examples)
    from collections import Counter
    print("traps:", Counter(c[9] for c in C if c[9]))
