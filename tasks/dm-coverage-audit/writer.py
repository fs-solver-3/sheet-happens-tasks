#!/usr/bin/env python3
"""Minimal pure-python .xlsx writer (no openpyxl). Supports str / int / float / date
cells, with a date number format. Dates are written as Excel serials (base 1899-12-30).
Builds workbook.xlsx for the dm-coverage-audit task from design.py / emit tab data."""
import zipfile, datetime, html

BASE = datetime.date(1899, 12, 30)

def _col(n):
    s=""
    while n>0:
        n,r=divmod(n-1,26); s=chr(65+r)+s
    return s

def _cell(ref, val):
    if isinstance(val, datetime.date) and not isinstance(val, datetime.datetime):
        serial=(val-BASE).days
        return f'<c r="{ref}" s="1"><v>{serial}</v></c>'
    if isinstance(val, bool):
        return f'<c r="{ref}" t="inlineStr"><is><t>{"TRUE" if val else "FALSE"}</t></is></c>'
    if isinstance(val, (int, float)):
        return f'<c r="{ref}"><v>{val}</v></c>'
    s=str(val)
    if s=="":
        return f'<c r="{ref}"/>'
    return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{html.escape(s)}</t></is></c>'

def _sheet_xml(rows):
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData>']
    for ri,row in enumerate(rows,1):
        cells="".join(_cell(f"{_col(ci)}{ri}",v) for ci,v in enumerate(row,1))
        out.append(f'<row r="{ri}">{cells}</row>')
    out.append('</sheetData></worksheet>')
    return "".join(out)

CT='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
{sheets}
</Types>'''

RELS='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>'''

STYLES='''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<numFmts count="1"><numFmt numFmtId="170" formatCode="dd\\ mmm\\ yyyy"/></numFmts>
<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts>
<fills count="1"><fill><patternFill patternType="none"/></fill></fills>
<borders count="1"><border/></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="170" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs>
</styleSheet>'''

def write_xlsx(path, sheets):
    n=len(sheets)
    sheet_overrides="\n".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1,n+1))
    wb_sheets="".join(f'<sheet name="{html.escape(nm)}" sheetId="{i}" r:id="rId{i}"/>' for i,(nm,_) in enumerate(sheets,1))
    workbook=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
      f'<sheets>{wb_sheets}</sheets></workbook>')
    wb_rels=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i in range(1,n+1):
        wb_rels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>')
    wb_rels.append(f'<Relationship Id="rId{n+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>')
    wb_rels.append('</Relationships>')
    with zipfile.ZipFile(path,"w",zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT.format(sheets=sheet_overrides))
        z.writestr("_rels/.rels", RELS)
        z.writestr("xl/workbook.xml", workbook)
        z.writestr("xl/_rels/workbook.xml.rels", "\n".join(wb_rels))
        z.writestr("xl/styles.xml", STYLES)
        for i,(_,rows) in enumerate(sheets,1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", _sheet_xml(rows))

if __name__=="__main__":
    import design as X
    def nm(p): return f"{X.patients[p]['forename']} {X.patients[p]['surname']}"
    contents=[["Millbrook Health Centre — diabetes monitoring coverage audit (Q3 2026)",""],
      ["As at 30 September 2026. Counts of patients. HbA1c in mmol/mol.",""],["",""],
      ["Tab","What it holds"],["Definitions","Reporting date and the audit definitions"],
      ["Register","One row per patient; registration and status"],
      ["HbA1c results","Lab HbA1c results log (all dates); comment column for lab notes"],
      ["Reviews","Review log (annual and other review types)"],
      ["Medication","Current prescriptions (reference)"],
      ["Draft summary","Coverage figures a colleague drafted (check before use)"]]
    defn=[["Audit definitions",""],["",""],
      ["Reporting date","The audit position is taken as at 30 September 2026."],
      ["Active register","Patients currently registered with the practice at the reporting date."],
      ["HbA1c monitoring","A patient's HbA1c is up to date if they have a valid HbA1c result in the 12 months to the reporting date."],
      ["Annual review","A patient's review is up to date if their annual diabetes review was completed in the 12 months to the reporting date."],
      ["Coverage","Coverage % = patients meeting the measure / active registered patients, to one decimal place."]]
    reg=[["patient_id","surname","forename","dob","sex","dx_code","registration_date","status","deregistration_date"]]
    for p in sorted(X.patients):
        pt=X.patients[p]
        reg.append([pt["id"],pt["surname"],pt["forename"],pt["dob"],pt["sex"],pt["dx"],pt["reg"],pt["status"],pt["dereg"] if pt["dereg"] else ""])
    hb=[["patient_id","patient_name","dob","test_date","result_mmol_mol","comment"]]
    for (pid,name,dob,dt,res,c) in X.hba1c: hb.append([pid,name,dob,dt,res,c])
    rv=[["patient_id","patient_name","dob","review_date","review_type","completed","status"]]
    for (pid,name,dob,dt,typ,comp,st) in X.reviews: rv.append([pid,name,dob,dt,typ,comp,st])
    import datetime as _dt
    med=[["patient_id","drug","dose","last_issued"]]
    drugs=["Metformin 500mg","Metformin 1g","Gliclazide 80mg","Empagliflozin 10mg","Insulin glargine","Sitagliptin 100mg"]
    for p in sorted(X.patients):
        med.append([p,X.rng.choice(drugs),X.rng.choice(["OD","BD","TDS"]),X.WIN_START+_dt.timedelta(days=X.rng.randint(0,360))])
    draft=[["Draft coverage figures (prepared by the audit clerk — please check before sending)",""],["",""],
      ["Metric","Count"],["Registered patients",X.naive["registered"]],["HbA1c monitored (last 12m)",X.naive["monitored"]],
      ["Reviews completed (last 12m)",X.naive["reviewed"]],["Overdue for review",X.naive["overdue"]],
      ["HbA1c coverage %",X.naive["hcov"]],["Review coverage %",X.naive["rcov"]]]
    sheets=[("Contents",contents),("Definitions",defn),("Register",reg),
            ("HbA1c results",hb),("Reviews",rv),("Medication",med),("Draft summary",draft)]
    write_xlsx("workbook.xlsx", sheets)
    print("wrote workbook.xlsx with", len(sheets), "tabs; GOLDEN", X.golden)
