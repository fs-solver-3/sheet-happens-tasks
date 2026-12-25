"""Write the Desk-only parts for ravelstone-hh-bills (v8b): annotation.csv + annotation_spec.json (Your steps),
traps_spec.json (Traps grid), labels_spec.json (Labels card), aiuse.md. Reads traps.csv from make_parts.py."""
import csv, json, os, random
HERE = os.path.dirname(os.path.abspath(__file__))
P = lambda f: os.path.join(HERE, f)

STEPS = [
    ("lookup", "'DUoS tariff 2026-27'!A7",
     "All five sites are LV Site Specific (Sites tab LLFC 72-74). Band 2/3/4 rates: red 11.311, amber 0.389, green 0.121 p/kWh; fixed 65.81 / 89.87 / 182.28 p/MPAN/day; capacity and exceeded capacity 8.57 p/kVA/day; reactive 0.361 p/kVArh."),
    ("lookup", "'DUoS tariff 2026-27'!B24",
     "Red 16:00-19:00 Mon-Fri, amber 07:00-16:00 and 19:00-23:00 Mon-Fri, green all other times and all weekend. August 2026 has 31 days; the 31st is the summer bank holiday, which the table treats as a weekday."),
    ("lookup", "'Meter works log'!B19",
     "Ashford's CT change is job KMS-260812-01 (row 19). B19 holds 8 December 2026, but job refs are dated year-month-day (260812 = 12 August), the row sits between the 05/08 and 19/08 jobs, and the job-sheet scan at 'Meter works log'!J3 is dated 12/08/2026. So B19 was keyed month first and the job was 12 August, a keying error corrected under Read me A21. The scan shows the CTs changed from 400/5 A to 500/5 A, re-energised 10:30. Use multiplier 80 to SP21 on 12 August and 100 from SP22; the meter details still show 80."),
    ("lookup", "'Meter details'!E5",
     "The engineer's comment on Hastings' second-incomer CT says the nameplates read 400/5 A, so the multiplier is 80 for the whole month, not the 60 held on file."),
    ("calculation", "'HH download'!G2450",
     "Sittingbourne 21 August is in the download twice. The copy received 22/08, during the dial-in outage logged at 'Meter works log'!G21, repeats 14 August value for value, so it is an estimate. Keep only the appended actual received 24/08."),
    ("calculation", "'HH download'!B5954",
     "Crawley's 48 rows dated 8 January 2026 (shown 08/01/2026) were received 02/08/2026. They sit at the start of Crawley's August block, and Crawley has no other 1 August rows, so they are Saturday 1 August keyed month first (corrected under Read me A21). Keep them as 1 August, all green band. SP21 holds the site's peak: 448 kWh and 264 kVArh."),
    ("calculation", "'HH download'!D2",
     "Multiply AI, RI and RE by each MPAN's multiplier to get primary units. Sum Hastings' two MPANs half hour by half hour (shared account HAS-01, para 2.42 and 2.51) before the kVA and kVArh steps."),
    ("calculation", "'Charging statement'!B10",
     "For each half hour, kVA = 2 x SQRT(AI^2 + max(RI, RE)^2). Maximum demand is the highest value in the month. Exceeded capacity = max(maximum demand - MIC, 0), charged at 8.57 p/kVA/day for all 31 days."),
    ("calculation", "'Charging statement'!B19",
     "For each half hour, chargeable kVArh = max(max(RI, RE) - 0.33 x AI, 0). Sum over the month and charge at 0.361 p/kVArh."),
    ("lookup", "'Corvel July invoice'!F4",
     "The site register still shows Ashford 1,100 and Crawley 1,000 kVA from 2021 and 2017, but Corvel's July invoice (network charges passed through at cost) bills capacity at 1,200 and 1,100 kVA, and matches the register for the other three sites. Crawley's July maximum demand of 1,061.3 kVA has no exceeded capacity charge, which only fits an MIC of at least that, the works log shows SEPN upgrading both sites' cut-outs and service fuses for a supply capacity increase on 26 and 29 June ('Meter works log'!G13 and G14), and the 20 August register email covers only the two reductions. So SEPN raised both MICs from 1 July and the register was not updated (corrected under Read me A21); para 2.37 and 2.40 charge the agreed MIC, so August uses 1,200 and 1,100 kVA."),
    ("lookup", "'Charging statement'!B7",
     "2.39 applies a reduced MIC from the next billing period; 2.39A is struck through. Sittingbourne (received 3 Aug) and Maidstone (received 14 Aug) are therefore charged on 950 and 1,250 kVA for August, not the register's 850 and 900."),
    ("calculation", "'Sites'!G2",
     "DUoS = red/amber/green kWh x unit rates + fixed x MPANs x 31 + MIC x 8.57 x 31 + exceeded kVA x 8.57 x 31 + chargeable kVArh x 0.361, converted from pence to GBP. Hastings pays two fixed charges. No site's maximum demand is above its MIC (Ashford 1,107.0 vs 1,200; Crawley 1,040.0 vs 1,100), so Sites above MIC is None. Total " + f"{json.load(open(P('golden_figures.json')))['Total DUoS']:,.2f}" + "."),
]

rows = [{"step": str(i + 1), "kind": k, "location": l, "detail": d} for i, (k, l, d) in enumerate(STEPS)]
with open(P("annotation.csv"), "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["step", "kind", "location", "detail"]); w.writeheader(); w.writerows(rows)
json.dump({"rows": [{"1": r["step"], "2": r["kind"], "3": r["location"], "4": r["detail"]} for r in rows]},
          open(P("annotation_spec.json"), "w"), indent=1)

traps = list(csv.DictReader(open(P("traps.csv"))))
json.dump({"rows": [{"1": t["description"], "2": t["wrong_answer"], "3": t["evidence_location"],
                     "4": {"sel": t["trap_family"]}, "5": {"sel": t["trap_answer_channel"]}, "6": t["trap_plant_recipe"]}
                    for t in traps]}, open(P("traps_spec.json"), "w"), indent=1)

AIUSE = ("I came up with the scenario and wrote the prompt myself. I used Claude to look up the real SEPN charging statement "
         "and tariff rules and to help design the traps. Claude also generated the workbook, golden answer, rubric, trap answer "
         "and step notes from one script.\n\nI ran several local tests with an AI model to see how hard the task was, then "
         "changed the traps a few times based on the results.")
if not os.path.exists(P("aiuse.md")):
    open(P("aiuse.md"), "w").write(AIUSE + "\n")

lab_path = P("labels_spec.json")
old = json.load(open(lab_path)) if os.path.exists(lab_path) else {}
labels = {
    "title": "Ravelstone Foods – August 2026 DUoS shadow bill (5 LV sites)",
    "domain": "energy",
    "combos": {"Category": "Extract with rules", "Workbook type": "System of record",
               "Kind of task": "Structured report", "Main ask": "Compute"},
    "multi": {"Where the decisive fact lives": ["A picture in the sheet"]},
    "time": old.get("time") or round(random.uniform(3, 5), 1),
    "aiuse": open(P("aiuse.md")).read().strip(),
}
json.dump(labels, open(lab_path, "w"), indent=1)
print(len(rows), "steps;", len(traps), "traps; time", labels["time"])
