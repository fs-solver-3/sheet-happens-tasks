"""Derive every text part of the task from design.py + workbook.xlsx (no typed numbers)."""
import os, sys, json, csv, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
G = {r["site"]: r for r in D.golden()}
T = {r["site"]: r for r in D.trap_answer()}
SITES = ["Ashford", "Sittingbourne", "Hastings", "Crawley", "Maidstone"]
COLS = [("kwh", "Metered kWh"), ("kvarh", "Chargeable kVArh"), ("max_kva", "Maximum demand kVA"),
        ("cap_kva", "Chargeable capacity kVA"), ("exc_kva", "Exceeded capacity kVA"), ("gbp", "DUoS charge GBP")]


def r1(x): return round(x + 1e-9, 1)
def r2(x): return round(x + 1e-9, 2)
def fmt(k, x): return f"{r2(x):,.2f}" if k == "gbp" else f"{r1(x):,.1f}"


def total(R): return r2(sum(r2(R[s]["gbp"]) for s in SITES))


def table(R):
    out = ["| Site | " + " | ".join(c for _, c in COLS) + " |", "|---|" + "---|" * len(COLS)]
    for s in SITES:
        out.append(f"| {s} | " + " | ".join(fmt(k, R[s][k]) for k, _ in COLS) + " |")
    out.append("")
    over = [x for x in SITES if R[x]["exc_kva"] > 0]
    out.append("Sites above MIC: " + (", ".join(over) if over else "none"))
    out.append(f"Total DUoS: GBP {total(R):,.2f}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------ rubric lines (order = lattice groups)
LINES = [  # (site, key, trap)
    ("Crawley", "kwh", None),
    ("Ashford", "kwh", "ct-ratio"), ("Ashford", "kvarh", "ct-ratio"), ("Ashford", "max_kva", "ct-ratio"), ("Ashford", "gbp", "ct-ratio"),
    ("Sittingbourne", "kwh", "dup-day"), ("Sittingbourne", "kvarh", "dup-day"), ("Sittingbourne", "gbp", "dup-day"),
    ("Hastings", "kvarh", "aggregation"), ("Hastings", "max_kva", "aggregation"), ("Hastings", "gbp", "aggregation"),
    ("Crawley", "max_kva", "kva-peak"), ("Crawley", "exc_kva", "kva-peak"), ("Crawley", "gbp", "kva-peak"),
    ("Maidstone", "cap_kva", "mic-date"), ("Maidstone", "exc_kva", "mic-date"), ("Maidstone", "gbp", "mic-date"),
    ("MICLINE", None, "all"),
    ("TOTAL", "gbp", "all"),
]
TRAPNO = {"ct-ratio": "1", "dup-day": "2", "aggregation": "3", "kva-peak": "4", "mic-date": "5"}
NAME = dict(COLS)
TOL = {"kwh": 0.1, "kvarh": 0.1, "max_kva": 0.1, "cap_kva": 0.1, "exc_kva": 0.1, "gbp": 0.02}
UNIT = {"kwh": " kWh", "kvarh": " kVArh", "max_kva": " kVA", "cap_kva": " kVA", "exc_kva": " kVA", "gbp": ""}

crit, spec, mlines = [], [], []
for site, k, trap in LINES:
    if site == "TOTAL":
        v = total(G); tol = 0.02
        crit.append(f"The closing line gives Total DUoS as GBP {v:,.2f} and no other figure for it.")
        mlines.append({"regex": r"Total DUoS[^\n\d]*?([\d,]+\.\d+)", "value": v, "tol": tol})
    elif site == "MICLINE":
        tol = ""
        crit.append("The Sites above MIC line names Crawley and no other site.")
        mlines.append({"present": r"Sites above MIC\W*[^\n]*Crawley",
                       "absent": r"Sites above MIC\W*[^\n]*(Ashford|Sittingbourne|Hastings|Maidstone)"})
    else:
        v = G[site][k]; tol = TOL[k]
        shown = ("GBP " + fmt(k, v)) if k == "gbp" else fmt(k, v) + UNIT[k]
        crit.append(f"The answer table shows {site} {NAME[k].replace(' GBP', '')} as {shown} and no other figure for it.")
        col = [c for c, _ in COLS].index(k)
        rx = r"\|\s*\**" + site + r"\**[^|\n]*\|" + r"(?:[^|\n]*\|){" + str(col) + r"}\s*\**(?:GBP|£)?\s*(\(?-?[\d,]+(?:\.\d+)?\)?)"
        mlines.append({"regex": rx, "value": round(v, 4) if k != "gbp" else r2(v), "tol": tol})
    typ = "answer" if trap in (None, "all") else "trap"
    spec.append({"text": crit[-1], "type": typ, "trap": TRAPNO.get(trap), "tol": str(tol)})
    mlines[-1]["text"] = crit[-1]

json.dump({"criteria": crit}, open(os.path.join(HERE, "rubric.json"), "w"), indent=1)
json.dump(spec, open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1)
json.dump({"_comment": "rubric order; table column regexes", "lines": mlines},
          open(os.path.join(HERE, "mirror_score.json"), "w"), indent=1)

open(os.path.join(HERE, "reference.md"), "w").write(table(G))
open(os.path.join(HERE, "trap_answer.md"), "w").write(table(T))

# ------------------------------------------------------------ evidence cells, found in the workbook
wb = load_workbook(os.path.join(HERE, "workbook.xlsx"))


def find(sheet, pattern, col=None):
    ws = wb[sheet]
    for row in ws.iter_rows():
        for c in row:
            if col and c.column_letter != col:
                continue
            if c.value is not None and re.search(pattern, str(c.value)):
                return f"'{sheet}'!{c.coordinate}"
    raise SystemExit(f"evidence not found: {sheet} {pattern}")


hh = wb["HH download"]
sit_mp = int(D.SITES[1]["meters"][0][0])
est_ref = act_ref = None
for row in hh.iter_rows(min_row=2):
    if row[0].value == sit_mp and row[1].value.date() == D.SIT_GAP_DAY and row[2].value == 1:
        if row[6].value == "E" and not est_ref: est_ref = f"'HH download'!G{row[0].row}"
        if row[6].value == "A": act_ref = f"'HH download'!G{row[0].row}"
n_hh = hh.max_row - 1

traps = [
    dict(description="Ashford's CTs were changed from 400/5 to 600/5 at 10:30 on 12 August (meter works log). The meter details on file still show multiplier 80, so every half hour from SP22 on 12 August must be multiplied by 120. The download shows the step down in meter units at that point.",
         wrong_answer=f"Ashford metered kWh {r1(T['Ashford']['kwh']):,.1f}, chargeable kVArh {r1(T['Ashford']['kvarh']):,.1f}, DUoS GBP {r2(T['Ashford']['gbp']):,.2f} (multiplier 80 all month)",
         evidence_location="; ".join([find("Meter works log", r"600/5"), find("Meter details", r"^400/5$"), find("Correspondence", r"chiller line went live")]),
         trap_family="superseded-content", trap_answer_channel="cell-value",
         trap_plant_recipe="Meter technical details left at the old CT ratio; the change is only in the MOP works log and visible as a one-third drop in meter units."),
    dict(description="Sittingbourne's 21 August data was first sent as an estimate (status E, a copy of 14 August). The actual readings arrived on 24 August and were appended at the end of the download. Use the actual rows only.",
         wrong_answer=f"Sittingbourne metered kWh {r1(T['Sittingbourne']['kwh']):,.1f} (both copies of 21 August summed)",
         evidence_location="; ".join([est_ref, act_ref, find("Meter works log", r"No dial-in since 21/08"), find("Correspondence", r"double shift")]),
         trap_family="dirty-data", trap_answer_channel="cell-value",
         trap_plant_recipe="Estimated day kept in the main block and the actual day appended at the bottom with a later Received date."),
    dict(description="Hastings' two MPANs are aggregated for DUoS billing under one MIC, so chargeable kVArh and maximum demand are worked on the summed half-hourly values (para 2.42 and 2.51). Per-MPAN working charges the second incomer's leading kVArh that the main incomer's lagging kVArh offsets.",
         wrong_answer=f"Hastings chargeable kVArh {r1(T['Hastings']['kvarh']):,.1f}, maximum demand {r1(T['Hastings']['max_kva']):,.1f} kVA (per MPAN then added)",
         evidence_location="; ".join([find("Sites", r"aggregated for DUoS billing"), find("Charging statement", r"^2\.51$", "A"), find("Charging statement", r"^2\.42$", "A")]),
         trap_family="aggregation", trap_answer_channel="cell-value",
         trap_plant_recipe="Aggregation stated in the site register notes; the summation rule is in the charging statement extract."),
    dict(description="Crawley's maximum demand is 2 x SQRT(AI^2 + max(RI, RE)^2) for each half hour (para 2.41). The peak is 14:00 on 18 August, when the capacitor bank tripped: 448 kWh with 264 kVArh, which gives 1,040.0 kVA, so 40.0 kVA is over the 1,000 kVA MIC. Working on kW alone gives a peak under the MIC.",
         wrong_answer=f"Crawley maximum demand {r1(T['Crawley']['max_kva']):,.1f} kVA, exceeded capacity 0.0 kVA",
         evidence_location="; ".join([find("Charging statement", r"^2\.41$", "A"), find("Meter works log", r"capacitor bank tripped")]),
         trap_family="unit-or-basis", trap_answer_channel="cell-value",
         trap_plant_recipe="Peak kVA half hour is not the peak kWh half hour; it comes from a reactive surge."),
    dict(description="Maidstone's MIC reduction from 1,250 to 900 kVA was received by the DNO on 14 August. Para 2.39 applies the new MIC from the start of the next billing period, so August is charged on 1,250 kVA with no exceeded capacity. The site register shows 900 kVA from 14 August.",
         wrong_answer=f"Maidstone chargeable capacity 900.0 kVA, exceeded capacity {r1(T['Maidstone']['exc_kva']):,.1f} kVA",
         evidence_location="; ".join([find("Correspondence", r"we received your request on 14 August"), find("Charging statement", r"^2\.39$", "A"), find("Sites", r"compressor house closed")]),
         trap_family="decoy-value", trap_answer_channel="pasted-email",
         trap_plant_recipe="Register updated to the new MIC from the request date; the rule that defers it to the next billing period is in the statement."),
]
with open(os.path.join(HERE, "traps.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(traps[0].keys()))
    w.writeheader()
    for t in traps:
        w.writerow(t)

golden_figs = {f"{s} {NAME[k]}": (r2(G[s][k]) if k == "gbp" else r1(G[s][k])) for s, k, _ in LINES if s not in ("TOTAL", "MICLINE")}
golden_figs["Total DUoS"] = total(G)
json.dump(golden_figs, open(os.path.join(HERE, "golden_figures.json"), "w"), indent=1)
print(table(G))
print("trap answer total", total(T), "| HH rows", n_hh)
