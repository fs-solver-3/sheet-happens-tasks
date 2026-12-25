#!/usr/bin/env python3
"""verify_from_workbook.py — re-derive the DM recall golden from the saved workbook ALONE.
Reads cell values, HbA1c number formats (the %-unit cells), the Follow-up AND Hospital clinic
reviews tabs, and which Baseline patients have no review anywhere. Checks vs golden_figures.json.
Usage: PYTHONPATH=~/.local/lib/python3-extra python3 verify_from_workbook.py <task_dir>
"""
import os, sys, json, datetime
sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))
import openpyxl
CUT_12M = datetime.date(2025, 9, 30); CUT_6M = datetime.date(2026, 3, 30); HR = 75
DIABETES = {"E10", "E11"}
def as_date(v):
    if isinstance(v, datetime.datetime): return v.date()
    return v if isinstance(v, datetime.date) else None
def mmol(v, fmt):
    if v is None: return None
    return (float(v)-2.15)*10.929 if (fmt and "%" in fmt) else float(v)

def derive(task_dir):
    wb = openpyxl.load_workbook(os.path.join(task_dir, "workbook.xlsx"), data_only=True)
    bl, fu, hc = wb["Baseline"], wb["Follow-up"], wb["Hospital clinic reviews"]
    bh = {c.value: i for i, c in enumerate(bl[3])}
    base = {str(r[bh["patient_id"]].value).strip(): str(r[bh["bl_dx_code"]].value).strip()
            for r in bl.iter_rows(min_row=4) if r[bh["patient_id"]].value}
    fh = {c.value: i for i, c in enumerate(fu[3])}
    prac, hba = {}, {}
    pct = 0
    for r in fu.iter_rows(min_row=4):
        pv = r[fh["patient_id"]].value
        if pv is None: continue
        p = str(pv).strip(); prac[p] = as_date(r[fh["fu_review_date"]].value)
        hcell = r[fh["fu_hba1c"]]; hba[p] = mmol(hcell.value, hcell.number_format)
        if hcell.number_format and "%" in hcell.number_format: pct += 1
    hh = {c.value: i for i, c in enumerate(hc[3])}
    hosp = {}
    for r in hc.iter_rows(min_row=4):
        pv = r[hh["patient_id"]].value
        if pv is None: continue
        p = str(pv).strip(); d = as_date(r[hh["clinic_review_date"]].value)
        if d and (p not in hosp or d > hosp[p]): hosp[p] = d
    reg = [p for p, c in base.items() if c in DIABETES]
    hirisk = [p for p in reg if hba.get(p) is not None and hba[p] >= HR]
    ov_std = ov_hr = never = total = 0
    for p in reg:
        cands = [d for d in (prac.get(p), hosp.get(p)) if d is not None]
        rv = max(cands) if cands else None
        hr = hba.get(p) is not None and hba[p] >= HR
        if rv is None:
            never += 1; total += 1
        elif rv <= (CUT_6M if hr else CUT_12M):
            total += 1
            if hr: ov_hr += 1
            else:  ov_std += 1
    return {"registered": len(reg), "high_risk": len(hirisk), "overdue_standard": ov_std,
            "overdue_highrisk6m": ov_hr, "overdue_never": never, "total_overdue": total}, pct, len(hosp)

def main():
    td = sys.argv[1] if len(sys.argv) > 1 else "."
    d, pct, nh = derive(td); g = json.load(open(os.path.join(td, "golden_figures.json")))
    print("="*60); print("VERIFY FROM WORKBOOK  (%s)" % td); print("="*60)
    print("HbA1c %%-format cells (T2):", pct, "| hospital-review patients (T3):", nh)
    ok = all(g.get(k) == d.get(k) for k in set(g) | set(d))
    for k in sorted(set(g) | set(d)):
        print("  %s %-18s golden=%s  from-workbook=%s" % ("ok " if g.get(k) == d.get(k) else "XX ", k, g.get(k), d.get(k)))
    print("-"*60); print("PASS — workbook supports its own answer." if ok else "FAIL."); sys.exit(0 if ok else 1)
if __name__ == "__main__": main()
