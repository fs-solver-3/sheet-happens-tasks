import json, csv, os
import design as X
D = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(os.path.join(D, "refs.json"))); g, n = X.golden, X.naive
m = lambda v: f"USD {v:,.2f}"
P = lambda f: open(os.path.join(D, f), "w", newline="")
s = lambda t: X.solve(t)[0]
row = lambda p: 5 + [b["pro"] for b in X.B].index(p)
TR = [("D", f"Shipments just under a weight break are charged as if they reached it when that is cheaper (deficit weight rating). The statement charges nine of them at their own break. The agreement does not spell the rule out; clause 5.2 refers to the tariff as applied this year, and {X.NDEF} of the {len(X.HIST)} paid bills on file follow the rule exactly.", f"Uses the own weight break: 481102 {m(s('D')['481102'])} instead of {m(g['481102'])}.", f"Paid bills!H{R['hist']}", "withheld-figure", "cell-value", "Left the weight-break convention out of the agreement and billed nine shipments without it, while all paid bills follow it."),
 ("B", "Two reweigh certificates carry a PRO with two digits swapped. 481121 belongs to 481112 and 481131 to 481113: both were scaled before the PRO they name was picked up, and their pieces and ZIP match the other shipment.", f"Applies them as filed: 481121 {m(s('B')['481121'])} instead of {m(g['481121'])}.", f"Reweighs!C{R['cert']['481121']}", "dirty-data", "cell-value", "Swapped two digits in the PRO on two certificates; scale date, pieces and ZIP prove the right one."),
 ("C", "The discount rises to 64% for pickups from 1 October 2026. The statement uses 62% throughout.", f"Uses 62%: 481127 {m(s('C')['481127'])} instead of {m(g['481127'])}.", "Agreement!B13", "superseded-content", "cell-value", "Billed October pickups at the earlier discount.")]
with P("traps.csv") as f: w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"]); w.writerows(t[1:] for t in TR)
json.dump({"rows": [{"1": t[1], "2": t[2], "3": t[3], "4": {"sel": t[4]}, "5": {"sel": t[5]}, "6": t[6]} for t in TR]}, P("traps_spec.json"), indent=0)
TN = {t[0]: str(i + 1) for i, t in enumerate(TR)}; C = []
def add(p, t): C.append(dict(text=f"States the correct charge for PRO {p} as {m(g[p])}, and no other figure for it.", type="trap" if t else "answer", tol="0.05", **({"trap": TN[t]} if t else {})))
for b in X.B:
    if b["role"] in "DB": add(b["pro"], b["role"])
for p in ("481127", "481128", "481129"): add(p, "C")
add("481106", None)
C.append(dict(text=f"States the total overcharge (statement total minus total of the correct charges) as {m(X.OVER)}.", type="answer", tol="0.50"))
json.dump({"criteria": [c["text"] for c in C]}, P("rubric.json"), indent=2); json.dump(C, P("rubric_spec.json"), indent=0)
T = "PRO | Correct charge (USD)"
P("reference.md").write("\n".join(["Method. Net line-haul is weight x rate x (1 - discount), at the shipment's own break or a higher break's minimum weight when cheaper, not below USD 88, plus 21.5% fuel.", ""] + ["- " + t[1] for t in TR] + ["", T] + [f"{p} | {v:,.2f}" for p, v in g.items()] + ["", f"Total correct charges: {m(X.GT)}", f"Total overcharge: {m(X.OVER)} (statement total {m(X.TB)} minus {m(X.GT)})", ""] + [f"The correct charge for PRO {p} is {m(v)}." for p, v in g.items()]) + "\n")
P("trap_answer.md").write("\n".join(["Re-rated each line at its own weight break and 62%, with the reweighs as filed.", "", T] + [f"{p} | {v:,.2f}" for p, v in n.items()] + ["", f"Total correct charges: {m(X.NT)}", f"Total overcharge: {m(X.r2(X.TB - X.NT))}"]) + "\n")
S = [("lookup", "Agreement!A5:F33", "Rates, discount by pickup date, USD 88 minimum, fuel by month (21.5% for September and October), certified reweigh replaces weight, tariff as applied."),
 ("lookup", f"Paid bills!G{R['hist']}:H{R['hist']}", "Paid bills just under a break were charged at the next break's minimum weight."), ("lookup", "Reweighs!A5:F8", "481121 is really 481112 and 481131 is really 481113."),
 ("lookup", "Shipping log!A5:G37", "Pieces, ZIP and ship dates for each PRO."), ("calculation", f"Statement!F{R['ns']+3}", f"Re-rate all 33. Total {m(X.GT)}; overcharge {m(X.TB)} - {m(X.GT)} = {m(X.OVER)}.")]
with P("annotation.csv") as f: w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"]); w.writerows((i, *x) for i, x in enumerate(S, 1))
json.dump({"rows": [{"1": str(i), "2": x[0], "3": x[1], "4": x[2]} for i, x in enumerate(S, 1)]}, P("annotation_spec.json"), indent=0)
json.dump({"title": "Tarrant Valley LTL statement check", "domain": "logistics", "combos": {"Category": "Review a Draft", "Workbook type": "System-Of-Record", "Kind of task": "Structured-Report", "Main ask": "Compute"}, "multi": {"Where the decisive fact lives": ["Cell-Value"]}, "time": 4.3,
 "aiuse": "DRAFT for you to edit: I used an AI assistant to research the idea, design the traps, and generate the workbook, the golden answer and the rubric. The task was rebuilt several times after AI test runs."}, P("labels_spec.json"), indent=1)
print("rubric", len(C))
