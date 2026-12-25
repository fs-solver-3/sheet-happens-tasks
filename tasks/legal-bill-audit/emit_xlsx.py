import design as X
from writer2 import write_xlsx
import os
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")
MATTER = "HARW01-0003"

cover = [
    ["Marden & Cole — pre-bill working file", ""],
    ["", ""],
    ["Client / matter", "Harwick Shipping — Arbitration (" + MATTER + ")"],
    ["Month", "August 2026"],
    ["Prepared by", "Billing clerk (draft)"],
    ["Status", "Pre-bill — to be checked against the engagement letter"],
]

# Time entries: header row1; entries from row2. Track the written-off row for the comment.
te = [["Date", "Fee earner", "Grade", "Narrative", "Hours", "Standard rate", "Value", "Matter"]]
def add_entry(date, fe, grade, narr, hours, std, matter):
    te.append([date, fe, grade, narr, hours, std, round(hours*std), matter])

# billable entries (split some to look real)
add_entry("4 Aug 2026","R. Reyes","Partner","Review of pleadings",5.0,620,MATTER)
add_entry("18 Aug 2026","R. Reyes","Partner","Conference with counsel",3.0,620,MATTER)
# the written-off partner entry (comment will mark it)
add_entry("11 Aug 2026","R. Reyes","Partner","Internal strategy note",2.5,620,MATTER)
WRITEOFF_ROW = len(te)   # 1-based row index of this entry (header is row1)
add_entry("6 Aug 2026","N. Okafor","Associate","Disclosure review",12.0,360,MATTER)
add_entry("20 Aug 2026","N. Okafor","Associate","Witness statement drafting",7.5,360,MATTER)
add_entry("8 Aug 2026","P. Lund","Trainee","Bundle preparation",14.0,230,MATTER)
add_entry("13 Aug 2026","J. Davies","Paralegal","Document indexing",9.0,160,MATTER)
# decoys on other matters (must be filtered out)
add_entry("5 Aug 2026","N. Okafor","Associate","Advice (other matter)",6.0,360,"HARW01-0001")
add_entry("12 Aug 2026","R. Reyes","Partner","Call (other client)",1.5,620,"CLNT-0002")

comments_te = [(f"E{WRITEOFF_ROW}",
    "Written off at review on 15 August 2026 — not to be billed. (partner instruction)")]

rates = [
    ["Rates by grade", "", ""],
    ["", "", ""],
    ["Grade", "Standard rate", "Agreed rate"],
    ["Partner", 620, 550],
    ["Associate", 360, 320],
    ["Trainee", 230, 205],
    ["Paralegal", 160, 140],
]

engagement = [
    ["Engagement letter — key terms", ""],
    ["", ""],
    ["Matter", MATTER],
    ["Fees basis", "Fees are billed at the agreed rates on the Rates tab (not the standard rates)."],
    ["Fee cap", "Fees for the arbitration are capped at USD 70,000."],
    ["Disbursements", "Disbursements are billed at cost, outside the cap."],
]

billing_history = [
    ["Billing history — Harwick Shipping arbitration", ""],
    ["", ""],
    ["Month", "Fees billed (USD)"],
    ["May 2026", 15200],
    ["June 2026", 17300],
    ["July 2026", 15500],
    ["Fees billed to date", X.BILLED_TO_DATE],
]

disbursements = [["Disbursement", "Amount (USD)", "Status"]]
for name, amt, billed in X.DISB:
    disbursements.append([name, amt, "already billed (see Prior billing)" if billed else "unbilled"])

prior_billing = [
    ["Prior billing — disbursements already billed (internal)", "", ""],
    ["", "", ""],
    ["Item", "Month billed", "Amount (USD)"],
    ["Hearing transcript (July)", "July 2026", 1500],
]

notes = [
    ["Working rules", ""],
    ["", ""],
    ["Rule 1", "Bill fees at the agreed rates in the engagement letter, not the Value column's standard rates."],
    ["Rule 2", "Do not bill any entry marked written off."],
    ["Rule 3", "Do not re-bill a disbursement already billed in an earlier month."],
]

sheets = [
    {"name": "Cover", "rows": cover},
    {"name": "Time entries", "rows": te, "comments": comments_te},
    {"name": "Rates", "rows": rates},
    {"name": "Engagement", "rows": engagement},
    {"name": "Billing history", "rows": billing_history},
    {"name": "Disbursements", "rows": disbursements},
    {"name": "Prior billing", "rows": prior_billing, "hidden": True},
    {"name": "Notes", "rows": notes},
]
write_xlsx(OUT, sheets)
print("wrote", OUT, os.path.getsize(OUT), "bytes; write-off comment at E%d" % WRITEOFF_ROW)
