import design as X
from writer2 import write_xlsx
import os
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")

cover = [
    ["Pennine Mutual — reinsurance recovery working file", ""],
    ["", ""],
    ["Treaty", "Property catastrophe excess of loss, 2026 year"],
    ["Event", "Storm Fenn, March 2026"],
    ["Purpose", "Loss advice to reinsurers"],
    ["Register frozen", "28 March 2026"],
    ["Status", "Draft — recovery to be confirmed"],
]

# Claims register: storm claims + decoys
claims = [["claim_id", "insured", "gross_incurred", "loss_date", "cause", "status"]]
for cid, reg, adj, dt, cause, _ in X.CLAIMS:
    claims.append([cid, "(insured)", reg, dt, cause, "open"])
# decoys (other perils/months, some not payable)
claims += [
    ["CL-3188", "(insured)", 410000, "14 Jan 2026 11:00", "Storm Corla", "closed"],
    ["CL-3210", "(insured)", 95000,  "2 Feb 2026 08:00",  "Escape of water", "open"],
    ["CL-3255", "(insured)", 720000, "19 Feb 2026 15:00", "Fire", "declined"],
    ["CL-3299", "(insured)", 180000, "27 Mar 2026 09:00", "Storm Fenn", "withdrawn"],
]

treaty = [
    ["Property catastrophe excess of loss — terms and placement", ""],
    ["", ""],
    ["Retention (each loss)", X.RETENTION],
    ["Retention basis", "Applies once to the total of losses that form one event (see Event clause tab)."],
    ["Limit (treaty year)", X.LIMIT],
    ["Reinstatement", "None"],
    ["Recoveries already made this year", "See Recoveries tab"],
    ["", ""],
    ["Placement", ""],
]
for name, pct in X.LINES:
    treaty.append([name, f"{pct}%"])

event_clause = [
    ["Event clause — Article 4 of the treaty wording", ""],
    ["", ""],
    ["Named storm", "A windstorm named by the national meteorological service."],
    ["One event", "All losses from the same named storm within any 72 consecutive hours are one event."],
    ["Start of period", "The reinsured chooses when each 72-hour period begins."],
]

correspondence = [
    ["Correspondence — pasted emails, newest first", ""],
    ["", ""],
    ["2 April 2026 — loss adjuster", "After the roof survey, CL-3304 is revised to 365,000 (was 300,000). Please use this figure."],
    ["30 March 2026 — broker", "Storm Fenn schedule attached; figures as per the register."],
    ["12 March 2026 — claims team", "Storm Fenn claims logged; adjuster instructed on the larger losses."],
]

# HIDDEN prior recoveries
recoveries = [
    ["Recoveries by treaty year — internal", "", ""],
    ["", "", ""],
    ["Treaty year", "Peril", "Recovery to date (USD)"],
    ["2026", "Fire (single risk, January)", X.PRIOR_REC],
]

notes = [
    ["Working rules for recoveries", ""],
    ["", ""],
    ["Rule 1", "Where the loss adjuster's latest report differs from the register, use the adjuster's figure."],
    ["Rule 2", "Test claims against the event clause before applying the retention."],
    ["Rule 3", "Deduct recoveries already made this year from the limit remaining."],
]

sheets = [
    {"name": "Cover", "rows": cover},
    {"name": "Claims", "rows": claims},
    {"name": "Treaty", "rows": treaty},
    {"name": "Event clause", "rows": event_clause},
    {"name": "Correspondence", "rows": correspondence},
    {"name": "Recoveries", "rows": recoveries, "hidden": True},
    {"name": "Notes", "rows": notes},
]
write_xlsx(OUT, sheets)
print("wrote", OUT, os.path.getsize(OUT), "bytes")
