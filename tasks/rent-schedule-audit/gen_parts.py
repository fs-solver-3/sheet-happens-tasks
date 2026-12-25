import design as X, json, csv, os
D = os.path.dirname(__file__)

def dollars(v): return f"{int(round(v)):,}"
def psf(v): return f"{v:.2f}"

# ---------- prompt ----------
prompt = """Hi — could you check the passing rent on the draft rent roll for Alderton Wharf as at 1 October 2026 before the valuer uses it? The managing agent's figures may not be fully up to date.

Please work out the passing rent for each let suite from the lease terms, and give it to me here in your reply as a table headed Suite | Tenant | Area (sq ft) | Passing rent (USD pa) | Passing rent (USD per sq ft), one row per let suite and then a Total row with the let area and the total passing rent. Give passing rents in whole dollars and rents per sq ft to two decimals.

Then tell me how many of the let suites are mis-stated on the draft roll, and finish with one line: "Vacancy by area: X%" to one decimal.
"""
open(os.path.join(D,"prompt.md"),"w").write(prompt)

# ---------- reference (golden) ----------
g = X.golden
lines = []
lines.append("Method. Take the passing rent payable at the valuation date (1 October 2026) for each let suite: apply Suite 2's reviewed rate from the asset manager's comment, show Suite 3 at nil while it is rent-free, and build Suite 4's rent from its lease abstract. Suite 5 is vacant and is excluded from the let suites. Passing rents are whole dollars; rents per sq ft are to two decimals.\n")
for (sid,ten,area,rent,pf) in g["rows"]:
    lines.append(f"{sid} ({ten}): area {area:,} sq ft, passing rent USD {dollars(rent)}, {psf(pf)} per sq ft.")
lines.append("")
lines.append("Suite | Tenant | Area (sq ft) | Passing rent (USD pa) | Passing rent (USD per sq ft)")
for (sid,ten,area,rent,pf) in g["rows"]:
    lines.append(f"{sid} | {ten} | {area:,} | {dollars(rent)} | {psf(pf)}")
lines.append(f"Total | | {g['total_let_area']:,} | {dollars(g['total_passing'])} |")
lines.append("")
lines.append(f"Three of the five let suites are mis-stated on the draft roll: Suite 2, Suite 3 and Suite 4. Suite 1 and Suite 6 are correct.")
lines.append(f"Vacancy by area: {g['vacancy']}%")
lines.append("")
lines.append("Exceptions applied (why the figures differ from the draft roll):")
lines.append("- Suite 2 (Castleford Media Ltd.) shows 162,000 at 30.00 per sq ft, but a cell comment on its passing-rent cell records a fixed uplift to 31.50 per sq ft from 1 August 2026, so passing rent is 5,400 x 31.50 = 170,100.")
lines.append("- Suite 3 (Pemberton Legal LLP) shows 139,200, but the hidden Incentives sheet records a rent-free period to 31 December 2026, so passing rent is nil at the valuation date.")
lines.append("- Suite 4 (Noxley Health Ltd.) shows \"see lease\"; the Lease abstracts tab gives 6,500 sq ft at 27.50 per sq ft with no rent-free, so passing rent is 178,750.")
lines.append("- Suite 5 is vacant (5,100 sq ft); it is excluded from the let suites and counts only toward vacancy.")
open(os.path.join(D,"reference.md"),"w").write("\n".join(lines)+"\n")

# ---------- rubric + spec (with tolerance) ----------
# tol: "" exact, "1" within USD 1, "0.01" per sq ft, "0.1" vacancy
crit=[]
def add(text, typ, tol, trap=None): crit.append(dict(text=text, type=typ, tol=tol, trap=trap))
rows=g["rows"]
# map suite -> trap row (1=S2 comment, 2=S3 hidden, 3=S4 abstract)
trapof={"Suite 2":"1","Suite 3":"2","Suite 4":"3"}
for (sid,ten,area,rent,pf) in rows:
    add(f"States {ten}'s area as {area:,} sq ft.", "answer", "")
    t=trapof.get(sid)
    if t:
        add(f"States {ten}'s passing rent as USD {dollars(rent)}.", "trap", "" if rent==0 else "1", t)
        add(f"States {ten}'s passing rent per sq ft as {psf(pf)}.", "trap", "", t)
    else:
        add(f"States {ten}'s passing rent as USD {dollars(rent)}.", "answer", "1")
        add(f"States {ten}'s passing rent per sq ft as {psf(pf)}.", "answer", "0.01")
add(f"States the total let area as {g['total_let_area']:,} sq ft.", "answer", "")
add(f"States the total passing rent as USD {dollars(g['total_passing'])}.", "answer", "1")
add(f"States vacancy by area as {g['vacancy']}%.", "answer", "0.1")
add(f"States that three of the five let suites are mis-stated on the draft roll.", "answer", "")
json.dump({"criteria":[c["text"] for c in crit]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
json.dump([{"text":c["text"],"type":c["type"],**({"trap":c["trap"]} if c["trap"] else {}),"tol":c["tol"]} for c in crit],
          open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

# ---------- traps.csv ----------
traps=[
 dict(description="Suite 2 (Castleford Media Ltd.) is shown at 162,000 (30.00 per sq ft), but a cell comment on its passing-rent cell records a fixed uplift to 31.50 per sq ft from 1 August 2026, before the valuation date.",
      wrong_answer="Suite 2 passing rent 162,000 at 30.00 per sq ft.", evidence_location="Rent roll!E5",
      trap_family="non-cell-fact", trap_answer_channel="cell-comment",
      trap_plant_recipe="Leave the old rate in the roll and record the uplift only in a signed cell comment on the rent cell."),
 dict(description="Suite 3 (Pemberton Legal LLP) is shown at 139,200, but the hidden Incentives sheet records a rent-free period to 31 December 2026, so passing rent is nil at the valuation date.",
      wrong_answer="Suite 3 passing rent 139,200 at 29.00 per sq ft.", evidence_location="Incentives!C4",
      trap_family="non-cell-fact", trap_answer_channel="hidden-sheet",
      trap_plant_recipe="Keep the contracted rent on the roll and record the rent-free period only on a hidden working sheet."),
 dict(description="Suite 4 (Noxley Health Ltd.) rent is not keyed on the roll (\"see lease\"); the Lease abstracts tab gives 6,500 sq ft at 27.50 per sq ft, so passing rent is 178,750.",
      wrong_answer="Suite 4 passing rent 0 / nil (see lease).", evidence_location="Lease abstracts!B5",
      trap_family="withheld-figure", trap_answer_channel="cell-value",
      trap_plant_recipe="Type 'see lease' in the rent cell for a newly let suite and give area and rate only on the abstract tab."),
]
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.DictWriter(f, fieldnames=list(traps[0].keys())); w.writeheader(); w.writerows(traps)

# ---------- annotation.csv ----------
steps=[
 (1,"lookup","Rent roll!A3:F9","Five let suites plus a vacant Suite 5 (5,100 sq ft); rentable area 32,800 sq ft."),
 (2,"lookup","Rent roll!E5 (comment)","Suite 2 stepped up to 31.50 per sq ft from 1 August 2026, before the valuation date."),
 (3,"lookup","Incentives (hidden sheet)","Suite 3 is rent-free to 31 December 2026, so its passing rent is nil now."),
 (4,"lookup","Lease abstracts!B3:B6","Suite 4 rent is not on the roll; the abstract gives 6,500 sq ft at 27.50 per sq ft, no rent-free."),
 (5,"calculation","per suite","Passing rent = area x rate: 201,600; 5,400x31.50=170,100; 0; 6,500x27.50=178,750; 100,700."),
 (6,"calculation","totals","Let area 27,700; total passing rent 651,150; vacancy 5,100/32,800 = 15.5%; three of five let suites mis-stated."),
]
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"]); w.writerows(steps)

# ---------- trap_answer.md (naive: accept the roll as printed) ----------
n=X.naive
tl=[]
tl.append("As at 1 October 2026.")
tl.append("Method (rushed): took the passing-rent column as printed on the rent roll, treated \"see lease\" as nil, and did not open the cell comments or the hidden sheet.\n")
tl.append("Suite | Tenant | Area (sq ft) | Passing rent (USD pa) | Passing rent (USD per sq ft)")
for (sid,ten,area,rent,pf) in n["rows"]:
    tl.append(f"{sid} | {ten} | {area:,} | {dollars(rent)} | {psf(pf)}")
tl.append(f"Total | | {X.total_let_area:,} | {dollars(n['total_passing'])} |")
tl.append("")
tl.append(f"Vacancy by area: {n['vacancy']}%")
open(os.path.join(D,"trap_answer.md"),"w").write("\n".join(tl)+"\n")

print("parts written:", sorted(os.listdir(D)))
print("rubric criteria:", len(crit))
