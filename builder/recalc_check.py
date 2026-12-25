import sys, os, time, subprocess, uno, zipfile, re, math
from com.sun.star.beans import PropertyValue
path = sys.argv[1]
port = 2202
proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", "-env:UserInstallation=file:///tmp/claude-1000/-home-desktopuser-Work-sheet/720e8c7b-73f0-4ee8-a09b-e571b0e9041f/scratchpad/lo_profile",
                         f"--accept=socket,host=127.0.0.1,port={port};urp;"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
ctx = None
local = uno.getComponentContext()
resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
for _ in range(60):
    try:
        ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"); break
    except Exception: time.sleep(0.5)
smgr = ctx.ServiceManager
desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
p = PropertyValue(); p.Name = "Hidden"; p.Value = True
doc = desktop.loadComponentFromURL("file://" + os.path.abspath(path), "_blank", 0, (p,))
# saved (cached) values straight from the xml
saved = {}
z = zipfile.ZipFile(path)
wbx = z.read("xl/workbook.xml").decode(); rels = z.read("xl/_rels/workbook.xml.rels").decode()
rid = {m.group(1): m.group(2) for m in re.finditer(r'Id="(rId\d+)"[^>]*Target="/?(?:xl/)?([^"]+)"', rels)}
rid.update({m.group(2): m.group(1) for m in re.finditer(r'Target="/?(?:xl/)?([^"]+)"[^>]*Id="(rId\d+)"', rels)})
for name, r in re.findall(r'<sheet [^>]*name="([^"]+)"[^>]*r:id="(rId\d+)"', wbx):
    x = z.read("xl/" + rid[r]).decode()
    for ref, body in re.findall(r'<c r="([A-Z]+\d+)"[^>]*>(<f>.*?</f>.*?)</c>', x, re.S):
        v = re.search(r'<v>(.*?)</v>', body)
        saved[(name, ref)] = v.group(1) if v else None
doc.calculateAll()
bad = []
for (sh, ref), sv in saved.items():
    cell = doc.Sheets.getByName(sh).getCellRangeByName(ref)
    t = cell.getType().value
    nv = cell.getValue(); st = cell.getString()
    if cell.getError(): bad.append((sh, ref, sv, "ERROR " + str(cell.getError()))); continue
    try:
        f = float(sv)
        if not math.isclose(f, nv, rel_tol=1e-12, abs_tol=1e-9): bad.append((sh, ref, sv, nv))
    except (TypeError, ValueError):
        if (sv or "") != st: bad.append((sh, ref, sv, st))
print("formula cells checked:", len(saved), "| mismatches:", len(bad))
for b in bad[:20]: print("  ", b)
doc.close(True); proc.terminate()
