"""Write workbook.xlsx for ravelstone-hh-bills from design.py's data."""
import os, sys, datetime as dt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design as D
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter

HERE = os.path.dirname(os.path.abspath(__file__))
BOLD = Font(name="Calibri", bold=True)
TITLE = Font(name="Calibri", bold=True, size=13)
NOTE = Font(name="Arial", size=9, italic=True)
HEAD_FILL = PatternFill("solid", fgColor="DDEBF7")
DATE = "dd/mm/yyyy"

wb = Workbook()


def sheet(name, first=False):
    ws = wb.active if first else wb.create_sheet()
    ws.title = name
    return ws


def header(ws, row, cols):
    for i, c in enumerate(cols, 1):
        cell = ws.cell(row=row, column=i, value=c)
        cell.font = BOLD
        cell.fill = HEAD_FILL
        cell.alignment = Alignment(wrap_text=True, vertical="top")


def widths(ws, ws_w):
    for i, w in enumerate(ws_w, 1):
        ws.column_dimensions[get_column_letter(i)].width = w


S = {s["name"]: s for s in D.SITES}
mp = {s["name"]: [int(m[0]) for m in s["meters"]] for s in D.SITES}

# ---------------------------------------------------------------- Read me
ws = sheet("Read me", first=True)
ws["A1"] = "Ravelstone Foods Ltd - site electricity data pack, August 2026"
ws["A1"].font = TITLE
lines = [
    "Prepared by the Energy & Utilities team for the August 2026 network charge (DUoS) check. All five factories are LV half-hourly sites in the South Eastern Power Networks (SEPN) area.",
    "",
    "Tabs",
    "Sites - site register: MPANs, line loss factor class (LLFC), tariff, Maximum Import Capacity (MIC).",
    "Meter details - meter technical details held on file for each MPAN.",
    "Meter works log - jobs carried out by our meter operator (MOP) this year.",
    "HH download - AMR half-hourly download for every MPAN, 1 to 31 August 2026.",
    "DUoS tariff 2026-27 - SEPN Annex 1 schedule of charges and time bands (effective 1 April 2026).",
    "Charging statement - extract from the SEPN LC14 Use of System charging statement, effective 1 April 2026, v1.3.",
    "Correspondence - emails about the sites.",
    "Corvel July invoice - DUoS fixed and capacity lines from Corvel's July 2026 invoice.",
    "",
    "HH download columns",
    "SP = settlement period; SP1 is 00:00-00:30, SP48 is 23:30-24:00, UK clock time.",
    "AI = active import (kWh). RI = reactive import (kVArh). RE = reactive export (kVArh).",
    "Values are in meter (secondary) units as read from the meter. Primary kWh / kVArh = meter units x meter multiplier.",
    "Received = date the data collector sent the data.",
    "",
    "Data notes",
    "Records in this pack are as received and have not been cleaned. Where a record is shown to be wrong, for example by a keying error or by what an engineer found on site, it is corrected to what actually happened before the bill is checked.",
]
for i, t in enumerate(lines, 3):
    ws.cell(row=i, column=1, value=t)
    if t in ("Tabs", "HH download columns"):
        ws.cell(row=i, column=1).font = BOLD
ws.column_dimensions["A"].width = 130

# ---------------------------------------------------------------- Sites
ws = sheet("Sites")
header(ws, 1, ["Site", "Address", "MPAN", "Supply", "LLFC", "DUoS tariff", "MIC (kVA)",
               "MIC effective from", "DUoS account", "Site contact", "Notes"])
site_rows = [
    ["Ashford", "Unit 4, Orbital Park, Ashford TN24", mp["Ashford"][0], "LV HH (CT)", 72, "LV Site Specific Band 2", D.REG_MIC["Ashford"],
     dt.date(2021, 4, 1), "ASH-01", "R. Mensah", "Chiller line extension 2026."],
    ["Sittingbourne", "Eurolink Way, Sittingbourne ME10", mp["Sittingbourne"][0], "LV HH (CT)", 72, "LV Site Specific Band 2", 850,
     dt.date(2026, 8, 3), "SIT-01", "J. Halloran", "MIC reduced after the line 4 move to Ashford."],
    ["Hastings", "Ivyhouse Lane, Hastings TN35 (main incomer)", mp["Hastings"][0], "LV HH (CT)", 73, "LV Site Specific Band 3", 880,
     dt.date(2020, 6, 1), "HAS-01", "P. Sandhu", "Main incomer."],
    ["Hastings", "Ivyhouse Lane, Hastings TN35 (second incomer)", mp["Hastings"][1], "LV HH (CT)", 73, "LV Site Specific Band 3", 880,
     dt.date(2020, 6, 1), "HAS-01", "P. Sandhu", "Second incomer."],
    ["Crawley", "Manor Royal, Crawley RH10", mp["Crawley"][0], "LV HH (CT)", 73, "LV Site Specific Band 3", D.REG_MIC["Crawley"],
     dt.date(2017, 1, 1), "CRA-01", "A. Kowalczyk", "PFC capacitor bank serviced annually (March)."],
    ["Maidstone", "Parkwood Industrial Estate, Maidstone ME15", mp["Maidstone"][0], "LV HH (CT)", 74, "LV Site Specific Band 4", D.MAID_NEW_MIC,
     dt.date(2026, 8, 14), "MAI-01", "L. Achterberg", "MIC reduced after the compressor house closed."],
]
for r, row in enumerate(site_rows, 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(row=r, column=c, value=v)
        if isinstance(v, dt.date):
            cell.number_format = DATE
        if c == 3:
            cell.number_format = "0"
widths(ws, [14, 42, 16, 12, 7, 24, 10, 12, 12, 14, 40])
ws.freeze_panes = "A2"

# ---------------------------------------------------------------- Meter details
ws = sheet("Meter details")
header(ws, 1, ["MPAN", "Site", "Meter serial", "Meter type", "CT ratio", "VT ratio", "Meter multiplier",
               "MTD record date", "MOP"])
mtd = {"Ashford": dt.date(2019, 3, 6), "Sittingbourne": dt.date(2018, 10, 2), "Hastings": dt.date(2020, 6, 9),
       "Crawley": dt.date(2023, 3, 14), "Maidstone": dt.date(2016, 11, 21)}
r = 2
for s in D.SITES:
    for (m, serial, ct, mult) in s["meters"]:
        ct, mult = D.MTD_SHOWN.get(m, (ct, mult))
        if m in D.MTD_SHOWN:
            from openpyxl.comments import Comment
            ws.cell(row=r, column=5).comment = Comment(
                "M. Doyle 10/02/2026: CT nameplates on the second incomer read 400/5 A, not 300/5 A as held on the MTD. "
                "Query raised with the data collector; MTD not yet corrected.", "M. Doyle")
        for c, v in enumerate([int(m), s["name"], serial, "CT-operated 4-quadrant HH", ct, "n/a (LV)", mult,
                               mtd[s["name"]], "Kestrel Metering Services"], 1):
            cell = ws.cell(row=r, column=c, value=v)
            if isinstance(v, dt.date):
                cell.number_format = DATE
            if c == 1:
                cell.number_format = "0"
        r += 1
widths(ws, [16, 14, 13, 26, 9, 10, 11, 13, 26])

# ---------------------------------------------------------------- Meter works log
ws = sheet("Meter works log")
header(ws, 1, ["Job ref", "Date", "Time", "Site", "MPAN", "Job type", "Engineer notes", "Status"])
J = [
    ("KMS-260114-03", dt.date(2026, 1, 14), "11:20", "Crawley", "Routine inspection", "Seals intact, display and LEDs normal. No defects.", "Closed"),
    ("KMS-260127-11", dt.date(2026, 1, 27), "09:05", "Maidstone", "Comms fault", "GSM modem not responding. Antenna moved to cabinet roof, signal -79 dBm. Data back-filled by DC.", "Closed"),
    ("KMS-260210-02", dt.date(2026, 2, 10), "14:40", "Hastings", "Routine inspection", "Both incomers checked. Second incomer meter cover cracked, replaced.", "Closed"),
    ("KMS-260303-07", dt.date(2026, 3, 3), "10:15", "Sittingbourne", "Clock check", "Meter clock 41 s fast, resynchronised.", "Closed"),
    ("KMS-260318-01", dt.date(2026, 3, 18), "08:30", "Crawley", "Customer request", "Attended with site electrician for PFC capacitor bank service. Meter not disturbed.", "Closed"),
    ("KMS-260402-05", dt.date(2026, 4, 2), "13:10", "Ashford", "Routine inspection", "Seals intact. Recommend CT chamber label replacement at next visit.", "Closed"),
    ("KMS-260415-09", dt.date(2026, 4, 15), "09:45", "Maidstone", "Seal check", "Seal on terminal cover broken by contractor. Re-sealed, no evidence of interference.", "Closed"),
    ("KMS-260506-04", dt.date(2026, 5, 6), "15:20", "Hastings", "Comms fault", "Main incomer modem SIM expired. SIM replaced. DC confirms dial-in OK.", "Closed"),
    ("KMS-260521-02", dt.date(2026, 5, 21), "10:00", "Sittingbourne", "Routine inspection", "No defects.", "Closed"),
    ("KMS-260609-06", dt.date(2026, 6, 9), "11:35", "Crawley", "Clock check", "Clock within 5 s. No action.", "Closed"),
    ("KMS-260617-03", dt.date(2026, 6, 17), "14:00", "Ashford", "Site survey", "Survey for new chiller line supply. Existing 400/5 A CTs undersized for planned load; replacement quoted.", "Closed"),
    ("KMS-260626-04", dt.date(2026, 6, 26), "07:40", "Ashford", "DNO works attendance", "Attended SEPN cut-out and service fuse upgrade for the supply capacity increase. Meter disconnected and reconnected, seals replaced, comms OK.", "Closed"),
    ("KMS-260629-02", dt.date(2026, 6, 29), "08:10", "Crawley", "DNO works attendance", "Attended SEPN cut-out and service fuse upgrade for the supply capacity increase. Meter disconnected and reconnected, seals replaced, comms OK.", "Closed"),
    ("KMS-260630-08", dt.date(2026, 6, 30), "09:25", "Maidstone", "Routine inspection", "No defects.", "Closed"),
    ("KMS-260708-01", dt.date(2026, 7, 8), "10:50", "Hastings", "Clock check", "Second incomer clock 2 min slow after power cut, resynchronised.", "Closed"),
    ("KMS-260722-05", dt.date(2026, 7, 22), "13:30", "Sittingbourne", "Seal check", "Seals intact.", "Closed"),
    ("KMS-260805-02", dt.date(2026, 8, 5), "08:55", "Crawley", "Routine inspection", "No defects.", "Closed"),
    ("KMS-260812-01", dt.date(2026, 12, 8), "10:30", "Ashford", "Planned outage attendance",
     "Planned outage 09:40-10:25 for the chiller line connection. Meter re-commissioned and sealed, comms OK at 10:30. Meter and serial unchanged.",
     "Closed"),
    ("KMS-260819-04", dt.date(2026, 8, 19), "11:15", "Crawley", "Customer request", "PFC capacitor bank stage 3 contactor replaced by site electrician. Meter checked, no fault.", "Closed"),
    ("KMS-260823-02", dt.date(2026, 8, 23), "09:40", "Sittingbourne", "Comms fault", "No dial-in since 21/08 00:00. Modem rebooted, comms restored. DC to re-collect.", "Closed"),
    ("KMS-260827-06", dt.date(2026, 8, 27), "14:05", "Maidstone", "Routine inspection", "Compressor house isolated. No metering defects.", "Closed"),
]
mp_of = {"Crawley": mp["Crawley"][0], "Maidstone": mp["Maidstone"][0], "Hastings": mp["Hastings"][0],
         "Sittingbourne": mp["Sittingbourne"][0], "Ashford": mp["Ashford"][0]}
for r, (ref, d, t, site, jt, notes, st) in enumerate(J, 2):
    m = mp_of[site]
    if ref == "KMS-260210-02" or ref == "KMS-260708-01":
        m = mp["Hastings"][1]
    for c, v in enumerate([ref, d, t, site, m, jt, notes, st], 1):
        cell = ws.cell(row=r, column=c, value=v)
        if isinstance(v, dt.date):
            cell.number_format = DATE
        if c == 5:
            cell.number_format = "0"
        if c == 7:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
widths(ws, [15, 11, 7, 14, 16, 24, 90, 28])
from openpyxl.drawing.image import Image as XLImage
pic = XLImage(os.path.join(HERE, "jobsheet.png"))
ws.add_image(pic, "J3")
ws.freeze_panes = "A2"

# ---------------------------------------------------------------- HH download
ws = sheet("HH download")
header(ws, 1, ["MPAN", "Date", "SP", "AI", "RI", "RE", "Received"])
for r, row in enumerate(D.rows, 2):
    m, d, sp, ai, ri, re_, stt, rec = row
    if int(m) == mp["Crawley"][0] and d == D.CRAWLEY_SWAP_DAY:
        d = dt.date(2026, 1, 8)            # keyed month first by the collector
    ws.cell(row=r, column=1, value=int(m)).number_format = "0"
    ws.cell(row=r, column=2, value=d).number_format = DATE
    ws.cell(row=r, column=3, value=sp)
    for c, v in ((4, ai), (5, ri), (6, re_)):
        ws.cell(row=r, column=c, value=v).number_format = "0.000"
    ws.cell(row=r, column=7, value=rec).number_format = DATE
widths(ws, [16, 11, 5, 9, 9, 9, 11])
ws.freeze_panes = "A2"

# ---------------------------------------------------------------- DUoS tariff
ws = sheet("DUoS tariff 2026-27")
ws["A1"] = "South Eastern Power Networks - Annex 1: Schedule of charges for use of the Distribution System by LV and HV Designated Properties"
ws["A1"].font = TITLE
ws["A2"] = "Effective from 1 April 2026 - final LV and HV charges"
header(ws, 4, ["Tariff name", "Open LLFCs", "PCs", "Red unit charge p/kWh", "Amber unit charge p/kWh",
               "Green unit charge p/kWh", "Fixed charge p/MPAN/day", "Capacity charge p/kVA/day",
               "Exceeded capacity charge p/kVA/day", "Reactive power charge p/kVArh"])
tar = [
    ["LV Site Specific No Residual", 70, 0, 11.311, 0.389, 0.121, 20.81, 8.57, 8.57, 0.361],
    ["LV Site Specific Band 1", 71, 0, 11.311, 0.389, 0.121, 46.56, 8.57, 8.57, 0.361],
    ["LV Site Specific Band 2", 72, 0, 11.311, 0.389, 0.121, 65.81, 8.57, 8.57, 0.361],
    ["LV Site Specific Band 3", 73, 0, 11.311, 0.389, 0.121, 89.87, 8.57, 8.57, 0.361],
    ["LV Site Specific Band 4", 74, 0, 11.311, 0.389, 0.121, 182.28, 8.57, 8.57, 0.361],
    ["LV Sub Site Specific No Residual", 80, 0, 6.923, 0.215, 0.068, 17.37, 7.39, 7.39, 0.214],
    ["LV Sub Site Specific Band 1", 81, 0, 6.923, 0.215, 0.068, 43.13, 7.39, 7.39, 0.214],
    ["LV Sub Site Specific Band 2", 82, 0, 6.923, 0.215, 0.068, 62.38, 7.39, 7.39, 0.214],
    ["LV Sub Site Specific Band 3", 83, 0, 6.923, 0.215, 0.068, 86.44, 7.39, 7.39, 0.214],
    ["LV Sub Site Specific Band 4", 84, 0, 6.923, 0.215, 0.068, 178.84, 7.39, 7.39, 0.214],
    ["HV Site Specific No Residual", 90, 0, 6.010, 0.177, 0.056, 175.83, 6.66, 6.66, 0.186],
    ["HV Site Specific Band 1", 91, 0, 6.010, 0.177, 0.056, 360.69, 6.66, 6.66, 0.186],
    ["HV Site Specific Band 2", 92, 0, 6.010, 0.177, 0.056, 636.85, 6.66, 6.66, 0.186],
    ["HV Site Specific Band 3", 93, 0, 6.010, 0.177, 0.056, 832.37, 6.66, 6.66, 0.186],
    ["HV Site Specific Band 4", 94, 0, 6.010, 0.177, 0.056, 2071.80, 6.66, 6.66, 0.186],
]
for r, row in enumerate(tar, 5):
    for c, v in enumerate(row, 1):
        cell = ws.cell(row=r, column=c, value=v)
        if c in (4, 5, 6, 10):
            cell.number_format = "0.000"
        elif c in (7, 8, 9):
            cell.number_format = "0.00"
r0 = 5 + len(tar) + 2
ws.cell(row=r0, column=1, value="Time bands for LV and HV Designated Properties").font = BOLD
header(ws, r0 + 1, ["Time periods", "Red time band", "Amber time band", "Green time band"])
tb = [["Monday to Friday (including bank holidays), all year", "16:00 - 19:00", "07:00 - 16:00 and 19:00 - 23:00", "00:00 - 07:00 and 23:00 - 24:00"],
      ["Saturday and Sunday, all year", "", "", "00:00 - 24:00"]]
for i, row in enumerate(tb, r0 + 2):
    for c, v in enumerate(row, 1):
        ws.cell(row=i, column=c, value=v)
ws.cell(row=r0 + 4, column=1, value="All the above times are in UK clock time.").font = NOTE
widths(ws, [44, 11, 7, 14, 14, 14, 14, 14, 16, 16])

# ---------------------------------------------------------------- Charging statement
ws = sheet("Charging statement")
ws["A1"] = "SEPN LC14 Use of System Charging Statement - effective 1 April 2026, V1.3 (extract, section 2)"
ws["A1"].font = TITLE
header(ws, 3, ["Para", "Text"])
paras = [
    ("2.36", "The following sections explain the application of capacity charges and exceeded capacity charges."),
    ("2.37", "The chargeable capacity is, for each billing period, the MIC/MEC, as detailed below."),
    ("2.38", "The MIC/MEC will be agreed with us at the time of connection or pursuant to a later change in requirements. Following such an agreement (be it at the time of connection or later) no reduction in MIC/MEC will be allowed for a 12 month period."),
    ("2.39", "Reductions to the MIC/MEC may only be permitted once in a 12 month period. Where the MIC/MEC is reduced the new lower level will be agreed with reference to the level of the Customer's maximum import and/or export demand respectively. The new MIC/MEC will be applied from the start of the next billing period after the date that the request was received. It should be noted that, where a new lower level is agreed, the original capacity may not be available in the future without the need for network reinforcement and associated charges."),
    ("2.39A", "Where a request to reduce the MIC/MEC is received on or before the 15th day of a billing period, the new MIC/MEC will be applied from the date the request was received."),
    ("2.40", "In the absence of an agreement, the chargeable capacity, save for error or omission, will be based on the last MIC/MEC that we have previously agreed for the relevant premises' connection."),
    ("2.41", "Where a Customer takes additional unauthorised capacity over and above the MIC/MEC, the excess will be classed as exceeded capacity. The exceeded portion of the capacity will be charged at the excess capacity charge p/kVA/day rate, based on the difference between the MIC/MEC and the actual capacity used. This will be charged for the full duration of the billing period in which the breach occurs. Demand exceeded capacity = max(2 x SQRT(AI^2 + max(RI, RE)^2) - MIC, 0), where AI = active import (kWh), RI = reactive import (kVArh), RE = reactive export (kVArh), MIC = maximum import capacity (kVA)."),
    ("2.42", "Only reactive import and reactive export values occurring at times of active import are used in the calculation. Where data for two or more MPANs is aggregated for billing purposes the HH consumption values are summated prior to the calculation above."),
    ("2.43", "This calculation is completed for every half hour and the maximum value from the billing period is applied."),
    ("2.44", "Generation exceeded capacity = max(2 x SQRT(AE^2 + max(RI, RE)^2) - MEC, 0), where AE = active export (kWh), MEC = maximum export capacity (kVA). Only reactive import and reactive export values occurring at times of active export are used in the calculation."),
    ("2.45", "This calculation is completed for every half hour and the maximum value from the billing period is applied."),
    ("2.46", "Where standby capacity charges are applied, the charge will be set at the same rate as that applied to normal MIC."),
    ("2.47", "There is no minimum capacity threshold."),
    ("2.48", "When an individual HH metered MPAN's reactive power (measured in kVArh) at LV and HV Designated Properties exceeds 33% of its total active power (measured in kWh) in any given half hour, excess reactive power charges will apply. This threshold is equivalent to an average power factor of 0.95 during that half hour. Any reactive units in excess of the 33% threshold are charged at the rate appropriate to the particular charge."),
    ("2.49", "Power Factor is calculated as follows: Cos theta = Power Factor, where theta is the angle whose tangent is kVArh / kWh."),
    ("2.50", "Demand chargeable kVArh = max(max(RI, RE) - (SQRT(1 / 0.95^2 - 1) x AI), 0), where AI = active import (kWh), RI = reactive import (kVArh), RE = reactive export (kVArh)."),
    ("2.51", "Only reactive import and reactive export values occurring at times of active import are used in the calculation. Where data for two or more MPANs is aggregated for billing purposes the HH consumption values are summated prior to the calculation above."),
    ("2.52", "The square root calculation will be to two decimal places."),
    ("2.53", "This calculation is completed for every half hour and the values summated over the billing period."),
    ("2.54", "Generation chargeable kVArh = max(max(RI, RE) - (SQRT(1 / 0.95^2 - 1) x AE), 0). Only reactive import and reactive export values occurring at times of active export are used in the calculation."),
    ("2.55", "The square root calculation will be to two decimal places."),
    ("2.56", "This calculation is completed for every half hour and the values summated over the billing period."),
]
for r, (p, t) in enumerate(paras, 4):
    a = ws.cell(row=r, column=1, value=p)
    c = ws.cell(row=r, column=2, value=t)
    c.alignment = Alignment(wrap_text=True, vertical="top")
    if p == "2.39A":   # deleted in V1.3: whole row struck through
        a.font = Font(name="Calibri", strike=True)
        c.font = Font(name="Calibri", strike=True)
widths(ws, [7, 140])

# ---------------------------------------------------------------- Correspondence
ws = sheet("Correspondence")
header(ws, 1, ["Date", "From", "To", "Subject", "Message"])
mail = [
    (dt.datetime(2026, 7, 2, 16, 41), "accounts@corvel-energy.co.uk", "energy@ravelstone-foods.co.uk", "Renewal - fixed price from 1 October 2026",
     "Please find attached our renewal offer for all five sites. Network charges remain pass-through at cost on each monthly invoice."),
    (dt.datetime(2026, 8, 3, 8, 47), "j.halloran@ravelstone-foods.co.uk", "SEPN Connections", "Sittingbourne - MIC reduction, MPAN " + str(mp["Sittingbourne"][0]),
     "Good morning, line 4 has moved to our Ashford site, so please reduce the Maximum Import Capacity for MPAN " + str(mp["Sittingbourne"][0]) + " at Eurolink Way from 950 kVA to 850 kVA. Thanks, James Halloran, Site Manager, Sittingbourne."),
    (dt.datetime(2026, 8, 6, 14, 20), "SEPN Connections", "j.halloran@ravelstone-foods.co.uk", "RE: Sittingbourne - MIC reduction, MPAN " + str(mp["Sittingbourne"][0]),
     "Dear Mr Halloran, we received your request on 3 August 2026 and have agreed a revised Maximum Import Capacity of 850 kVA for this MPAN. Kind regards, Connections Team."),
    (dt.datetime(2026, 8, 14, 9, 12), "l.achterberg@ravelstone-foods.co.uk", "SEPN Connections", "Maidstone - MIC reduction, MPAN " + str(mp["Maidstone"][0]),
     "Hello, following the closure of our compressor house at Parkwood, please reduce the Maximum Import Capacity for MPAN " + str(mp["Maidstone"][0]) + " from 1,250 kVA to 900 kVA with immediate effect. Regards, Lena Achterberg, Site Engineer, Maidstone."),
    (dt.datetime(2026, 8, 19, 11, 3), "SEPN Connections", "l.achterberg@ravelstone-foods.co.uk", "RE: Maidstone - MIC reduction, MPAN " + str(mp["Maidstone"][0]),
     "Dear Ms Achterberg, we received your request on 14 August 2026 and have agreed a revised Maximum Import Capacity of 900 kVA for this MPAN. Please note that the original capacity may not be available in the future without network reinforcement. Kind regards, Connections Team."),
    (dt.datetime(2026, 8, 20, 8, 30), "energy@ravelstone-foods.co.uk", "site-managers@ravelstone-foods.co.uk", "Site register updated",
     "Sittingbourne's MIC is now 850 kVA and Maidstone's 900 kVA in the site register. Reminder that August meter data will be pulled at month end for the DUoS check."),
    (dt.datetime(2026, 8, 26, 15, 2), "a.kowalczyk@ravelstone-foods.co.uk", "energy@ravelstone-foods.co.uk", "Crawley - PFC capacitor bank",
     "Stage 3 contactor on the capacitor bank has been replaced. Can we book the annual PFC service for March as usual?"),
]
for r, row in enumerate(mail, 2):
    for c, v in enumerate(row, 1):
        cell = ws.cell(row=r, column=c, value=v)
        if isinstance(v, dt.datetime):
            cell.number_format = "dd/mm/yyyy hh:mm"
        if c == 5:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
widths(ws, [16, 36, 36, 44, 100])


# ---------------------------------------------------------------- Corvel July invoice (DUoS pass-through lines)
ws = sheet("Corvel July invoice")
ws["A1"] = "Corvel Energy Ltd - invoice CVL-2607-04412, July 2026 - DUoS pass-through: fixed and capacity charges"
ws["A1"].font = BOLD
header(ws, 3, ["Site", "DUoS account", "MPAN(s)", "Days", "Fixed charge GBP", "Capacity kVA", "Capacity charge GBP",
               "Maximum demand kVA", "Exceeded capacity kVA", "Exceeded capacity charge GBP"])
JULY_MD = {"Ashford": 902.4, "Sittingbourne": 841.7, "Hastings": 771.9, "Crawley": 1061.3, "Maidstone": 1118.5}
ACC = {"Ashford": "ASH-01", "Sittingbourne": "SIT-01", "Hastings": "HAS-01", "Crawley": "CRA-01", "Maidstone": "MAI-01"}
for r, s_ in enumerate(D.SITES, 4):
    n = s_["name"]
    cap = s_["mic"]          # July capacity as SEPN billed it (agreed MIC in July)
    nm = len(s_["meters"])
    row = [n, ACC[n], ", ".join(str(m) for m in mp[n]) if nm > 1 else mp[n][0], 31,
           round(nm * D.FIXED[s_["band"]] * 31 / 100, 2), cap, round(cap * D.RATES["cap"] * 31 / 100, 2),
           JULY_MD[n], 0, 0.0]
    for c, v in enumerate(row, 1):
        cell = ws.cell(row=r, column=c, value=v)
        if c == 3 and not isinstance(v, str):
            cell.number_format = "0"
        if c in (5, 7, 10):
            cell.number_format = "#,##0.00"
        if c in (6, 8, 9):
            cell.number_format = "#,##0.0"
widths(ws, [14, 12, 30, 6, 14, 12, 16, 16, 16, 18])

wb.properties.creator = "Energy & Utilities"
wb.calculation.fullCalcOnLoad = False
out = os.path.join(HERE, "workbook.xlsx")
wb.save(out)
print("wrote", out, len(D.rows), "HH rows")

# openpyxl always writes calcPr fullCalcOnLoad; strip the attribute (there are no formulas to recalc)
import zipfile, shutil, re as _re
tmp = out + ".tmp"
with zipfile.ZipFile(out) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        data = zin.read(item.filename)
        if item.filename == "xl/workbook.xml":
            data = _re.sub(rb'\s*fullCalcOnLoad="[^"]*"', b"", data)
        zout.writestr(item, data)
shutil.move(tmp, out)
