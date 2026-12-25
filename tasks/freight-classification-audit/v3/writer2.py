#!/usr/bin/env python3
"""Minimal pure-python .xlsx writer with CELL COMMENTS and HIDDEN SHEETS (no openpyxl).
Enough OOXML to be read by openpyxl/SheetJS. Cells: str/int/float. One comment file per sheet
that has comments; a legacy VML drawing carries the comment boxes."""
import zipfile, html, datetime
_BASE=datetime.date(1899,12,30)

def _col(n):
    s=""
    while n>0: n,r=divmod(n-1,26); s=chr(65+r)+s
    return s
def _cell(ref,v):
    if isinstance(v,datetime.date) and not isinstance(v,datetime.datetime):
        return f'<c r="{ref}" s="1"><v>{(v-_BASE).days}</v></c>'
    if isinstance(v,bool): return f'<c r="{ref}" t="inlineStr"><is><t>{"TRUE" if v else "FALSE"}</t></is></c>'
    if isinstance(v,(int,float)): return f'<c r="{ref}"><v>{v}</v></c>'
    s=str(v)
    if s=="": return f'<c r="{ref}"/>'
    return f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{html.escape(s)}</t></is></c>'
def _sheet_xml(rows, has_comments):
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheetData>']
    for ri,row in enumerate(rows,1):
        out.append(f'<row r="{ri}">'+''.join(_cell(f"{_col(ci)}{ri}",v) for ci,v in enumerate(row,1))+'</row>')
    out.append('</sheetData>')
    if has_comments:
        out.append('<legacyDrawing r:id="rIdvml"/>')
    out.append('</worksheet>')
    return ''.join(out)

def _comments_xml(comments):
    # comments: list of (ref, text)
    items=''.join(f'<comment ref="{ref}" authorId="0"><text><r><t xml:space="preserve">{html.escape(t)}</t></r></text></comment>' for ref,t in comments)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<comments xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
      f'<authors><author>Author</author></authors><commentList>{items}</commentList></comments>')
def _vml(comments):
    shapes=""
    for i,(ref,t) in enumerate(comments,1):
        # anchor is cosmetic; use a generic position
        shapes+=(f'<v:shape id="_x0000_s{1000+i}" type="#_x0000_t202" style="position:absolute;width:200pt;height:60pt;visibility:hidden" fillcolor="#ffffe1" o:insetmode="auto">'
                 '<v:fill color2="#ffffe1"/><v:shadow on="t" color="black" obscured="t"/>'
                 '<x:ClientData ObjectType="Note"><x:MoveWithCells/><x:SizeWithCells/><x:AutoFill>False</x:AutoFill></x:ClientData></v:shape>')
    return ('<xml xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:x="urn:schemas-microsoft-com:office:excel">'
            '<o:shapelayout v:ext="edit"><o:idmap v:ext="edit" data="1"/></o:shapelayout>'
            '<v:shapetype id="_x0000_t202" coordsize="21600,21600" o:spt="202" path="m,l,21600r21600,l21600,xe"><v:stroke joinstyle="miter"/><v:path gradientshapeok="t" o:connecttype="rect"/></v:shapetype>'
            +shapes+'</xml>')

def write_xlsx(path, sheets):
    """sheets: list of dicts {name, rows, hidden(bool), comments: [(ref,text)]}"""
    n=len(sheets)
    ct=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Default Extension="vml" ContentType="application/vnd.openxmlformats-officedocument.vmlDrawing"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>']
    for i,s in enumerate(sheets,1):
        ct.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
        if s.get('comments'):
            ct.append(f'<Override PartName="/xl/comments{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.comments+xml"/>')
    ct.append('</Types>')
    rels=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
      '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    wb_sheets=''.join(f'<sheet name="{html.escape(s["name"])}" sheetId="{i}" {"state=\"hidden\" " if s.get("hidden") else ""}r:id="rId{i}"/>' for i,s in enumerate(sheets,1))
    workbook=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
      f'<sheets>{wb_sheets}</sheets></workbook>')
    wbrels=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>','<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i in range(1,n+1): wbrels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>')
    wbrels.append(f'<Relationship Id="rId{n+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>')
    wbrels.append('</Relationships>')
    styles=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
      '<numFmts count="1"><numFmt numFmtId="170" formatCode="dd\\ mmm\\ yyyy"/></numFmts>'
      '<fonts count="1"><font><sz val="11"/><name val="Calibri"/></font></fonts><fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
      '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
      '<cellXfs count="2"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="170" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/></cellXfs></styleSheet>')
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',''.join(ct))
        z.writestr('_rels/.rels',rels)
        z.writestr('xl/workbook.xml',workbook)
        z.writestr('xl/_rels/workbook.xml.rels',''.join(wbrels))
        z.writestr('xl/styles.xml',styles)
        for i,s in enumerate(sheets,1):
            cm=s.get('comments')
            z.writestr(f'xl/worksheets/sheet{i}.xml',_sheet_xml(s['rows'], bool(cm)))
            if cm:
                z.writestr(f'xl/comments{i}.xml',_comments_xml(cm))
                z.writestr(f'xl/drawings/vmlDrawing{i}.vml',_vml(cm))
                z.writestr(f'xl/worksheets/_rels/sheet{i}.xml.rels',
                  '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                  '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                  f'<Relationship Id="rIdvml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/vmlDrawing" Target="../drawings/vmlDrawing{i}.vml"/>'
                  f'<Relationship Id="rIdcmt" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="../comments{i}.xml"/>'
                  '</Relationships>')
