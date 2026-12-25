import design as X, os
S="/tmp/claude-1000/-home-desktopuser-Work-sheet/a90cb248-881d-449f-b9f5-b7e2c7bf555b/scratchpad"
contract=[["Harborne Logistics — haulage agreement with Caldwell Ceramics",""],["",""],
 ["Per-pallet rate, zone A","62.00"],["Per-pallet rate, zone B","78.00"],["Per-pallet rate, zone C","95.00"],
 ["Fuel surcharge","9% of freight"],
 ["Payable pallets","Freight is payable on the pallets signed for on the proof of delivery."],
 ["Consignee rates","Standard zone rates apply unless a consignee-specific rate is agreed (see notes)."],
 ["Marrick Stores","Zone C   [CELL COMMENT on this cell: \"Rate held at 70.00/pallet for Marrick Stores under the 2025 account renegotiation - overrides the zone card.\"]"]]
consignee=[["consignee","town","zone"],
 ["Oakleigh Tiles","Derby","A"],["Marrick Stores","Leeds","C"],["Pemberton DIY","Hull","B"],
 ["Hartwell Homeware","Stoke","B"],["Beckford Supplies","Carlisle","C"],["Crompton Retail","Derby","A"]]
# despatch log: the 7 consignments + some decoy bookings; CONS-05 cancelled
despatch=[["consignment_id","consignee","consignment_note","pallets","collected","status"]]
for cid,cons,zone,desp,signed,cn,status,date in X.CONS:
    despatch.append([cid,cons,cn,desp,date,status])
despatch+=[["CONS-08","Oakleigh Tiles","CN-808",7,"12 Oct 2026","ok (next week's invoice)"],
 ["CONS-09","Pemberton DIY","CN-809",5,"17 Oct 2026","cancelled"]]
pod=[["consignment_id","consignee","pallets_signed","pod_date"]]
for cid,cons,zone,desp,signed,cn,status,date in X.CONS:
    if status!="cancelled": pod.append([cid,cons,signed,date])
invoice=[["consignment_id","consignee","zone","pallets","rate_per_pallet","freight","fuel_9pct","line_total","consignment_note"]]
for l in X.invoice:
    invoice.append([l["cid"],l["consignee"],l["zone"],l["pallets"],f'{l["rate"]:.2f}',f'{l["freight"]:.2f}',f'{round(l["total"]-l["freight"],2):.2f}',f'{l["total"]:.2f}',l["cn"]])
draft=[["Draft invoice check (clerk) — check before paying",""],["",""],["Item","GBP"],
 ["Total payable",f'{X.naive["payable"]:.2f}'],["Invoiced total",f'{X.naive["invoiced"]:.2f}'],["Short-pay",f'{X.naive["shortpay"]:.2f}']]
prompt="""Hi — Harborne Logistics' invoice for the week commencing 12 October 2026 looks high and I want it checked before we pay. Using the haulage agreement on the Contract tab, work out what Caldwell Ceramics should actually pay.

Send a table headed Consignment | Pallets paid | Freight (GBP) | Payable (GBP), one row per consignment on the invoice, then a Total row. Freight is before the fuel surcharge; Payable includes it. Give amounts to the penny. Then close with two lines: "Invoiced: GBP X" and "Short-pay: GBP X".
"""
def tab(t,rows):
    out=[f"### {t}"," | ".join(str(c) for c in rows[0])]
    for r in rows[1:]:
        if not any(str(c).strip() for c in r): continue
        out.append(" | ".join(str(c) for c in r))
    return "\n".join(out)
parts=["# TASK PROMPT (from a colleague)\n"+prompt,"\n# WORKBOOK CONTENTS (tabs; a [CELL COMMENT ...] marks a note attached to a cell)\n",
 tab("Contract",contract),tab("Consignee master",consignee),tab("Despatch log",despatch),tab("POD",pod),tab("Carrier invoice",invoice),tab("Draft summary",draft)]
open(os.path.join(S,"solver_input_freight.md"),"w").write("\n\n".join(parts))
print("emitted; GOLDEN",X.golden)
