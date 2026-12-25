"""Generate every text part from design.py + refs.json (written by emit_xlsx.py), so figures and cell refs cannot drift."""
import os, sys, json, csv
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import design as X

R = json.load(open(os.path.join(HERE, "refs.json")))
G, T = X.GOLD, X.TRAP
INV, MP, SC, TERM = R["inv_row"], R["mp_row"], R["sc_row"], R["term_row"]
def rh(site, date, typ, reason="Routine"): return R["rh_row"]["|".join([site, date, typ, reason])]
def ih(site, date): return R["ih_row"]["|".join([site, date])]
def k(n): return "{:,}".format(n)
def gbp(d): return "{:,.2f}".format(d)

# ------------------------------------------------------------------ rubric: two lines per site + total
LINES = []   # (text, trap, mirror entry)
for s in X.SITES:
    c = s["code"]; g = G[c]; t = X.TRAP_OF[c]
    for col, val, shown, tol in (("Energy (kWh)", g["kwh"], k(g["kwh"]), 0.5), ("Net charge (£)", float(g["total"]), gbp(g["total"]), 0.005)):
        idx = 0 if col.startswith("Energy") else 1
        skip = r"[^|\n]*\|\s*" * idx
        rx = r"(?im)^\|?\s*(?:\d+\s*\|\s*)?\**%s\**[^|\n]*\|\s*%s£?\s*\**\s*£?\s*([\d.,]+)" % (c, skip)
        LINES.append(("The site table shows %s's %s as %s and no other figure for it." % (c, col, shown), t,
                      {"regex": rx, "value": val, "tol": tol, "text": "%s %s %s" % (c, col, shown)}))
LINES.append(("The total line shows the total net charge as £%s and no other figure for it." % gbp(G["TOTAL"]), None,
              {"regex": r"(?im)total net charge[^\n\d]*?([\d,]+\.\d{2})", "value": float(G["TOTAL"]), "tol": 0.005, "text": "Total " + gbp(G["TOTAL"])}))

LINES.append(("The overcharge line shows the total difference on the sites Corrin overcharged as £%s and no other figure for it." % gbp(G["OVER"]), None,
              {"regex": r"(?im)overcharged by corrin[^\n\d]*?([\d,]+\.\d{2})", "value": float(G["OVER"]), "tol": 0.005, "text": "Over " + gbp(G["OVER"])}))
json.dump({"criteria": [l[0] for l in LINES]}, open(os.path.join(HERE, "rubric.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"task": "Halloway gas bills Nov 2026 - %d lines" % len(LINES), "lines": [l[2] for l in LINES]},
          open(os.path.join(HERE, "mirror_score.json"), "w"), indent=1, ensure_ascii=False)
json.dump([{"type": "trap" if l[1] else "answer", "trap": l[1][1:] if l[1] else None} for l in LINES], open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1)

# ------------------------------------------------------------------ golden + trap answer
def table(F):
    out = ["| Site | Energy (kWh) | Net charge (£) |", "|---|---|---|"]
    for s in X.SITES: out.append("| %s | %s | %s |" % (s["code"], k(F[s["code"]]["kwh"]), gbp(F[s["code"]]["total"])))
    out += ["", "Total net charge: £%s" % gbp(F["TOTAL"]), "", "Overcharged by Corrin: £%s" % gbp(F["OVER"])]
    return "\n".join(out) + "\n"
open(os.path.join(HERE, "reference.md"), "w").write(table(G))
missed = [i + 1 for i, l in enumerate(LINES) if l[1]]
open(os.path.join(HERE, "trap_answer.md"), "w").write(table(T) + "\nFails lines %s; meets the rest.\n" % ", ".join(map(str, missed)))

# sanity: the trap answer meets only the clean site's lines; a miss of one trap fails only that site's lines and the total
for i, (text, trap, m) in enumerate(LINES):
    c = m["text"].split()[0]
    if c in G and trap:
        tv = T[c]["kwh"] if "kWh" in text else float(T[c]["total"])
        assert abs(tv - m["value"]) > m["tol"], text
lost = {}
for t in sorted(X.ALL):
    alt = X.compute(X.ALL - {t}); n = 0
    for text, trap, m in LINES:
        c = m["text"].split()[0]
        v = alt["TOTAL"] if c == "Total" else alt["OVER"] if c == "Over" else (alt[c]["kwh"] if "kWh" in text else alt[c]["total"])
        if abs(float(v) - m["value"]) > m["tol"]: n += 1
    lost[t] = n
print("lines lost by missing each trap alone:", lost, "of", len(LINES))

# ------------------------------------------------------------------ traps.csv
s1, s2, s3, s4, s5, s6 = (X.BY[c] for c in ("HF01", "HF02", "HF03", "HF04", "HF05", "HF06"))
g, t = G, T
SEP1 = [h for h in X.hist_invoices() if h["site"] == "HF01" and h["pto"].month == 9][0]
TR = [
 ("HF01's meter (%s, fitted 1998) registers in hundreds of cubic feet: the meter point extract shows its Metric/Imperial indicator as I, and Pennant's invoices to September converted its units at 2.83 m3 per hundred cubic feet (September: %s units, %s m3). Corrin treats the %s units read in November as cubic metres. Clause 3.4 converts at 2.83, so November is %s m3 before the 1.02264 factor."
  % (s1["serial"], k(SEP1["units"]), "{:,.2f}".format(float(SEP1["vol"])), k(g["HF01"]["units"]), "{:,.2f}".format(float(g["HF01"]["vol"]))),
  "Uses Corrin's metric reading of the units: HF01 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF01"]["kwh"]), k(g["HF01"]["kwh"]), gbp(t["HF01"]["total"]), gbp(g["HF01"]["total"])),
  "'Meter points'!N%d; 'Invoice history'!K%d; 'Invoice history'!L%d; 'Supply contract'!C%d; 'Corrin Nov invoices'!N%d" % (MP["HF01"][0], ih("HF01", "2026-09-30"), ih("HF01", "2026-09-30"), TERM["3.4"], INV["HF01"]),
  "unit-or-basis", "Carried the meter's imperial flag only in the industry extract's indicator column and in the old supplier's volumes; Corrin's invoice treats the units as m3, as after a change of supplier with a bad data flow."),
 ("HF02's 4-dial meter went round the clock in November: 31 October %04d, 30 November %04d (same meter, no exchange). Corrin's validation rejected the customer's actual read as lower than the previous one and billed an estimate of %04d instead. The meter used %s m3 (10,000 - %s + %s)."
  % (s2["open"], s2["close"], X.CORRIN["HF02"]["close"], k(g["HF02"]["units"]), k(s2["open"]), k(s2["close"])),
  "Bills Corrin's estimate: HF02 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF02"]["kwh"]), k(g["HF02"]["kwh"]), gbp(t["HF02"]["total"]), gbp(g["HF02"]["total"])),
  "'Read history'!F%d; 'Read history'!J%d; 'Meter points'!M%d; 'Corrin Nov invoices'!K%d" % (rh("HF02", "2026-11-30", "A"), rh("HF02", "2026-11-30", "A"), MP["HF02"][0], INV["HF02"]),
  "dirty-data", "Let a 4-dial meter roll over in the month and had the supplier's read validation reject the low actual read and substitute an estimate."),
 ("Corrin closed HF03's October bill on an estimated 31 October read of %s. The customer's actual 31 October read (%s) reached the portal on 6 November, below the November reads in the export. Corrin's November bill still opens at the estimate. Actual reads replace estimates for the same date, so November's use is %s m3 (%s - %s), not %s."
  % (k(X.HF03_OCT_EST), k(s3["open"]), k(g["HF03"]["units"]), k(s3["close"]), k(s3["open"]), k(t["HF03"]["units"])),
  "Opens at the estimate: HF03 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF03"]["kwh"]), k(g["HF03"]["kwh"]), gbp(t["HF03"]["total"]), gbp(g["HF03"]["total"])),
  "'Read history'!F%d; 'Read history'!F%d; 'Corrin Nov invoices'!H%d; 'Invoice history'!I%d" % (rh("HF03", "2026-10-31", "A"), rh("HF03", "2026-10-31", "E"), INV["HF03"], ih("HF03", "2026-10-31")),
  "superseded-content", "Kept the supplier's estimated month-end read alongside the later actual read for the same date, with the actual received days later and listed among the next month's reads."),
 ("HF04 (AQ %s kWh) has a volume corrector (%s); its reads come from the corrector's converted index, as the device serial on its reads shows. Under clause 3.4 that converted volume is used as it is. Corrin multiplies it by 1.02264 again. Pennant's invoices to September carried no correction factor for HF04."
  % (k(s4["aq"]), s4["corr"]),
  "Applies 1.02264 to the corrected volume: HF04 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF04"]["kwh"]), k(g["HF04"]["kwh"]), gbp(t["HF04"]["total"]), gbp(g["HF04"]["total"])),
  "'Meter points'!O%d; 'Read history'!D%d; 'Supply contract'!C%d; 'Corrin Nov invoices'!O%d" % (MP["HF04"][0], rh("HF04", "2026-11-30", "A"), TERM["3.4"], INV["HF04"]),
  "formula-semantics", "Gave one site a corrector whose converted index is the billed read, and had the supplier apply the standard correction factor on top, as for an uncorrected meter."),
 ("HF05's meter was exchanged on 12 November: old meter %s removed at %s, new meter %s fitted at %s and read %s on 30 November. Corrin billed the old meter to its removal read only. November's use is %s m3 (%s on the old meter + %s on the new). The fall in the reading is the exchange, not a rollover."
  % (s5["serial"], k(s5["removal"]), s5["new_serial"], "%05d" % s5["install"], "%05d" % s5["close"], k(g["HF05"]["units"]), k(s5["removal"] - s5["open"]), k(s5["close"] - s5["install"])),
  "Bills the old meter only: HF05 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF05"]["kwh"]), k(g["HF05"]["kwh"]), gbp(t["HF05"]["total"]), gbp(g["HF05"]["total"])),
  "'Read history'!F%d; 'Read history'!F%d; 'Read history'!F%d; 'Corrin Nov invoices'!K%d" % (rh("HF05", "2026-11-12", "A", "Exchange - removal"), rh("HF05", "2026-11-12", "A", "Exchange - install"), rh("HF05", "2026-11-30", "A"), INV["HF05"]),
  "hidden-member", "Exchanged one site's meter mid-month and had the supplier stop at the removal read, leaving the new meter's consumption unbilled."),
 ("HF06 (Wrexham) sits in the Wales North LDZ (WN), but Corrin's invoice prices it on the North West CV (%s). Clause 3.5 uses the LDZ in which the supply point sits: the November WN average is %s."
  % (t["HF06"]["cv"], g["HF06"]["cv"]),
  "Uses Corrin's NW CV: HF06 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF06"]["kwh"]), k(g["HF06"]["kwh"]), gbp(t["HF06"]["total"]), gbp(g["HF06"]["total"])),
  "'Meter points'!G%d; 'Corrin Nov invoices'!E%d; 'Daily CV'!K%d; 'Supply contract'!C%d" % (MP["HF06"][0], INV["HF06"], R["nov_cv_row"], TERM["3.5"]),
  "wrong-source", "Keyed the wrong LDZ for one site in the supplier's billing data; the meter point extract and the CV table give the right one."),
]
with open(os.path.join(HERE, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for d, wa, ev, fam, rec in TR:
        assert len(ev.split(";")) <= 25
        w.writerow([d, wa, ev, fam, "cell-value", rec])

# ------------------------------------------------------------------ annotation (your steps)
nov = R["nov_cv_row"]
STEPS = [
 ("lookup", "'Supply contract'!C%d" % TERM["3.3"], "kWh = converted volume x CV / 3.6 to the nearest kWh (3.3); converted volume = corrector volume, else m3 x 1.02264, with imperial units x 2.83 (3.4); CV = LDZ average over the month to 2 dp (3.5); standing charge per day (3.6)."),
 ("lookup", "'Meter points'!N%d" % MP["HF01"][0], "Meter point extract: HF01 is imperial (I); HF02 has 4 dials; HF04 has a corrector; HF05's meter was exchanged on 12 November; HF06 is in LDZ WN."),
 ("lookup", "'Read history'!F%d" % rh("HF03", "2026-10-31", "A"), "Take each site's actual reads for 31 October and 30 November. HF03's actual 31 October read %s replaces the estimate %s." % (k(s3["open"]), k(X.HF03_OCT_EST))),
 ("calculation", "'Read history'!F%d" % rh("HF02", "2026-11-30", "A"), "HF02 rolled over: 10,000 - %s + %s = %s m3. HF05: %s + %s = %s m3 across the exchange." % (k(s2["open"]), k(s2["close"]), k(g["HF02"]["units"]), k(s5["removal"] - s5["open"]), k(s5["close"] - s5["install"]), k(g["HF05"]["units"]))),
 ("calculation", "'Daily CV'!J%d" % nov, "November CV: NW %s, WN %s (Daily CV row %d)." % (G["HF07"]["cv"], G["HF06"]["cv"], nov)),
 ("calculation", "'Supply contract'!D%d" % SC["HF01"], "Per site: volume (HF01 x 2.83), x 1.02264 except HF04, x CV / 3.6, rounded; energy at the unit rate plus 30 days' standing charge. Total net charge £%s." % gbp(G["TOTAL"])),
]
with open(os.path.join(HERE, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"])
    for i, st in enumerate(STEPS, 1): w.writerow([i] + list(st))

# ------------------------------------------------------------------ lattice spec
REQ = [[l[1]] if l[1] else [] for l in LINES]
REQ[-2] = sorted(X.ALL); REQ[-1] = ["T2", "T4", "T6"]
json.dump({"traps": sorted(X.ALL), "lines": dict({"free": 2, "all": 1}, **{tt: 2 for tt in sorted(X.ALL)}),
           "lines_detail": [{"requires": r} for r in REQ],
           "catch_prob": {"T1": 0.5, "T2": 0.85, "T3": 0.5, "T4": 0.45, "T5": 0.8, "T6": 0.6}},
          open(os.path.join(HERE, "lattice_spec.json"), "w"), indent=1)
json.dump({s["code"]: {"kwh": G[s["code"]]["kwh"], "net": float(G[s["code"]]["total"])} for s in X.SITES} | {"total": float(G["TOTAL"]), "overcharged": float(G["OVER"])},
          open(os.path.join(HERE, "golden_figures.json"), "w"), indent=1)
print("parts written:", len(LINES), "rubric lines")
