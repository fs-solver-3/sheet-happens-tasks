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
    out.append("Sites above MIC: " + (", ".join(over) if over else "None"))
    out.append(f"Total DUoS: GBP {total(R):,.2f}")
    return "\n".join(out) + "\n"


# ------------------------------------------------------------ rubric lines (order = lattice groups)
LINES = [  # (site, key, trap)
    ("Maidstone", "kwh", None),
    ("Ashford", "kwh", "ct-ratio"), ("Ashford", "max_kva", "ct-ratio"),
    ("Ashford", "cap_kva", "mic-up"), ("Ashford", "exc_kva", "mic-up"), ("Ashford", "gbp", "mic-up"),
    ("Sittingbourne", "kwh", "dup-day"),
    ("Hastings", "kwh", "has-ct"), ("Hastings", "kvarh", "aggregation"), ("Hastings", "gbp", "has-ct"),
    ("Crawley", "max_kva", "kva-peak"),
    ("Crawley", "cap_kva", "mic-up"), ("Crawley", "exc_kva", "mic-up"), ("Crawley", "gbp", "mic-up"),
    ("Sittingbourne", "cap_kva", "mic-date"), ("Sittingbourne", "gbp", "mic-date"),
    ("Maidstone", "cap_kva", "mic-date"), ("Maidstone", "exc_kva", "mic-date"), ("Maidstone", "gbp", "mic-date"),
    ("MICLINE", None, "all"),
    ("TOTAL", "gbp", "all"),
]
TRAPNO = {"ct-ratio": "1", "dup-day": "2", "aggregation": "3", "kva-peak": "4", "mic-date": "5", "has-ct": "6", "mic-up": "7"}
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
        over = [x for x in SITES if G[x]["exc_kva"] > 0]
        rest = [x for x in SITES if x not in over]
        if not over:
            crit.append("The Sites above MIC line says None and names no site.")
            mlines.append({"present": r"Sites above MIC\W*[^\n]*\bnone\b",
                           "absent": r"Sites above MIC\W*[^\n]*(" + "|".join(rest) + ")"})
        else:
            crit.append("The Sites above MIC line names " + " and ".join(over) + " and no other site.")
            mlines.append({"present": r"Sites above MIC\W*[^\n]*" + r"[^\n]*".join(over) if len(over) == 1 else
                           r"Sites above MIC\W*(?=[^\n]*" + r")(?=[^\n]*".join(over) + r")",
                           "absent": r"Sites above MIC\W*[^\n]*(" + "|".join(rest) + ")"})
    else:
        v = G[site][k]; tol = TOL[k]
        shown = ("GBP " + fmt(k, v)) if k == "gbp" else fmt(k, v) + UNIT[k]
        crit.append(f"The answer table shows {site} {NAME[k].replace(' GBP', '')} as {shown} and no other figure for it.")
        col = [c for c, _ in COLS].index(k)
        rx = r"\|\s*\**" + site + r"\**[^|\n]*\|" + r"(?:[^|\n]*\|){" + str(col) + r"}\s*\**(?:GBP|£)?\s*(\(?-?[\d,]+(?:\.\d+)?\)?)\s*(?:kWh|kVArh|kVA)?\s*\**\s*\|"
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
hits = [row[0].row for row in hh.iter_rows(min_row=2)
        if row[0].value == sit_mp and row[1].value.date() == D.SIT_GAP_DAY and row[2].value == 1]
assert len(hits) == 2
est_ref, act_ref = (f"'HH download'!G{x}" for x in hits)
n_hh = hh.max_row - 1
has_ct_ref = next(f"'Meter details'!{row[4].coordinate}" for row in wb["Meter details"].iter_rows(min_row=2) if row[4].comment)
cr_mp = int(D.SITES[3]["meters"][0][0])
cr_rows = [row[0].row for row in hh.iter_rows(min_row=2) if row[0].value == cr_mp and row[1].value.date() == __import__("datetime").date(2026, 1, 8)]
assert len(cr_rows) == 48
crawley_ref = f"'HH download'!B{cr_rows[0]}"
crawley_ref2 = f"'HH download'!G{cr_rows[0]}"

traps = [
    dict(description=f"Ashford's metering CTs were replaced during the planned outage at 10:30 on 12 August, when the chiller line added load, so the meter units look level across the change. The new ratio (500/5 A, multiplier 100 instead of 80) is only on the uncaptioned scan of the MOP job sheet on the Meter works log tab; the log row mentions only the outage and is dated 08/12/2026 because the date was keyed month first (job ref KMS-260812-01). The meter details still show 80. With 100 from SP22 on 12 August, Ashford's peak is {r1(G['Ashford']['max_kva']):,.1f} kVA at 14:30 on 20 August.",
         wrong_answer=f"Ashford metered kWh {r1(T['Ashford']['kwh']):,.1f}, maximum demand {r1(T['Ashford']['max_kva']):,.1f} kVA (multiplier 80 all month)",
         evidence_location=", ".join(["'Meter works log'!J3", find("Meter works log", r"^KMS-260812-01$"), find("Meter details", r"^400/5$")]),
         trap_family="superseded-content", trap_answer_channel="embedded-image",
         trap_plant_recipe="Meter technical details left at the old CT ratio; the new ratio is only on an uncaptioned job-sheet scan, and the log row for the job is dated month first (08/12/2026)."),
    dict(description="Sittingbourne's 21 August appears twice in the download. The first copy was sent on 22 August while the meter could not be dialled (works log: no dial-in from 21/08 00:00 until 23/08) and is a value-for-value copy of Friday 14 August, so it is an estimate. The second copy, sent on 24 August after comms were restored and appended at the end of the download, is the actual data. Use the second copy only.",
         wrong_answer=f"Sittingbourne metered kWh {r1(T['Sittingbourne']['kwh']):,.1f} (both copies of 21 August summed)",
         evidence_location=", ".join([est_ref, act_ref, find("Meter works log", r"No dial-in since 21/08"), find("Meter works log", r"^KMS-260823-02$")]),
         trap_family="dirty-data", trap_answer_channel="cell-value",
         trap_plant_recipe="No status column: the estimate sits in the main block (received 22/08, during the comms outage, identical to 14 August) and the actual day is appended at the bottom (received 24/08)."),
    dict(description="Hastings' two MPANs share one DUoS account (HAS-01) and one 880 kVA MIC, i.e. they are aggregated for billing, so chargeable kVArh and maximum demand are worked on the summed half-hourly values (para 2.42 and 2.51). Per-MPAN working charges the second incomer's leading kVArh that the main incomer's lagging kVArh offsets.",
         wrong_answer=f"Hastings chargeable kVArh {r1(T['Hastings']['kvarh']):,.1f}, maximum demand {r1(T['Hastings']['max_kva']):,.1f} kVA (per MPAN then added)",
         evidence_location=", ".join([find("Sites", r"^HAS-01$"), find("Charging statement", r"^2\.51$", "A"), find("Charging statement", r"^2\.42$", "A")]),
         trap_family="aggregation", trap_answer_channel="cell-value",
         trap_plant_recipe="Aggregation shown only by the shared DUoS account code and MIC in the site register; the summation rule is in the charging statement extract."),
    dict(description=f"Crawley's Saturday 1 August rows were keyed month first by the data collector, so all 48 half hours show 08/01/2026 (a Thursday in January). They sit at the start of Crawley's block, were received 02/08/2026 and Crawley has no other 1 August rows, so they are 1 August (a Saturday, all green band). That day holds Crawley's peak: 448 kWh with 264 kVArh at SP21 (10:00) when the capacitor bank tripped, so 2 x SQRT(AI^2 + max(RI, RE)^2) (para 2.41) gives 1,040.0 kVA, Crawley's maximum demand for August. Dropping the rows loses the day and the peak; keeping them as 8 January prices a Saturday at weekday red and amber rates.",
         wrong_answer=f"Crawley metered kWh {r1(T['Crawley']['kwh']):,.1f}, maximum demand {r1(T['Crawley']['max_kva']):,.1f} kVA (08/01/2026 rows left out)",
         evidence_location=", ".join([crawley_ref, crawley_ref2, find("Read me", r"1 to 31 August 2026"), find("Charging statement", r"^2\.41$", "A")]),
         trap_family="hidden-member", trap_answer_channel="cell-value",
         trap_plant_recipe="One day's 48 rows carry a month-first date (08/01/2026 for 1 August); the site's peak half hour is in that block, and the day is a Saturday so the band split also depends on the right date."),
    dict(description="Two MIC reductions were received by SEPN during August: Sittingbourne 950 to 850 kVA on 3 August and Maidstone 1,250 to 900 kVA on 14 August. Para 2.39 applies a new MIC from the start of the next billing period, so August is charged on 950 kVA and 1,250 kVA, with no exceeded capacity at either site. Para 2.39A, which would have applied a reduction received by the 15th from the date of receipt, is struck through (deleted in V1.3), and the site register shows the new MICs from the request dates.",
         wrong_answer=f"Sittingbourne chargeable capacity 850.0 kVA, DUoS GBP {r2(T['Sittingbourne']['gbp']):,.2f}; Maidstone chargeable capacity 900.0 kVA, exceeded capacity {r1(T['Maidstone']['exc_kva']):,.1f} kVA, DUoS GBP {r2(T['Maidstone']['gbp']):,.2f}",
         evidence_location=", ".join([find("Charging statement", r"^2\.39A$", "A"), find("Charging statement", r"^2\.39$", "A"), find("Correspondence", r"we received your request on 3 August"), find("Correspondence", r"we received your request on 14 August"), find("Sites", r"line 4 move")]),
         trap_family="decoy-value", trap_answer_channel="cell-value",
         trap_plant_recipe="Register updated to the new MIC from the request date; a whole struck-through paragraph (2.39A) would allow that, while the live 2.39 defers it to the next billing period."),
    dict(description="The second Hastings incomer's CT ratio on the meter details is 300/5 (multiplier 60), but the engineer's cell comment on that ratio says the nameplates read 400/5 A, so its multiplier is 80 for the whole month (the Read me's data notes say a record shown wrong by what an engineer found on site is corrected to what is actually there). Aggregated with the main incomer (para 2.42 and 2.51), this changes Hastings' kWh, chargeable kVArh and DUoS.",
         wrong_answer=f"Hastings metered kWh {r1(T['Hastings']['kwh']):,.1f}, DUoS GBP {r2(T['Hastings']['gbp']):,.2f} (second incomer at multiplier 60)",
         evidence_location=", ".join([has_ct_ref, find("Read me", r"^Records in this pack are as received")]),
         trap_family="non-cell-fact", trap_answer_channel="cell-comment",
         trap_plant_recipe="Meter details keep the wrong CT ratio; the corrected nameplate ratio is only in an engineer's cell comment on that cell."),
    dict(description=f"SEPN raised Ashford's MIC to {D.SITES[0]['mic']:,} kVA (chiller line, with line 4 moving in from Sittingbourne) and Crawley's to {D.SITES[3]['mic']:,} kVA from 1 July 2026, SEPN's cut-out and service fuse upgrades for the increase are in the MOP works log (26 and 29 June), but the site register was never updated and still shows {D.REG_MIC['Ashford']:,} and {D.REG_MIC['Crawley']:,} kVA (the 20 August register email covers only the two reductions). Corvel passes network charges through at cost, and its July invoice bills capacity at {D.SITES[0]['mic']:,} and {D.SITES[3]['mic']:,} kVA while matching the register for the other three sites; Crawley's July maximum demand of 1,061.3 kVA carries no exceeded capacity charge, which is only possible on an MIC of at least that. Para 2.37 and 2.40 charge the MIC agreed with SEPN, so August capacity is {D.SITES[0]['mic']:,} and {D.SITES[3]['mic']:,} kVA (the Read me's data notes correct a record shown wrong). Neither site's August peak ({r1(G['Ashford']['max_kva']):,.1f} and {r1(G['Crawley']['max_kva']):,.1f} kVA) is then above its MIC, so no site is above MIC.",
         wrong_answer=f"Ashford chargeable capacity {D.REG_MIC['Ashford']:,}.0 kVA, exceeded capacity {r1(G['Ashford']['max_kva'] - D.REG_MIC['Ashford']):,.1f} kVA; Crawley chargeable capacity {D.REG_MIC['Crawley']:,}.0 kVA, exceeded capacity {r1(G['Crawley']['max_kva'] - D.REG_MIC['Crawley']):,.1f} kVA; Sites above MIC: Ashford, Crawley (register MICs)",
         evidence_location=", ".join([find("Corvel July invoice", r"^1200$", "F"), find("Corvel July invoice", r"^1100$", "F"), find("Corvel July invoice", r"^1061\.3$", "H"), find("Meter works log", r"^KMS-260629-02$")]),
         trap_family="wrong-source", trap_answer_channel="cell-value",
         trap_plant_recipe="Site register left at the pre-July MICs; only the supplier's July pass-through capacity lines show the increased MICs, with Crawley's July maximum demand above the old MIC and no exceeded charge."),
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
