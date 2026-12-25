"""gen_desk.py - Desk upload specs for thornbury-stock-count: annotation_spec.json (Your steps grid),
traps_spec.json (Traps grid), labels_spec.json (Labels card). Reads annotation.csv and traps.csv from gen_parts.py.
AI use is left empty: the user fills it in."""
import csv, json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)

rows = list(csv.DictReader(open(P("annotation.csv"))))
json.dump({"rows": [{"1": r["step"], "2": r["kind"], "3": r["location"], "4": r["detail"]} for r in rows]},
          open(P("annotation_spec.json"), "w"), indent=1)

traps = list(csv.DictReader(open(P("traps.csv"))))
json.dump({"rows": [{"1": t["description"], "2": t["wrong_answer"], "3": t["evidence_location"],
                     "4": {"sel": t["trap_family"]}, "5": {"sel": t["trap_answer_channel"]}, "6": t["trap_plant_recipe"]}
                    for t in traps]}, open(P("traps_spec.json"), "w"), indent=1)

lab_path = P("labels_spec.json")
old = json.load(open(lab_path)) if os.path.exists(lab_path) else {}
labels = {
    "title": "Thornbury Hydraulics – Plant 2 FY26 year-end stock count adjustment",
    "domain": "manufacturing",
    "combos": {"Category": "Extract with rules", "Workbook type": "System of record",
               "Kind of task": "Structured report", "Main ask": "Compute"},
    "multi": {"Where the decisive fact lives": ["A picture in the sheet"]},
    "time": old.get("time") or round(random.uniform(3, 5), 1),
    "aiuse": "",
}
json.dump(labels, open(lab_path, "w"), indent=1)
print(len(rows), "steps;", len(traps), "traps; time", labels["time"])
