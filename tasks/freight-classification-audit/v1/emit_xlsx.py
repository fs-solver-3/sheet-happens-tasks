import design as X
from writer2 import write_xlsx
import os
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")

cover = [
    ["Harborne Logistics — carrier invoice check", ""],
    ["", ""],
    ["Carrier", "Harborne Logistics"], ["Customer", "Caldwell Ceramics"],
    ["Invoice period", "1 November 2026 to 30 November 2026"],
    ["Consignments invoiced", len(X.C)],
    ["Status", "Draft — review before paying"],
]
contract = [
    ["Harborne Logistics — haulage agreement with Caldwell Ceramics", ""],
    ["", ""],
    ["Per-pallet rate, zone A", 62.00], ["Per-pallet rate, zone B", 78.00], ["Per-pallet rate, zone C", 95.00],
    ["Fuel surcharge", "9% of freight"],
    ["Payable pallets", "Freight is payable on the pallets signed for on the proof of delivery."],
    ["Period", "Pay consignments delivered within the invoice period (1–30 November 2026)."],
    ["Marrick Stores", "Zone C"],
]
comments_contract = [("B9", "Rate held at 70.00 per pallet for Marrick Stores under the 2025 account renegotiation — overrides the zone card.")]
consignee_master = [["consignee","zone"]] + [[n,z] for n,z in X.Z.items()]

despatch = [["consignment_id","consignee","consignment_note","pallets","collected","status"]]
pod_rows = [["consignment_id","consignee","pallets_signed","pod_date"]]
pod_comments = []
invoice = [["consignment_id","consignee","zone","pallets","rate_per_pallet","freight","fuel_9pct","line_total","consignment_note"]]

for c in X.C:
    cid,name,cn,pallets,podp,poddate,podname,status,dup,trap = c
    despatch.append([cid,name,cn,pallets,"within period",status])
    # POD row: present when there is a signed POD (podp not None)
    if podp is not None:
        pod_consignee = podname if podname else name
        pod_rows.append([cid, pod_consignee, podp, poddate])
        if trap=="returned":
            # comment on this POD row's pallets_signed cell (col C)
            r = len(pod_rows)   # 1-based row index in the sheet (header is row 1)
            pod_comments.append((f"C{r}", "Goods returned to depot on arrival — not delivered; POD retained for records only."))
    # Carrier invoice line: carrier bills 'pallets' at zone card x fuel (no neg/rebate/short applied)
    zrate = X.ZONE_RATE[X.Z[name]]
    freight = round(pallets*zrate,2)
    line = round(freight*(1+X.FUEL),2)
    invoice.append([cid,name,X.Z[name],pallets,f"{zrate:.2f}",f"{freight:.2f}",f"{round(line-freight,2):.2f}",f"{line:.2f}",cn])

rebates = [["Volume rebates — internal working tab (not for the carrier)","",""],["","",""],
           ["consignee","rebate_on_freight","note"],
           ["Crompton Retail","10%","Q4 volume agreement, applies to November freight"]]

sheets = [
    {"name":"Cover","rows":cover},
    {"name":"Contract","rows":contract,"comments":comments_contract},
    {"name":"Consignee master","rows":consignee_master},
    {"name":"Despatch log","rows":despatch},
    {"name":"POD","rows":pod_rows,"comments":pod_comments},
    {"name":"Carrier invoice","rows":invoice},
    {"name":"Rebates","rows":rebates,"hidden":True},
]
write_xlsx(OUT, sheets)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(X.C), "consignments;",
      len(pod_comments), "POD comments")
