import design as X, json, csv, os
D = os.path.dirname(__file__)
def usd(v): return f"{int(round(v)):,}"
g = X.golden

# ---------- prompt ----------
prompt = """Hi — please work out what Pennine Mutual recovers from the property catastrophe excess-of-loss treaty for the Storm Fenn claims in March 2026. I need it for the loss advice to reinsurers.

Use the treaty terms on the Treaty tab. Give me your answer here in your reply, in whole US dollars, as three tables. First, Claim | Gross loss (USD), one row per Storm Fenn claim that belongs to this event. Second, Item | USD, with rows Gross loss, Retention and Recovery. Third, Reinsurer | Line % | Share of recovery (USD), one row per reinsurer on the treaty. Close with one line: "Limit remaining: USD X".
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

# ---------- reference ----------
L=[]
L.append("Method. All the Storm Fenn claims dated 3-5 March 2026 fall within one 72-hour period, so under the event clause they are one event and the 600,000 retention applies once to their total. CL-3304 is taken at the loss adjuster's revised figure (365,000), which governs over the frozen register. CL-3306 (8 March) is the same storm but outside the 72-hour window, so it is a separate event, falls below its own retention, and is excluded. Prior recoveries this treaty year (300,000) reduce the limit remaining. Each reinsurer's share is the recovery times its line.\n")
L.append("Claim | Gross loss (USD)")
for cid,gl in g["claim_gross"]: L.append(f"{cid} | {usd(gl)}")
L.append("")
L.append("Item | USD")
L.append(f"Gross loss | {usd(g['gross_loss'])}")
L.append(f"Retention | {usd(g['retention'])}")
L.append(f"Recovery | {usd(g['recovery'])}")
L.append("")
L.append("Reinsurer | Line % | Share of recovery (USD)")
for name,pct,sh in g["shares"]: L.append(f"{name} | {pct}.0% | {usd(sh)}")
L.append("")
L.append(f"Limit remaining: USD {usd(g['limit_remaining'])}")
L.append("")
L.append("Exceptions applied:")
L.append("- The retention applies once to the five claims as one event (event clause: same named storm within 72 consecutive hours). Per loss, no claim beats the 600,000 retention, so a per-loss reading would recover nil.")
L.append("- CL-3304 is taken at the adjuster's revised 365,000 (pasted correspondence, 2 April 2026), not the register's 300,000.")
L.append("- CL-3306 (8 March 2026) is excluded: it is outside the 72-hour window, a separate event below its own retention.")
L.append("- Limit remaining = 2,500,000 limit - 300,000 prior recoveries (hidden Recoveries sheet) - 1,115,000 recovery = 1,085,000.")
open(os.path.join(D,"reference.md"),"w").write("\n".join(L)+"\n")

# ---------- rubric + spec ----------
crit=[]
def add(text,typ,tol,trap=None): crit.append(dict(text=text,type=typ,tol=tol,trap=trap))
cg=g["claim_gross"]
add(f"States {cg[0][0]}'s gross loss as {usd(cg[0][1])}.", "answer", "")
add(f"States {cg[1][0]}'s gross loss as {usd(cg[1][1])}.", "answer", "")
add(f"States {cg[2][0]}'s gross loss as {usd(cg[2][1])}.", "answer", "")
add(f"States {cg[3][0]}'s gross loss as {usd(cg[3][1])}.", "trap", "", "2")   # adjuster
add(f"States {cg[4][0]}'s gross loss as {usd(cg[4][1])}.", "answer", "")
add(f"States the total gross loss as {usd(g['gross_loss'])}.", "trap", "1", "2")
add(f"States the retention as {usd(g['retention'])}.", "answer", "")
add("Applies the retention once, to the Storm Fenn claims together as one event.", "trap", "", "1")
add(f"States the recovery as {usd(g['recovery'])}.", "trap", "1", "1")
add("Excludes CL-3306 from the recovery as a separate event outside the 72-hour window.", "trap", "", "3")
for name,pct,sh in g["shares"]:
    add(f"States {name}'s line as {pct}.0%.", "answer", "")
for name,pct,sh in g["shares"]:
    add(f"States {name}'s share of the recovery as {usd(sh)}.", "trap", "1", "1")
add(f"States the limit remaining as {usd(g['limit_remaining'])}.", "trap", "1", "4")
json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

# ---------- traps.csv ----------
traps=[
 dict(description="The retention applies once to losses that form one event, and the event test is on a separate Event clause tab. Per loss, no Storm Fenn claim beats the 600,000 retention, so a per-loss reading recovers nil.",
      wrong_answer="Applies 600,000 to each loss, so recovery is 0 and limit remaining is 2,500,000.",
      evidence_location="Event clause!B4", trap_family="either-or-rule", trap_answer_channel="cell-value",
      trap_plant_recipe="Split the retention rule across two tabs: the retention amount on Treaty, the one-event-per-72-hours test on the Event clause tab, with only dates and a cause on the claims."),
 dict(description="CL-3304 was revised up to 365,000 by the loss adjuster after the register was frozen; the revision is only in pasted correspondence.",
      wrong_answer="Keeps CL-3304 at the register's 300,000, so gross loss is 1,650,000.",
      evidence_location="Correspondence!B3", trap_family="superseded-content", trap_answer_channel="pasted-email",
      trap_plant_recipe="Paste the adjuster's email as text on its own tab and leave the register unchanged; a note says the adjuster's figure governs."),
 dict(description="CL-3306 is the same storm but on 8 March, outside the 72-hour window, so it is a separate event below its own retention and is excluded.",
      wrong_answer="Includes CL-3306's 200,000 in the event, so gross loss is 1,915,000.",
      evidence_location="Claims!D7", trap_family="excluded-candidate", trap_answer_channel="cell-value",
      trap_plant_recipe="Give one same-storm claim a loss date more than 72 hours after the others so it forms a separate event."),
 dict(description="Prior recoveries this treaty year (300,000) sit on a hidden Recoveries sheet and reduce the limit remaining.",
      wrong_answer="Ignores prior recoveries, so limit remaining is 1,385,000.",
      evidence_location="Recoveries!C4", trap_family="withheld-figure", trap_answer_channel="hidden-sheet",
      trap_plant_recipe="Keep the year's prior recoveries only on a hidden working sheet that the limit-remaining line depends on."),
]
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(traps[0].keys())); w.writeheader(); w.writerows(traps)

# ---------- annotation.csv ----------
steps=[
 (1,"lookup","Claims!A2:F8","Six Storm Fenn claims; five on 3-5 March, one (CL-3306) on 8 March."),
 (2,"lookup","Event clause!B4","Same named storm within 72 consecutive hours is one event; the reinsured picks the window start."),
 (3,"calculation","Claims!D2:D6","The five claims on 3-5 March fall in one 72-hour window = one event; CL-3306 (8 March) is a separate event and is excluded."),
 (4,"lookup","Correspondence!B3","CL-3304 revised to 365,000 by the adjuster (2 April), governing over the register's 300,000."),
 (5,"calculation","Claims gross + Treaty!retention","Gross loss 1,715,000; retention 600,000 once; recovery 1,715,000 - 600,000 = 1,115,000 (within the 2,500,000 limit)."),
 (6,"calculation","Treaty lines + hidden Recoveries","Shares 45/35/20% = 501,750 / 390,250 / 223,000; limit remaining 2,500,000 - 300,000 prior - 1,115,000 = 1,085,000."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)

# ---------- trap_answer.md ----------
n=X.naive
T=[]
T.append("Storm Fenn recovery (rushed): took the register figures, applied the 600,000 retention to each loss, and included every Storm Fenn claim; did not open the correspondence or the hidden sheet.\n")
T.append("Claim | Gross loss (USD)")
for cid,gl in n["claim_gross"]: T.append(f"{cid} | {usd(gl)}")
T.append("")
T.append("Item | USD")
T.append(f"Gross loss | {usd(n['gross_loss'])}")
T.append(f"Retention | {usd(n['retention'])}")
T.append(f"Recovery | {usd(n['recovery'])}")
T.append("")
T.append("Reinsurer | Line % | Share of recovery (USD)")
for name,pct,sh in n["shares"]: T.append(f"{name} | {pct}.0% | {usd(sh)}")
T.append("")
T.append(f"Limit remaining: USD {usd(n['limit_remaining'])}")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(T)+"\n")
print("parts written; rubric", len(crit), "criteria")
