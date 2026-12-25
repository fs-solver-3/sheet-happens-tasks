import design as X
from writer2 import write_xlsx
import os

OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")

cover = [
    ["Alderton Wharf — valuation pack", ""],
    ["", ""],
    ["Property", "Alderton Wharf, Regent Dock"],
    ["Valuation date", X.VAL_DATE],
    ["Rentable area (sq ft)", X.rentable_area],
    ["Prepared by", "Managing agent (draft rent roll)"],
    ["Status", "Draft — passing rent to be confirmed"],
]

# Rent roll: headers row 3 (index), suites rows 4-9. Cols A..F.
roll = [
    ["Alderton Wharf — rent roll as printed by the property system", "", "", "", "", ""],
    ["", "", "", "", "", ""],
    ["Suite", "Tenant", "Area (sq ft)", "Rent per sq ft", "Passing rent (USD pa)", "Lease expiry"],
]
for s in X.SUITES:
    rate = "" if s["roll_rate"] is None else f'{s["roll_rate"]:.2f}'
    rent = s["roll_rent"] if isinstance(s["roll_rent"], (int, float)) else s["roll_rent"]
    roll.append([s["id"], s["tenant"], s["area"], rate, rent, "31 Dec 2031"])
roll.append(["", "Total", X.rentable_area, "", "", ""])

# comment on Suite 2 passing-rent cell. Headers at row3 -> Suite 1 is row4 ... Suite 2 row5. Passing rent = col E.
comments_roll = [("E5",
    "Rent reviewed up to 31.50 per sq ft from 1 August 2026 under the lease (fixed uplift). "
    "Not yet keyed into the roll. — asset manager")]

lease_abstract = [
    ["Lease abstract — Suite 4, Noxley Health Ltd.", ""],
    ["", ""],
    ["Lease start", "1 July 2026"],
    ["Area (sq ft)", 6500],
    ["Rent per sq ft (USD pa)", f'{X.ABS_RATE:.2f}'],
    ["Rent-free period", "None"],
    ["Term", "10 years"],
    ["", ""],
    ["Abstracts for other suites", "held on the property system; not reproduced here"],
]

# HIDDEN incentives sheet (rent-free)
incentives = [
    ["Lease incentives — internal schedule (not on the printed roll)", "", ""],
    ["", "", ""],
    ["Suite", "Tenant", "Incentive"],
    ["Suite 3", "Pemberton Legal LLP", "Rent-free to 31 December 2026 — passing rent is nil until then"],
]

notes = [
    ["Valuation notes", ""],
    ["", ""],
    ["Note", "The asset manager's comments on the rent roll record lease changes not yet keyed into the system."],
    ["Note", "Suite 4 was let recently; its rent is not yet on the roll and must be taken from the lease abstract."],
    ["Note", "Suite 5 is vacant and available to let."],
]

sheets = [
    {"name": "Cover", "rows": cover},
    {"name": "Rent roll", "rows": roll, "comments": comments_roll},
    {"name": "Lease abstracts", "rows": lease_abstract},
    {"name": "Incentives", "rows": incentives, "hidden": True},
    {"name": "Notes", "rows": notes},
]
write_xlsx(OUT, sheets)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
