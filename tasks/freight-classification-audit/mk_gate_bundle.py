"""Build a gate_lint bundle (builder/README format) from this task's parts into ./gate/."""
import json, csv, os, re, shutil
D = os.path.dirname(os.path.abspath(__file__)); G = os.path.join(D, "gate"); os.makedirs(G, exist_ok=True)
shutil.copy(os.path.join(D, "prompt.md"), os.path.join(G, "prompt.txt"))
shutil.copy(os.path.join(D, "reference.md"), os.path.join(G, "golden.txt"))
shutil.copy(os.path.join(D, "trap_answer.md"), os.path.join(G, "trap_answer.txt"))
shutil.copy(os.path.join(D, "workbook.xlsx"), os.path.join(G, "workbook.xlsx"))
spec = json.load(open(os.path.join(D, "rubric_spec.json")))
rub = [{"text": c["text"], "tolerance": "exact" if c["tol"] == "0" else f"within GBP {c['tol']}",
        "source": f"Trap {c['trap']}" if c.get("trap") else "Golden", "weight": 5, "must_pass": i == len(spec) - 2} for i, c in enumerate(spec)]
json.dump(rub, open(os.path.join(G, "rubric.json"), "w"), indent=1)
tr = list(csv.DictReader(open(os.path.join(D, "traps.csv"))))
json.dump([{"id": f"T{i+1}", "what": t["description"], "wrong_answer": t["wrong_answer"], "evidence": [e.strip() for e in t["evidence_location"].split(";")],
            "family": t["trap_family"], "channel": t["trap_answer_channel"], "recipe": t["trap_plant_recipe"]} for i, t in enumerate(tr)],
          open(os.path.join(G, "traps.json"), "w"), indent=1)
figs = {}
for c in spec:
    for v in re.findall(r"\d[\d,]*\.\d\d", c["text"]): figs[c["text"][:40]] = float(v.replace(",", ""))
json.dump(figs, open(os.path.join(G, "golden_figures.json"), "w"), indent=1)
print("gate bundle ->", G)
