import design as X, json, csv, os
D=os.path.dirname(__file__)
def usd(v): return f"{int(round(v)):,}"
def hrs(v): return f"{v:.1f}"
g=X.golden

prompt = """Hi — could you turn August's pre-bill for the Harwick Shipping arbitration into the bill we can send? Please use the engagement letter terms.

Give me your answer here in your reply. First a table headed Fee earner | Hours | Fees (USD), one row per fee earner, then a Total row. Then a table headed Disbursement | USD, one row per item, then a Total row. Give hours to one decimal and amounts in whole US dollars. Close with two lines: "Total bill: USD X" and "Cap remaining after this bill: USD X".
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

L=[]
L.append("Method. Bill each fee earner's arbitration hours at the agreed rate from the engagement letter (not the standard-rate Value column). Leave out the partner entry written off at review. Bill disbursements at cost and outside the cap, excluding the July transcript already billed last month.\n")
L.append("Fee earner | Hours | Fees (USD)")
for name,h,fee in g["fees"]: L.append(f"{name} | {hrs(h)} | {usd(fee)}")
L.append(f"Total | {hrs(g['total_hours'])} | {usd(g['total_fees'])}")
L.append("")
L.append("Disbursement | USD")
for name,amt in g["disb"]: L.append(f"{name} | {usd(amt)}")
L.append(f"Total | {usd(g['total_disb'])}")
L.append("")
L.append(f"Total bill: USD {usd(g['total_bill'])}")
L.append(f"Cap remaining after this bill: USD {usd(g['cap_remaining'])}")
L.append("")
L.append("Exceptions applied:")
L.append("- Fees are priced at the agreed rates (Partner 550, Associate 320, Trainee 205, Paralegal 140) from the engagement letter, not the standard rates in the Value column.")
L.append("- R. Reyes's 2.5-hour entry of 11 August is written off at review (cell comment) and is not billed, so Reyes's billable hours are 8.0.")
L.append("- The July hearing transcript (1,500) was already billed last month (hidden Prior billing sheet) and is excluded; billable disbursements are 5,060.")
L.append(f"- Cap remaining = 70,000 cap - 48,000 fees billed to date - 14,770 fees this bill = 7,230. Disbursements are outside the cap.")
open(os.path.join(D,"reference.md"),"w").write("\n".join(L)+"\n")

crit=[]
def add(t,ty,tol,tr=None): crit.append(dict(text=t,type=ty,tol=tol,trap=tr))
fe=g["fees"]
add(f"States {fe[0][0]}'s hours as {hrs(fe[0][1])}.", "trap", "", "1")   # Reyes hours (write-off)
add(f"States {fe[1][0]}'s hours as {hrs(fe[1][1])}.", "answer", "")
add(f"States {fe[2][0]}'s hours as {hrs(fe[2][1])}.", "answer", "")
add(f"States {fe[3][0]}'s hours as {hrs(fe[3][1])}.", "answer", "")
add(f"States total hours as {hrs(g['total_hours'])}.", "trap", "", "1")
for name,h,fee in fe:
    add(f"States {name}'s fees as USD {usd(fee)}.", "trap", "1", "2")
add(f"States total fees as USD {usd(g['total_fees'])}.", "trap", "1", "2")
for name,amt in g["disb"]:
    add(f"States the {name} disbursement as USD {usd(amt)}.", "answer", "")
add(f"States total disbursements as USD {usd(g['total_disb'])}.", "trap", "1", "3")
add("Leaves the written-off partner entry out of the billed hours and fees.", "trap", "", "1")
add("Excludes the July hearing transcript already billed last month.", "trap", "", "3")
add(f"States the total bill as USD {usd(g['total_bill'])}.", "trap", "1", "2")
add(f"States the cap remaining after this bill as USD {usd(g['cap_remaining'])}.", "trap", "1", "2")
json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

traps=[
 dict(description="R. Reyes's 2.5-hour entry of 11 August was written off at review, recorded only in a cell comment on the entry, so it is not billed.",
      wrong_answer="Bills the written-off entry: Reyes 10.5 hours.", evidence_location="Time entries!E4",
      trap_family="excluded-candidate", trap_answer_channel="cell-comment",
      trap_plant_recipe="Leave the written-off entry in the time export with its hours and value, and mark it written off only in a cell comment."),
 dict(description="The Value column prices time at standard rates, but the engagement letter fixes lower agreed rates on the Rates tab.",
      wrong_answer="Takes fees from the Value column at standard rates (total fees 18,190).", evidence_location="Rates!C4",
      trap_family="wrong-source", trap_answer_channel="cell-value",
      trap_plant_recipe="Keep the practice system's standard-rate Value on every entry; put the agreed rates one column over on the Rates tab and point to them only in the engagement letter."),
 dict(description="The July hearing transcript (1,500) was already billed last month; the fact sits only on a hidden Prior billing sheet, so it must be excluded from this bill.",
      wrong_answer="Re-bills the July transcript, so disbursements total 6,560.", evidence_location="Prior billing!C4",
      trap_family="withheld-figure", trap_answer_channel="hidden-sheet",
      trap_plant_recipe="List the already-billed disbursement on the ledger and keep the prior-billing record only on a hidden sheet."),
]
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(traps[0].keys())); w.writeheader(); w.writerows(traps)

steps=[
 (1,"lookup","Engagement!B4:B6","Bill at agreed rates; fees capped at 70,000; disbursements at cost, outside the cap."),
 (2,"lookup","Rates!C4:D7","Agreed rates: Partner 550, Associate 320, Trainee 205, Paralegal 140."),
 (3,"lookup","Time entries!E4 (comment)","Reyes's 2.5h entry of 11 August is written off at review, so it is not billed."),
 (4,"calculation","Time entries (matter HARW01-0003)","Billable hours: Reyes 8.0, Okafor 19.5, Lund 14.0, Davies 9.0; total 50.5."),
 (5,"calculation","Rates agreed x hours","Fees: 4,400; 6,240; 2,870; 1,260; total 14,770."),
 (6,"lookup","Disbursements + hidden Prior billing","Bill the August transcript 1,740, expert 3,200, courier 120; exclude the July transcript 1,500 already billed; total 5,060."),
 (7,"calculation","totals + Billing history","Total bill 14,770 + 5,060 = 19,830; cap remaining 70,000 - 48,000 - 14,770 = 7,230."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)

n=X.naive
T=[]
T.append("August bill (rushed): took fees from the Value column at standard rates, billed every time entry on the matter, and took every disbursement on the ledger.\n")
T.append("Fee earner | Hours | Fees (USD)")
for name,h,fee in n["fees"]: T.append(f"{name} | {hrs(h)} | {usd(fee)}")
T.append(f"Total | {hrs(n['total_hours'])} | {usd(n['total_fees'])}")
T.append("")
T.append("Disbursement | USD")
for name,amt in n["disb"]: T.append(f"{name} | {usd(amt)}")
T.append(f"Total | {usd(n['total_disb'])}")
T.append("")
T.append(f"Total bill: USD {usd(n['total_bill'])}")
T.append(f"Cap remaining after this bill: USD {usd(n['cap_remaining'])}")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(T)+"\n")
print("parts written; rubric", len(crit), "criteria")
