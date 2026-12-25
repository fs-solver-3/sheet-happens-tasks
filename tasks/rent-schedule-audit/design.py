"""Alderton Wharf passing-rent audit (Real estate). Source of truth: data + golden + naive + workbook.
Valuation date 1 October 2026. Audit the draft rent roll: what is each let suite's passing rent?
Non-cell traps that SURVIVE upload and are read from the raw xlsx by solver models:
  - Suite 2 stepped up on 1 Aug 2026, recorded only in a CELL COMMENT on the rent cell.
  - Suite 3 is rent-free to 31 Dec 2026, recorded only on a HIDDEN 'Incentives' sheet -> passing rent nil.
  - Suite 4 rent is not keyed ('see lease'); build it from the Lease abstracts tab (withheld figure).
Suite 5 is vacant (counts in vacancy only). Suites 1 and 6 are clean.
"""
import math

VAL_DATE = "1 October 2026"

# suite: (id, tenant, area, roll_rate, roll_rent_cell, correct_rent, note)
# roll_rent_cell is what the draft roll literally shows in the rent column.
SUITES = [
    dict(id="Suite 1", tenant="Harwell Design Co.",   area=7200, roll_rate=28.00, roll_rent=201600.0, correct=201600.0, let=True,  trap=None),
    dict(id="Suite 2", tenant="Castleford Media Ltd.", area=5400, roll_rate=30.00, roll_rent=162000.0, correct=170100.0, let=True,  trap="stepup"),   # 5400*31.50
    dict(id="Suite 3", tenant="Pemberton Legal LLP",   area=4800, roll_rate=29.00, roll_rent=139200.0, correct=0.0,       let=True,  trap="rentfree"), # hidden sheet
    dict(id="Suite 4", tenant="Noxley Health Ltd.",    area=6500, roll_rate=None,  roll_rent="see lease", correct=178750.0, let=True, trap="abstract"), # 6500*27.50
    dict(id="Suite 5", tenant="Vacant",                area=5100, roll_rate=None,  roll_rent="",          correct=0.0,      let=False, trap=None),
    dict(id="Suite 6", tenant="Trenton Foods Ltd.",    area=3800, roll_rate=26.50, roll_rent=100700.0, correct=100700.0, let=True,  trap=None),
]

STEP_RATE = 31.50   # Suite 2 new rate from 1 Aug 2026 (cell comment)
ABS_RATE  = 27.50   # Suite 4 rate from the lease abstract

let = [s for s in SUITES if s["let"]]
def persf(s): return round(s["correct"]/s["area"], 2) if s["area"] else 0.0

total_let_area = sum(s["area"] for s in let)
total_passing  = sum(s["correct"] for s in let)
rentable_area  = sum(s["area"] for s in SUITES)
vacant_area    = sum(s["area"] for s in SUITES if not s["let"])
vacancy_pct    = round(100*vacant_area/rentable_area, 1)
misstated      = sum(1 for s in let if abs(s["correct"] - (s["roll_rent"] if isinstance(s["roll_rent"],(int,float)) else 0.0)) > 0.5)

golden = dict(rows=[(s["id"], s["tenant"], s["area"], s["correct"], persf(s)) for s in let],
              total_let_area=total_let_area, total_passing=total_passing,
              vacancy=vacancy_pct, misstated=misstated)

# naive: accept the draft roll as printed; 'see lease' -> 0; correctly excludes the vacant suite.
def naive_rent(s):
    return s["roll_rent"] if isinstance(s["roll_rent"],(int,float)) else 0.0
naive = dict(rows=[(s["id"], s["tenant"], s["area"], naive_rent(s), (round(naive_rent(s)/s["area"],2) if s["area"] else 0.0)) for s in let],
             total_passing=sum(naive_rent(s) for s in let), vacancy=vacancy_pct)

if __name__ == "__main__":
    print("GOLDEN rows:")
    for r in golden["rows"]: print("  ", r)
    print("total_let_area", total_let_area, "total_passing", total_passing, "vacancy", vacancy_pct, "misstated", misstated)
    print("NAIVE total_passing", naive["total_passing"])
    # sanity
    assert total_passing == 201600+170100+0+178750+100700, total_passing
    assert total_let_area == 27700, total_let_area
    assert misstated == 3, misstated
    print("OK")
