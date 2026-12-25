import design as X
from writer2 import write_xlsx
import os
OUT = os.path.join(os.path.dirname(__file__), "workbook.xlsx")

cover = [
    ["Harborne Logistics — carrier invoice check", ""],
    ["", ""],
    ["Carrier", "Harborne Logistics"], ["Customer", "Caldwell Ceramics"],
    ["Week commencing", "12 October 2026"],
    ["Consignments invoiced", len(X.C)],
    ["Status", "Draft — check before paying"],
]
contract = [
    ["Harborne Logistics — haulage agreement with Caldwell Ceramics", ""],
    ["", ""],
    ["Per-pallet rate, zone A", 62.00], ["Per-pallet rate, zone B", 78.00], ["Per-pallet rate, zone C", 95.00],
    ["Fuel surcharge", "9% of freight"],
    ["Payable pallets", "Freight is payable on the pallets signed for on the proof of delivery."],
    ["Consignee rates", "Standard zone rates apply unless a consignee-specific rate is agreed."],
    ["Marrick Stores", "Zone C"],
]
comments_contract = [("B9", "Rate held at 70.00 per pallet for Marrick Stores under the 2025 account renegotiation — overrides the zone card.")]
consignee_master = [["consignee","zone"]] + [[n,z] for n,z in X.Z.items()]

despatch = [["consignment_id","consignee","consignment_note","pallets","collected","status"]]
pod = [["consignment_id","consignee","pallets_signed","pod_date"]]
invoice = [["consignment_id","consignee","zone","pallets","rate_per_pallet","freight","fuel_9pct","line_total","consignment_note"]]
for c in X.C:
    cid,name,cn,desp,podp,status,dup,trap = c
    despatch.append([cid,name,cn,desp,"13 Oct 2026",status])
    if status != "cancelled":
        pod.append([cid,name, podp if podp is not None else desp, "13 Oct 2026"])
    zrate = X.ZONE_RATE[X.Z[name]]
    freight = round(desp*zrate,2); line = X.invoiced_line(c)
    invoice.append([cid,name,X.Z[name],desp,f"{zrate:.2f}",f"{freight:.2f}",f"{round(line-freight,2):.2f}",f"{line:.2f}",cn])

rebates = [["Volume rebates — internal working tab (not for the carrier)","",""],["","",""],
           ["consignee","rebate_on_freight","note"],
           ["Crompton Retail","10%","Q4 volume agreement, applies to October freight"]]

sheets = [
    {"name":"Cover","rows":cover},
    {"name":"Contract","rows":contract,"comments":comments_contract},
    {"name":"Consignee master","rows":consignee_master},
    {"name":"Despatch log","rows":despatch},
    {"name":"POD","rows":pod},
    {"name":"Carrier invoice","rows":invoice},
    {"name":"Rebates","rows":rebates,"hidden":True},
]
write_xlsx(OUT, sheets)
print("wrote", OUT, os.path.getsize(OUT), "bytes;", len(X.C), "consignments")
