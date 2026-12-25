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
KWH_LINES = ("HF06", "HF07")   # v12: HF07 kWh restored = trap-test floor (v11 without it: Check everything MUST "trap test answer scores outside its range")
VOL_LINES = ("HF06",); RATE_LINES = ("HF03", "HF06", "HF08")   # v9: HF05 energy charge dropped (always met)   # v8: HF02/HF07 energy charge dropped (always failed)
COLS = ["Volume (m³)", "Energy (kWh)", "Energy charge (£)", "Net charge (£)"]
LINE_TRAP = {"HF01": "T1", "HF02": "T2", "HF03": "T3", "HF04": "T4", "HF05": "T5", "HF06": "T6", "HF07": "T7", "HF08": "T8"}
for s in X.SITES:
    c = s["code"]; g = G[c]; t = LINE_TRAP[c]
    cols = (("Volume (m³)", float(g["vol"]), "{:,.2f}".format(float(g["vol"])), 0.005),) if c in VOL_LINES else ()
    cols += (("Energy (kWh)", g["kwh"], k(g["kwh"]), 0.5),) if c in KWH_LINES else ()
    cols += (("Energy charge (£)", float(g["energy"]), gbp(g["energy"]), 0.005),) if c in RATE_LINES else ()
    cols += (("Net charge (£)", float(g["total"]), gbp(g["total"]), 0.005),)
    for col, val, shown, tol in cols:
        idx = COLS.index(col)
        skip = r"[^|\n]*\|\s*" * idx
        rx = r"(?im)^\|?\s*(?:\d+\s*\|\s*)?\**%s\**[^|\n]*\|\s*%s£?\s*\**\s*£?\s*([\d.,]+)" % (c, skip)
        LINES.append(("The site table shows %s's %s as %s and no other figure for it." % (c, col, shown), None if (c == "HF07" and col.startswith("Energy (")) else ("T9" if (c == "HF06" and col in ("Volume (m³)", "Energy charge (£)")) else "T10" if (c == "HF03" and col == "Net charge (£)") else "T11" if (c == "HF06" and col == "Energy (kWh)") else t),
                      {"regex": rx, "value": val, "tol": tol, "text": "%s %s %s" % (c, col, shown)}))

LINES.append(("The total net charge line shows £%s and no other figure for it." % gbp(G["TOTAL"]), None,
              {"regex": r"(?im)total net charge[^\n\d]*?([\d,]+\.\d{2})", "value": float(G["TOTAL"]), "tol": 0.005, "text": "Total " + gbp(G["TOTAL"])}))
LINES.append(("The overcharge line shows the total difference on the sites Corrin overcharged as £%s and no other figure for it." % gbp(G["OVER"]), None,
              {"regex": r"(?im)overcharged by corrin[^\n\d]*?([\d,]+\.\d{2})", "value": float(G["OVER"]), "tol": 0.005, "text": "Over " + gbp(G["OVER"])}))
json.dump({"criteria": [l[0] for l in LINES]}, open(os.path.join(HERE, "rubric.json"), "w"), indent=1, ensure_ascii=False)
json.dump({"task": "Halloway gas bills Nov 2026 - %d lines" % len(LINES), "lines": [l[2] for l in LINES]},
          open(os.path.join(HERE, "mirror_score.json"), "w"), indent=1, ensure_ascii=False)
json.dump([{"type": "trap" if l[1] else "answer", "trap": l[1][1:] if l[1] else None} for l in LINES], open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1)

# ------------------------------------------------------------------ golden + trap answer
def table(F):
    out = ["| Site | " + " | ".join(COLS) + " |", "|---|---|---|---|---|"]
    for s in X.SITES:
        f = F[s["code"]]
        out.append("| %s | %s | %s | %s | %s |" % (s["code"], "{:,.2f}".format(float(f["vol"])), k(f["kwh"]), gbp(f["energy"]), gbp(f["total"])))
    out += ["", "Total net charge: £%s" % gbp(F["TOTAL"]), "", "Overcharged by Corrin: £%s" % gbp(F["OVER"])]
    return "\n".join(out) + "\n"
open(os.path.join(HERE, "reference.md"), "w").write(table(G))
missed = [i + 1 for i, l in enumerate(LINES) if l[1]]
open(os.path.join(HERE, "trap_answer.md"), "w").write(table(T) + "\nFails lines %s; meets the rest.\n" % ", ".join(map(str, missed)))

# sanity: the trap answer meets only the clean site's lines; a miss of one trap fails only that site's lines and the total
for i, (text, trap, m) in enumerate(LINES):
    c = m["text"].split()[0]
    if c in G and trap:
        tv = float(T[c]["energy"]) if "Energy charge" in text else T[c]["kwh"] if "kWh)" in text else float(T[c]["vol"]) if "Volume" in text else float(T[c]["total"])
        assert abs(tv - m["value"]) > m["tol"], text
lost = {}
for t in sorted(X.ALL, key=lambda x: int(x[1:])):
    alt = X.compute(X.ALL - {t}); n = 0
    for text, trap, m in LINES:
        c = m["text"].split()[0]
        v = alt["TOTAL"] if c == "Total" else alt["OVER"] if c == "Over" else (alt[c]["energy"] if "Energy charge" in text else alt[c]["kwh"] if "kWh)" in text else alt[c]["vol"] if "Volume" in text else alt[c]["total"])
        if abs(float(v) - m["value"]) > m["tol"]: n += 1
    lost[t] = n
print("lines lost by missing each trap alone:", lost, "of", len(LINES))

# ------------------------------------------------------------------ traps.csv
s1, s2, s3, s4, s5, s6, s7, s8 = (X.BY[c] for c in ("HF01", "HF02", "HF03", "HF04", "HF05", "HF06", "HF07", "HF08"))
g, t = G, T
B = X.compute(X.ALL - {"T7"})
A10 = X.compute(X.ALL - {"T10"})
A11 = X.compute(X.ALL - {"T11"})["HF06"]
A9 = X.compute(X.ALL - {"T9"})["HF06"]
A2 = X.compute(X.ALL - {"T2"})["HF02"]
SEP1 = [h for h in X.hist_invoices() if h["site"] == "HF01" and h["pto"].month == 9][0]
TR = [
 ("HF01's meter (%s, fitted 1998) registers in hundreds of cubic feet: the meter point extract shows its Metric/Imperial indicator as I, and Pennant's invoices to September converted its units at 2.83 m3 per hundred cubic feet (September: %s units, %s m3). Corrin treats the %s units read in November as cubic metres. Clause 3.4 converts at 2.83, so November is %s m3 before the 1.02264 factor."
  % (s1["serial"], k(SEP1["units"]), "{:,.2f}".format(float(SEP1["vol"])), k(g["HF01"]["units"]), "{:,.2f}".format(float(g["HF01"]["vol"]))),
  "Uses Corrin's metric reading of the units: HF01 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF01"]["kwh"]), k(g["HF01"]["kwh"]), gbp(t["HF01"]["total"]), gbp(g["HF01"]["total"])),
  "'Meter points'!M%d; 'Invoice history'!L%d" % (MP["HF01"][0], ih("HF01", "2026-09-30")),
  "unit-or-basis", "Carried the meter's imperial flag only in the industry extract's indicator column and in the old supplier's volumes; Corrin's invoice treats the units as m3, as after a change of supplier with a bad data flow."),
 ("HF02's 4-dial meter went round the clock in November: 31 October %04d, 30 November %04d (same meter, no exchange). Corrin's validation rejected the customer's actual read as lower than the previous one and billed an estimate of %04d instead. The meter used %s m3 (10,000 - %s + %s)."
  % (s2["open"], s2["close"], X.CORRIN["HF02"]["close"], k(g["HF02"]["units"]), k(s2["open"]), k(s2["close"])),
  "Bills Corrin's estimate: HF02 Energy %s kWh instead of %s, net charge £%s instead of £%s (at the contract rate)." % (k(A2["kwh"]), k(g["HF02"]["kwh"]), gbp(A2["total"]), gbp(g["HF02"]["total"])),
  "'Read history'!F%d; 'Meter points'!L%d" % (rh("HF02", "2026-11-30", "A"), MP["HF02"][0]),
  "decoy-value", "Let a 4-dial meter roll over in the month and had the supplier's read validation reject the low actual read and substitute an estimate."),
 ("Corrin closed HF03's October bill on an estimated 31 October read of %s. The customer's actual 31 October read (%s) reached the portal on 6 November, below the November reads in the export. Corrin's November bill still opens at the estimate. Actual reads replace estimates for the same date, so November's use is %s m3 (%s - %s), not %s."
  % (k(X.HF03_OCT_EST), k(s3["open"]), k(g["HF03"]["units"]), k(s3["close"]), k(s3["open"]), k(t["HF03"]["units"])),
  "Opens at the estimate: HF03 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF03"]["kwh"]), k(g["HF03"]["kwh"]), gbp(t["HF03"]["total"]), gbp(g["HF03"]["total"])),
  "'Read history'!F%d; 'Read history'!F%d; 'Corrin Nov invoices'!H%d" % (rh("HF03", "2026-10-31", "A"), rh("HF03", "2026-10-31", "E"), INV["HF03"]),
  "superseded-content", "Kept the supplier's estimated month-end read alongside the later actual read for the same date, with the actual received days later and listed among the next month's reads."),
 ("HF04 (AQ %s kWh) has a volume corrector (%s); its reads come from the corrector's converted index, as the device serial on its reads shows. Under clause 3.4 that converted volume is used as it is. Corrin multiplies it by 1.02264 again. Pennant's invoices to September carried no correction factor for HF04."
  % (k(s4["aq"]), s4["corr"]),
  "Applies 1.02264 to the corrected volume: HF04 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF04"]["kwh"]), k(g["HF04"]["kwh"]), gbp(t["HF04"]["total"]), gbp(g["HF04"]["total"])),
  "'Meter points'!N%d; 'Supply contract'!C%d" % (MP["HF04"][0], TERM["3.4"]),
  "formula-semantics", "Gave one site a corrector whose converted index is the billed read, and had the supplier apply the standard correction factor on top, as for an uncorrected meter."),
 ("HF05's meter was exchanged on 12 November, but the exchange was keyed with day and month swapped: the meter point extract shows the old meter %s removed and the new meter %s fitted on 11/12/2026, a date after the extract itself was taken (02/12/2026). The exchange reads (removal %s, fit %s) are only in the extract; Corrin's portal never received them, rejected the customer's 30 November read %s on the new serial as not registered, and billed the old meter to an estimate of %s. The new meter was already being read on 30 November, so the exchange was 12/11. November is %s m3 (%s on the old meter to removal + %s on the new), not %s."
  % (s5["serial"], s5["new_serial"], k(s5["removal"]), "%05d" % s5["install"], "%05d" % s5["close"], k(X.CORRIN["HF05"]["close"]), k(g["HF05"]["units"]), k(s5["removal"] - s5["open"]), k(s5["close"] - s5["install"]), k(t["HF05"]["units"])),
  "Bills the old meter to Corrin's estimate: HF05 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF05"]["kwh"]), k(g["HF05"]["kwh"]), gbp(t["HF05"]["total"]), gbp(g["HF05"]["total"])),
  "'Meter points'!Q%d; 'Meter points'!A2; 'Read history'!F%d" % (MP["HF05"][0], rh("HF05", "2026-11-30", "A")),
  "dirty-data", "Keyed a mid-month meter exchange with day and month swapped in the industry meter data only, so it lands after the bill period and after the extract date; the supplier never got the exchange reads and estimated the old meter. The new meter's own month-end read gives the real date."),
 ("HF06 (Wrexham) sits in the Wales North LDZ (WN), but Corrin's invoice prices it on the North West CV (%s). Clause 3.5 uses the LDZ in which the supply point sits: the November WN average is %s."
  % (t["HF06"]["cv"], g["HF06"]["cv"]),
  "Uses Corrin's NW CV: HF06 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF06"]["kwh"]), k(g["HF06"]["kwh"]), gbp(t["HF06"]["total"]), gbp(g["HF06"]["total"])),
  "'Meter points'!G%d; 'Corrin Nov invoices'!E%d" % (MP["HF06"][0], INV["HF06"]),
  "wrong-source", "Keyed the wrong LDZ for one site in the supplier's billing data; the meter point extract's exit zone (WN1) and the CV table give the right one."),
 ("The site schedule in the Supply contract has three later rows, for HF02 (%sp/kWh), HF03 (%sp/kWh) and HF07 (%sp/kWh) with prices from 01/11/2026. All three rows are struck through: the variation was withdrawn, and the agreement fixes prices for 24 months from 1 October 2026 (contract header). Corrin's November invoices still price HF02, HF03 and HF07 at the struck rates. The contract rates are %sp, %sp and %sp."
  % (s2["var_rate"], s3["var_rate"], s7["var_rate"], s2["rate"], s3["rate"], s7["rate"]),
  "Uses the struck rates: HF07 net charge £%s instead of £%s; HF02 £%s instead of £%s; HF03 £%s instead of £%s." % (gbp(B["HF07"]["total"]), gbp(g["HF07"]["total"]), gbp(B["HF02"]["total"]), gbp(g["HF02"]["total"]), gbp(B["HF03"]["total"]), gbp(g["HF03"]["total"])),
  "'Supply contract'!D%d; 'Supply contract'!D%d; 'Supply contract'!A2" % (R["sc_var_row"]["HF02"], R["sc_var_row"]["HF07"]),
  "non-cell-fact", "Left a withdrawn price variation in the site schedule as struck-through rows with a later prices-from date, so a reader taking the latest row for each site picks the withdrawn rate, as the supplier did."),
 ("HF08's change of supplier from Pennant to Corrin took effect on 9 November, not 1 October: Pennant billed it to 8 November (final invoice 01/11/2026-08/11/2026 closing at %s) and the read export has the change-of-supplier read %s dated 09/11/2026. The meter point extract's supply start was keyed with day and month swapped as 11/09/2026, so Corrin billed the whole month from the 31 October read %s. HF08's November is 9-30 November: %s m3 (%s - %s), 22 days of standing charge, and the NW CV averaged over those 22 gas days (%s) under clause 3.5."
  % (k(s8["cos_read"]), k(s8["cos_read"]), k(s8["open"]), k(g["HF08"]["units"]), k(s8["close"]), k(s8["cos_read"]), g["HF08"]["cv"]),
  "Bills the whole month: HF08 Energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(t["HF08"]["kwh"]), k(g["HF08"]["kwh"]), gbp(t["HF08"]["total"]), gbp(g["HF08"]["total"])),
  "'Meter points'!F%d; 'Read history'!E%d" % (MP["HF08"][0], rh("HF08", "2026-11-09", "A", "Change of supplier")),
  "excluded-candidate", "Delayed one site's change of supplier to mid-month and keyed its supply start with day and month swapped to a plausible September date, so the new supplier bills the whole month, overlapping the old supplier's final bill."),
 ("HF06's November invoice has a second meter line, %s (%s to %s, %s m3). That device is not a gas meter at the supply point: the meter point extract lists only %s for MPRN %s, and the device appears only in the AMR feed from 31 October, which clause 3.2 says also logs Halloway's own private sub-meters. It sits downstream of the main meter, so its gas is already in the main meter's %s m3. Corrin bills it on top."
  % (s6["sub"]["serial"], k(s6["sub"]["open"]), k(s6["sub"]["close"]), k(s6["sub"]["close"] - s6["sub"]["open"]), s6["serial"], s6["mprn"], k(g["HF06"]["units"])),
  "Adds the sub-meter: HF06 volume %s m3 instead of %s, net charge £%s instead of £%s." % (k(A9["units"]), k(g["HF06"]["units"]), gbp(A9["total"]), gbp(g["HF06"]["total"])),
  "'Meter points'!J%d; 'Corrin Nov invoices'!D%d" % (MP["HF06"][0], INV["HF06sub"]),
  "hidden-member", "Added the customer's own downstream sub-meter, logged by the same AMR service, to the supplier's bill as a second meter at the site; only its absence from the industry meter list shows it is not a billing meter."),
 ("Clause 3.6 of the billing terms carries a second sentence, struck through: from 1 November 2026 the standing charge for supply points with an annual quantity above 300,000 kWh rises by 18.00p per day. The strike withdraws it, and the agreement fixes prices for 24 months (contract header). Corrin adds the 18.00p to the standing charge of HF01, HF03 and HF04 (AQ %s, %s and %s kWh): %s per site for November that is not due."
  % (k(s1["aq"]), k(s3["aq"]), k(s4["aq"]), "£5.40"),
  "Uses the uplifted standing charge: HF04 net charge £%s instead of £%s, HF01 £%s instead of £%s, HF03 £%s instead of £%s." % (gbp(A10["HF04"]["total"]), gbp(g["HF04"]["total"]), gbp(A10["HF01"]["total"]), gbp(g["HF01"]["total"]), gbp(A10["HF03"]["total"]), gbp(g["HF03"]["total"])),
  "'Supply contract'!C%d; 'Corrin Nov invoices'!U%d" % (TERM["3.6"], INV["HF04"]),
  "hidden-state", "Struck through one sentence inside a live billing clause (a withdrawn standing-charge uplift for large sites), leaving the rest of the clause plain; the supplier's invoice still applies the uplift."),
 ("HF06's main meter %s reads in tens of cubic metres: its index has a fixed zero on the last drum. Corrin's portal stores the reads as the raw four-figure index (31 October %s, 30 November %s) and only the cells' number format adds the zero back (shown as %s and %s). Corrin bills the raw difference, %s m3, instead of %s m3. Pennant's invoices to September list the raw difference as units, but their kWh only works out at ten times that volume. Clause 3.4 says a meter with a fixed zero on its last drum registers in tens of cubic metres and is billed on the full index. The industry AQ of %s kWh was built on the same raw reads, so it understates the site by ten times and does not show the scale."
  % (s6["serial"], s6["open"], s6["close"], "%d0" % s6["open"], "%d0" % s6["close"], k(s6["close"] - s6["open"]), k(g["HF06"]["units"]), k(s6.get("aq_shown", s6["aq"]))),
  "Bills the raw index: HF06 volume %s m3 instead of %s, energy %s kWh instead of %s, net charge £%s instead of £%s." % (k(A11["units"]), k(g["HF06"]["units"]), k(A11["kwh"]), k(g["HF06"]["kwh"]), gbp(A11["total"]), gbp(g["HF06"]["total"])),
  "'Read history'!F%d; 'Invoice history'!O%d" % (R["rh_row"]["|".join(["HF06", "2026-11-30", "A", "Routine"])], ih("HF06", "2026-09-30")),
  "format-and-other", "Gave one meter a x10 index (fixed zero drum) stored raw in the supplier's portal, with the zero shown only by the number format; the supplier bills the raw difference. Clause 3.4 states the fixed-zero rule; Pennant's kWh history shows the true scale, while the industry AQ, built on the raw reads, does not."),
]
with open(os.path.join(HERE, "traps.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["description", "wrong_answer", "evidence_location", "trap_family", "trap_answer_channel", "trap_plant_recipe"])
    for d, wa, ev, fam, rec in TR:
        assert len(ev.split(";")) <= 25
        w.writerow([d, wa, ev, fam, "number-format-masked" if fam == "format-and-other" else "cell-value", rec])

# ------------------------------------------------------------------ annotation (your steps)
nov = R["nov_cv_row"]
STEPS = [
 ("lookup", "'Supply contract'!C%d" % TERM["3.3"], "kWh = converted volume x CV / 3.6 to the nearest kWh (3.3); converted volume = corrector volume, else m3 x 1.02264, with imperial units x 2.83 and a fixed-zero index read in full (3.4); CV = LDZ average over the month to 2 dp (3.5); standing charge per day (3.6)."),
 ("lookup", "'Meter points'!M%d" % MP["HF01"][0], "Meter point extract: HF01 is imperial (I); HF02 has 4 dials; HF04 has a corrector; HF05's exchange shows 11/12/2026, after the extract date (02/12/2026), while the new meter was already read on 30 November, so it was exchanged on 12 November; HF06's exit zone WN1 puts it in LDZ WN, and its only registered meter is G16L4419026, so the second device in the AMR feed (G6M7712408) is a private sub-meter and is not billed. Site schedule: the 01/11/2026 rows for HF02, HF03 and HF07 are struck through (withdrawn), so the October contract rates still apply; the struck sentence in clause 3.6 (an 18.00p/day uplift for sites above 300,000 kWh) is withdrawn too."),
 ("lookup", "'Read history'!F%d" % rh("HF03", "2026-10-31", "A"), "Take each site's actual reads for 31 October and 30 November. HF03's actual 31 October read %s replaces the estimate %s. HF06's meter G16L4419026 has a fixed zero on its last drum: the read cells' format shows it ('Read history'!F%d 45220, F%d 47050), so under clause 3.4 the volume is the advance on the full index, 1,830 m3, not the 183 Corrin billed from the raw cell values." % (k(s3["open"]), k(X.HF03_OCT_EST), rh("HF06", "2026-10-31", "A"), rh("HF06", "2026-11-30", "A"))),
 ("calculation", "'Read history'!F%d" % rh("HF02", "2026-11-30", "A"), "HF02 rolled over (4 dials, 'Meter points'!L%d): its 30 November actual read %s ('Read history'!F%d) failed validation only because it is lower than the 31 October read %s (F%d), and Corrin billed the estimate 498 instead. 10,000 - %s + %s = %s m3. HF05: %s + %s = %s m3 across the 12 November exchange." % (MP["HF02"][0], k(s2["close"]), rh("HF02", "2026-11-30", "A"), k(s2["open"]), rh("HF02", "2026-10-31", "A"), k(s2["open"]), k(s2["close"]), k(g["HF02"]["units"]), k(s5["removal"] - s5["open"]), k(s5["close"] - s5["install"]), k(g["HF05"]["units"]))),
 ("calculation", "'Daily CV'!J%d" % nov, "November CV: NW %s, WN %s (Daily CV row %d)." % (G["HF07"]["cv"], G["HF06"]["cv"], nov)),
 ("calculation", "'Supply contract'!D%d" % SC["HF01"], "Per site: volume (HF01 x 2.83), x 1.02264 except HF04, x CV / 3.6, rounded; energy at the unit rate plus 30 days' standing charge. Total net charge £%s." % gbp(G["TOTAL"])),
]
with open(os.path.join(HERE, "annotation.csv"), "w", newline="") as f:
    w = csv.writer(f); w.writerow(["step", "kind", "location", "detail"])
    for i, st in enumerate(STEPS, 1): w.writerow([i] + list(st))

# ------------------------------------------------------------------ lattice spec
def linev(F, text, m):
    c = m["text"].split()[0]
    if c == "Total": return F["TOTAL"]
    if c == "Over": return F["OVER"]
    return F[c]["energy"] if "Energy charge" in text else F[c]["kwh"] if "kWh)" in text else F[c]["vol"] if "Volume" in text else F[c]["total"]
ALTS = {t: X.compute(X.ALL - {t}) for t in X.ALL}
REQ = [sorted((t for t in X.ALL if abs(float(linev(ALTS[t], text, m)) - m["value"]) > m["tol"]), key=lambda x: int(x[1:])) for text, trap, m in LINES]
for (text, trap, m), r in zip(LINES, REQ):
    assert (trap is None) or trap in r, (text, trap, r)
json.dump({"traps": sorted(X.ALL), "lines": dict({"free": sum(1 for r in REQ if not r), "all": sum(1 for r in REQ if len(r) > 1)}, **{tt: sum(1 for r in REQ if r == [tt]) for tt in sorted(X.ALL)}),
           "lines_detail": [{"requires": r} for r in REQ],
           "catch_prob": {"T1": 0.95, "T2": 0.95, "T3": 0.95, "T4": 0.95, "T5": 0.95, "T6": 0.95, "T7": 0.05, "T8": 0.95, "T9": 0.95, "T10": 0.1, "T11": 0.5}},
          open(os.path.join(HERE, "lattice_spec.json"), "w"), indent=1)
json.dump({s["code"]: {"kwh": G[s["code"]]["kwh"], "net": float(G[s["code"]]["total"])} for s in X.SITES} | {"total": float(G["TOTAL"]), "overcharged": float(G["OVER"])},
          open(os.path.join(HERE, "golden_figures.json"), "w"), indent=1)
print("parts written:", len(LINES), "rubric lines")

# ------------------------------------------------------------------ Desk upload specs (text + tolerance per rubric line; traps/steps grids)
def _tol(text): return "0" if "Energy (kWh)" in text else "0.01"
json.dump([dict(text=l[0], type="trap" if l[1] else "answer", trap=(l[1][1:] if l[1] else None), tol=_tol(l[0])) for l in LINES],
          open(os.path.join(HERE, "rubric_spec.json"), "w"), indent=1, ensure_ascii=False)
_rows = list(csv.DictReader(open(os.path.join(HERE, "traps.csv"))))
json.dump({"rows": [{"1": t["description"], "2": t["wrong_answer"], "3": t["evidence_location"], "4": {"sel": t["trap_family"]}, "5": {"sel": t["trap_answer_channel"]}, "6": t["trap_plant_recipe"]} for t in _rows]},
          open(os.path.join(HERE, "traps_spec.json"), "w"), indent=1, ensure_ascii=False)
_an = list(csv.DictReader(open(os.path.join(HERE, "annotation.csv"))))
json.dump({"rows": [{"1": a_["step"], "2": a_["kind"], "3": a_["location"], "4": a_["detail"]} for a_ in _an]},
          open(os.path.join(HERE, "annotation_spec.json"), "w"), indent=1, ensure_ascii=False)
