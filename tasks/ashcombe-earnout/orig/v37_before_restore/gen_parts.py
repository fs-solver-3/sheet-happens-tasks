"""Finish the Ashcombe task WITHOUT rewriting any authored text.
- prompt.md, reference.md, rubric.json, trap-answer.md: kept EXACTLY as authored (copied from orig/).
- traps.csv, annotation.csv: keep every authored text column VERBATIM; change ONLY the cell references
  (evidence_location / step location) so they point at this rebuilt workbook (refs.json).
"""
import json, csv, os, shutil
D=os.path.dirname(__file__)
R=json.load(open(os.path.join(D,"refs.json")))

# ---- keep authored text parts verbatim (these are ALREADY uploaded; copied here only for local lint) ----
for f in ["reference.md","prompt.md"]:
    shutil.copy(os.path.join(D,"orig",f), os.path.join(D,f))
shutil.copy(os.path.join(D,"orig","trap-answer.md"), os.path.join(D,"trap_answer.md"))
# rubric.json in orig is a list of OBJECTS; keep the criterion TEXT verbatim but emit the shapes the
# local linter + (if ever needed) the upload stage expect. The platform rubric is already uploaded.
_oc=json.load(open(os.path.join(D,"orig","rubric.json")))["criteria"]
json.dump({"criteria":[c["text"] for c in _oc]}, open(os.path.join(D,"rubric.json"),"w"), indent=2)
def _tol(s):
    import re as _re; m=_re.search(r'[\d.]+', s or ''); return m.group(0) if m else "0"
json.dump([{"text":c["text"],"type":("trap" if c.get("source")=="trap" else "answer"),
            **({"trap":str(c["trap_ref"])} if c.get("trap_ref") else {}),"tol":_tol(c.get("tolerance",""))}
           for c in _oc], open(os.path.join(D,"rubric_spec.json"),"w"), indent=0)

# ---- traps.csv: keep authored description/wrong_answer/family/channel/recipe; swap evidence_location only ----
orig_traps=list(csv.DictReader(open(os.path.join(D,"orig","traps.csv"))))
# map each authored trap (by order) to this workbook's primary evidence cell
NEW_EVIDENCE=[
 R["tb_icnfab"],        # 1 Norrland IC-NFAB recoded sales (TB)
 R["de_pnl_total"],     # 2 DE P&L total formula that omits account 6450 (formula-text)
 R["spa_bonus_rule"],   # 3 SPA EBITDA/bonus rule superseding the accrual
 R["bg_lausitz"],       # 4 Lausitz 'Associate (40% held)' on the Buyer Group register
]
assert len(orig_traps)==len(NEW_EVIDENCE), (len(orig_traps),len(NEW_EVIDENCE))
fields=["description","wrong_answer","evidence_location","trap_family","trap_answer_channel","trap_plant_recipe"]
with open(os.path.join(D,"traps.csv"),"w",newline="") as f:
    w=csv.DictWriter(f,fieldnames=fields); w.writeheader()
    for t,ev in zip(orig_traps,NEW_EVIDENCE):
        row={k:t[k] for k in fields}; row["evidence_location"]=ev; w.writerow(row)
# traps_spec.json for grid upload (family/channel are dropdowns -> {"sel":...})
rows=[]
for t,ev in zip(orig_traps,NEW_EVIDENCE):
    rows.append({"1":t["description"],"2":t["wrong_answer"],"3":ev,
                 "4":{"sel":t["trap_family"]},"5":{"sel":t["trap_answer_channel"]},"6":t["trap_plant_recipe"]})
json.dump({"rows":rows}, open(os.path.join(D,"traps_spec.json"),"w"), indent=0)

# ---- annotation.csv: keep authored 'detail' verbatim; swap the 'location' column to this workbook ----
orig_ann=list(csv.DictReader(open(os.path.join(D,"orig","annotation.csv"))))
NEW_LOC=[
 f"{R['spa_bonus_rule']}, {R['spa_cap']}",                 # 1 Schedule 6 terms + cap comment
 f"{R['uk_ebitda']}, {R['uk_accrual']}",                   # 2 UK P&L EBITDA + accrual
 f"{R['tb_6450']}, {R['de_pnl_accts']}",                   # 3 TB 6450 vs DE P&L account list
 f"{R['de_pnl_total']}, {R['fx_first']}:{R['fx_last']}",   # 4 DE EBITDA translated
 f"{R['bg_sensors']}, {R['bg_norrland']}, {R['bg_lausitz']}",  # 5 Buyer Group membership
 f"{R['cr_sensors']}",                                     # 6 Corvane Sensors revenue
 f"{R['cr_norrland_may']}, {R['tb_icnfab']}",              # 7 Norrland C-U12 + IC-NFAB
 f"{R['cr_weissach']}, {R['fx_first']}:{R['fx_last']}",    # 8 Weissach EUR revenue
 f"{R['adj_kassel']}, {R['spa_cap']}",                     # 9 restructuring + cap
 f"{R['tb_recharge']}",                                    # 10 buyer-requested recharge
 f"{R['tb_moselland']}",                                   # 11 litigation / Moselland
 f"{R['spa_threshold']}, {R['spa_mult']}",                 # 12 earn-out solve
]
# authored annotation may have 11 or 12 steps; map by index, keep extra steps' detail if counts differ
with open(os.path.join(D,"annotation.csv"),"w",newline="") as f:
    w=csv.writer(f); w.writerow(["step","kind","location","detail"])
    for i,s in enumerate(orig_ann):
        loc = NEW_LOC[i] if i < len(NEW_LOC) else s["location"]
        w.writerow([s["step"], s["kind"], loc, s["detail"]])
ann_rows=[{"1":s["step"],"2":s["kind"],"3":(NEW_LOC[i] if i<len(NEW_LOC) else s["location"]),"4":s["detail"]}
          for i,s in enumerate(orig_ann)]
json.dump({"rows":ann_rows}, open(os.path.join(D,"annotation_spec.json"),"w"), indent=0)

# ---- labels (card) ----
json.dump({
 "combos":{"Category":"Review a draft","Workbook type":"Model","Kind of task":"Structured report","Main ask":"Compute"},
 "multi":{"Where the decisive fact lives":["A cell comment","The formula itself"]},
 "time":4,
 "aiuse":"I built this task with an AI assistant. It helped generate the workbook (a UK/DE trial balance, P&L, FX, contract register and adjustments log) and compute the reference figures from my design. I set the SPA rules and the four traps myself — a recoded intercompany sales line the register misses, a TB leasing account left out of the DE P&L, the 240k bonus accrual superseded by the 10%-of-payment rule, and a 40% associate treated as a subsidiary — and I checked every figure and rubric line against the workbook."
}, open(os.path.join(D,"labels_spec.json"),"w"), indent=1)

print("kept authored text; repointed", len(orig_traps),"traps and", len(orig_ann),"steps to this workbook.")
print("trap evidence ->", NEW_EVIDENCE)
