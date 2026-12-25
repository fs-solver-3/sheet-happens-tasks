"""writer3: pure-python xlsx writer with COMMENTS, HIDDEN sheets, FORMULAS and CUSTOM NUMBER FORMATS.
Adds to writer2 the two levers Frontier tasks use (a formula's text; a unit shown only by number format).

A cell value may be:
  - a scalar (int/float/str/bool)            -> plain cell
  - {"f": "SUM(D20:F20)", "v": 45.0}         -> FORMULA cell (v = cached displayed value)
  - {"v": 40.0, "fmt": '"£"#,##0.0,,"m"'}    -> value shown with a CUSTOM number format
  - {"f": ..., "v": ..., "fmt": ...}         -> formula + custom format
sheets: list of {name, rows, hidden(bool), comments:[(ref,text)]}; rows is a list of row lists.
"""
import zipfile, html

# shared-strings table (as Excel saves files): every text cell is t="s" pointing into xl/sharedStrings.xml;
# rich-text runs (e.g. a struck-through clause inside a live sentence) live there too, not in the sheet XML.
_SST = []; _SST_IX = {}
def _si(inner):
    if inner not in _SST_IX:
        _SST_IX[inner] = len(_SST); _SST.append(inner)
    return _SST_IX[inner]
def _plain(t): return _si(f'<t xml:space="preserve">{html.escape(t)}</t>')

def _col(n):
    s=""
    while n>0:
        n,r=divmod(n-1,26); s=chr(65+r)+s
    return s

def _cell(ref, v, fmt_index):
    """fmt_index: dict code->xf index (built in pass 1)."""
    if isinstance(v, dict):
        s_attr=""
        if v.get("fmt") is not None:
            s_attr=f' s="{fmt_index[v["fmt"]]}"'
        if v.get("strike"):
            s_attr=f' s="{fmt_index["__strike__"]}"'
        if v.get("runs") is not None:   # rich text: list of (text, struck) runs inside one cell
            rr=''.join(('<r><rPr><strike/></rPr>' if st else '<r>')
                       + f'<t xml:space="preserve">{html.escape(t)}</t></r>' for t,st in v["runs"])
            return f'<c r="{ref}"{s_attr} t="s"><v>{_si(rr)}</v></c>'
        inner=""
        if v.get("f") is not None:
            inner+=f'<f>{html.escape(str(v["f"]))}</f>'
        val=v.get("v")
        if val is not None:
            if isinstance(val,(int,float)) and not isinstance(val,bool):
                inner+=f'<v>{val}</v>'
            else:
                return f'<c r="{ref}"{s_attr} t="s"><v>{_plain(str(val))}</v></c>'
        return f'<c r="{ref}"{s_attr}>{inner}</c>'
    if isinstance(v,bool): return f'<c r="{ref}" t="b"><v>{1 if v else 0}</v></c>'
    if isinstance(v,(int,float)): return f'<c r="{ref}"><v>{v}</v></c>'
    s=str(v)
    if s=="": return f'<c r="{ref}"/>'
    return f'<c r="{ref}" t="s"><v>{_plain(s)}</v></c>'

def _sheet_xml(rows, has_comments, fmt_index, has_drawing=False, widths=None):
    cols=''
    if widths:
        cols='<cols>'+''.join(f'<col min="{i}" max="{i}" width="{w}" customWidth="1"/>' for i,w in sorted(widths.items()))+'</cols>'
    out=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'+cols+'<sheetData>']
    for ri,row in enumerate(rows,1):
        out.append(f'<row r="{ri}">'+''.join(_cell(f"{_col(ci)}{ri}",v,fmt_index) for ci,v in enumerate(row,1))+'</row>')
    out.append('</sheetData>')
    if has_drawing:
        out.append('<drawing r:id="rIddr"/>')
    if has_comments:
        out.append('<legacyDrawing r:id="rIdvml"/>')
    out.append('</worksheet>')
    return ''.join(out)

def _comments_xml(comments):
    items=''.join(f'<comment ref="{ref}" authorId="0"><text><r><t xml:space="preserve">{html.escape(t)}</t></r></text></comment>' for ref,t in comments)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<comments xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
      f'<authors><author>Author</author></authors><commentList>{items}</commentList></comments>')

def _vml(comments):
    shapes=""
    for i,(ref,t) in enumerate(comments,1):
        shapes+=(f'<v:shape id="_x0000_s{1000+i}" type="#_x0000_t202" style="position:absolute;width:200pt;height:60pt;visibility:hidden" fillcolor="#ffffe1" o:insetmode="auto">'
                 '<v:fill color2="#ffffe1"/><v:shadow on="t" color="black" obscured="t"/>'
                 '<x:ClientData ObjectType="Note"><x:MoveWithCells/><x:SizeWithCells/><x:AutoFill>False</x:AutoFill></x:ClientData></v:shape>')
    return ('<xml xmlns:v="urn:schemas-microsoft-com:vml" xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:x="urn:schemas-microsoft-com:office:excel">'
            '<o:shapelayout v:ext="edit"><o:idmap v:ext="edit" data="1"/></o:shapelayout>'
            '<v:shapetype id="_x0000_t202" coordsize="21600,21600" o:spt="202" path="m,l,21600r21600,l21600,xe"><v:stroke joinstyle="miter"/><v:path gradientshapeok="t" o:connecttype="rect"/></v:shapetype>'
            +shapes+'</xml>')

def _drawing_xml(im):
    c,r,cx,cy=im['col'],im['row'],im['cx'],im['cy']
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<xdr:wsDr xmlns:xdr="http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
      f'<xdr:oneCellAnchor><xdr:from><xdr:col>{c}</xdr:col><xdr:colOff>0</xdr:colOff><xdr:row>{r}</xdr:row><xdr:rowOff>0</xdr:rowOff></xdr:from>'
      f'<xdr:ext cx="{cx}" cy="{cy}"/><xdr:pic><xdr:nvPicPr><xdr:cNvPr id="2" name="Picture 1"/><xdr:cNvPicPr><a:picLocks noChangeAspect="1"/></xdr:cNvPicPr></xdr:nvPicPr>'
      '<xdr:blipFill><a:blip r:embed="rIdimg"/><a:stretch><a:fillRect/></a:stretch></xdr:blipFill>'
      f'<xdr:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></xdr:spPr></xdr:pic><xdr:clientData/></xdr:oneCellAnchor></xdr:wsDr>')

def write_xlsx(path, sheets):
    n=len(sheets)
    _SST.clear(); _SST_IX.clear()
    # ---- pass 1: collect custom number-format codes ----
    codes=[]
    for s in sheets:
        for row in s['rows']:
            for v in row:
                if isinstance(v,dict) and v.get("fmt") is not None and v["fmt"] not in codes:
                    codes.append(v["fmt"])
    # numFmtId 170 = date (built-in to this writer); customs start at 171
    fmt_numid={code:171+i for i,code in enumerate(codes)}
    # cellXfs: 0 default, 1 date(170), then one per custom code
    fmt_index={code:2+i for i,code in enumerate(codes)}   # xf index used via s=""
    fmt_index["__strike__"]=2+len(codes)   # whole-cell strikethrough text (font 1)
    numfmts_xml=''.join(f'<numFmt numFmtId="{fmt_numid[c]}" formatCode="{html.escape(c)}"/>' for c in codes)
    cellxfs=['<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>',
             '<xf numFmtId="170" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>']
    for c in codes:
        cellxfs.append(f'<xf numFmtId="{fmt_numid[c]}" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>')
    cellxfs.append('<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>')
    styles=('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
      f'<numFmts count="{1+len(codes)}"><numFmt numFmtId="170" formatCode="dd\\ mmm\\ yyyy"/>{numfmts_xml}</numFmts>'
      '<fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><strike/><sz val="11"/><name val="Calibri"/></font></fonts><fills count="1"><fill><patternFill patternType="none"/></fill></fills>'
      '<borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
      f'<cellXfs count="{len(cellxfs)}">{"".join(cellxfs)}</cellXfs></styleSheet>')

    ct=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">',
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>',
        '<Default Extension="xml" ContentType="application/xml"/>',
        '<Default Extension="vml" ContentType="application/vnd.openxmlformats-officedocument.vmlDrawing"/>',
        '<Default Extension="png" ContentType="image/png"/>',
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>',
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>',
        '<Override PartName="/xl/sharedStrings.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sharedStrings+xml"/>']
    for i,s in enumerate(sheets,1):
        ct.append(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>')
        if s.get('image'):
            ct.append(f'<Override PartName="/xl/drawings/drawing{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.drawing+xml"/>')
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
    wbrels.append(f'<Relationship Id="rId{n+2}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/sharedStrings" Target="sharedStrings.xml"/>')
    wbrels.append('</Relationships>')
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml',''.join(ct))
        z.writestr('_rels/.rels',rels)
        z.writestr('xl/workbook.xml',workbook)
        z.writestr('xl/_rels/workbook.xml.rels',''.join(wbrels))
        z.writestr('xl/styles.xml',styles)
        for i,s in enumerate(sheets,1):
            cm=s.get('comments')
            im=s.get('image')
            z.writestr(f'xl/worksheets/sheet{i}.xml',_sheet_xml(s['rows'], bool(cm), fmt_index, bool(im), s.get('widths')))
            rl=[]
            if cm:
                z.writestr(f'xl/comments{i}.xml',_comments_xml(cm))
                z.writestr(f'xl/drawings/vmlDrawing{i}.vml',_vml(cm))
                rl.append(f'<Relationship Id="rIdvml" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/vmlDrawing" Target="../drawings/vmlDrawing{i}.vml"/>')
                rl.append(f'<Relationship Id="rIdcmt" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" Target="../comments{i}.xml"/>')
            if im:
                z.writestr(f'xl/media/image{i}.png', open(im['png'],'rb').read())
                z.writestr(f'xl/drawings/drawing{i}.xml', _drawing_xml(im))
                z.writestr(f'xl/drawings/_rels/drawing{i}.xml.rels',
                  '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                  f'<Relationship Id="rIdimg" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/image{i}.png"/></Relationships>')
                rl.append(f'<Relationship Id="rIddr" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/drawing" Target="../drawings/drawing{i}.xml"/>')
            if rl:
                z.writestr(f'xl/worksheets/_rels/sheet{i}.xml.rels',
                  '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(rl)+'</Relationships>')
        z.writestr('xl/sharedStrings.xml', '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   f'<sst xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" count="{len(_SST)}" uniqueCount="{len(_SST)}">'
                   + ''.join(f'<si>{x}</si>' for x in _SST) + '</sst>')
