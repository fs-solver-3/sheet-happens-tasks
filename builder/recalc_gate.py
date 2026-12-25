"""recalc_gate.py — local copy of the platform's "recalculation check" (model check pre-step).

The platform recalculates the workbook and fails it if any formula cell does not recalculate to its
SAVED (cached) value, e.g. "' Read me '!C22: saved 100, recalculates to 99". This does the same with
headless LibreOffice: read every formula cell's cached <v> from the raw xlsx XML (plain, shared and
array formulas), recalculate everything, and compare.

Usage: python3 recalc_gate.py <workbook.xlsx> [--port N]
Exit 0 = PASS, 1 = mismatches/errors, 2 = could not run.
"""
import sys, os, time, subprocess, zipfile, re, math, html, tempfile, shutil
import xml.etree.ElementTree as ET

NS = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
      "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships"}
VOLATILE = re.compile(r"\b(TODAY|NOW|RAND|RANDBETWEEN|OFFSET|INDIRECT|CELL|INFO)\s*\(", re.I)


def saved_formula_cells(path):
    """{(sheet, ref): (cached_value_or_None, cell_type, formula_text)} for every cell with an <f>."""
    z = zipfile.ZipFile(path)
    wb = ET.fromstring(z.read("xl/workbook.xml"))
    rels = ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))
    target = {}
    for r in rels:
        t = r.get("Target"); t = t.lstrip("/")
        target[r.get("Id")] = t if t.startswith("xl/") else "xl/" + t
    shared = []
    if "xl/sharedStrings.xml" in z.namelist():
        ss = ET.fromstring(z.read("xl/sharedStrings.xml"))
        for si in ss.findall("m:si", NS):
            shared.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
    out = {}
    for sh in wb.find("m:sheets", NS):
        name = sh.get("name")
        rid = sh.get("{%s}id" % NS["r"])
        x = ET.fromstring(z.read(target[rid]))
        for c in x.iter("{%s}c" % NS["m"]):
            f = c.find("m:f", NS)
            if f is None:
                continue
            v = c.find("m:v", NS)
            val = v.text if v is not None else None
            t = c.get("t", "n")
            if t == "s" and val is not None:
                val = shared[int(val)]
            out[(name, c.get("r"))] = (val, t, f.text or "")
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: recalc_gate.py <workbook.xlsx> [--port N]")
    path = os.path.abspath(sys.argv[1])
    port = int(sys.argv[sys.argv.index("--port") + 1]) if "--port" in sys.argv else 2300 + os.getpid() % 500
    saved = saved_formula_cells(path)
    if not saved:
        print("RECALC: PASS (no formula cells)"); return 0
    try:
        import uno
        from com.sun.star.beans import PropertyValue
    except ImportError:
        print("RECALC: COULD NOT RUN (python uno bridge missing)"); return 2
    prof = tempfile.mkdtemp(prefix="lo_recalc_")
    work = os.path.join(prof, "wb.xlsx"); shutil.copy(path, work)   # never touch the original
    proc = subprocess.Popen(["soffice", "--headless", "--invisible", "--norestore", "--nologo",
                             f"-env:UserInstallation=file://{prof}/profile",
                             f"--accept=socket,host=127.0.0.1,port={port};urp;"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        local = uno.getComponentContext()
        resolver = local.ServiceManager.createInstanceWithContext("com.sun.star.bridge.UnoUrlResolver", local)
        ctx = None
        for _ in range(120):
            try:
                ctx = resolver.resolve(f"uno:socket,host=127.0.0.1,port={port};urp;StarOffice.ComponentContext"); break
            except Exception:
                time.sleep(0.5)
        if ctx is None:
            print("RECALC: COULD NOT RUN (LibreOffice did not start)"); return 2
        desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
        p = PropertyValue(); p.Name = "Hidden"; p.Value = True
        doc = desktop.loadComponentFromURL("file://" + work, "_blank", 0, (p,))
        doc.calculateAll()
        bad, vol = [], []
        for (sh, ref), (sv, t, ftxt) in saved.items():
            cell = doc.Sheets.getByName(sh).getCellRangeByName(ref)
            if VOLATILE.search(ftxt):
                vol.append(f"{sh}!{ref}")
            err = cell.getError()
            if err:
                bad.append((sh, ref, sv, f"error {err}")); continue
            if sv is None:
                bad.append((sh, ref, "(no saved value)", cell.getString() or cell.getValue())); continue
            if t in ("n", ""):
                try:
                    if not math.isclose(float(sv), cell.getValue(), rel_tol=1e-9, abs_tol=1e-9):
                        bad.append((sh, ref, sv, cell.getValue()))
                except ValueError:
                    bad.append((sh, ref, sv, cell.getValue()))
            elif t == "b":
                if (sv in ("1", "TRUE")) != bool(cell.getValue()):
                    bad.append((sh, ref, sv, cell.getValue()))
            elif t == "e":
                bad.append((sh, ref, sv, cell.getString()))
            else:
                if (sv or "") != cell.getString():
                    bad.append((sh, ref, sv, cell.getString()))
        doc.close(True)
    finally:
        proc.terminate()
        try: proc.wait(10)
        except Exception: proc.kill()
        shutil.rmtree(prof, ignore_errors=True)
    print(f"formula cells checked: {len(saved)} | mismatches: {len(bad)}")
    for sh, ref, sv, nv in bad[:50]:
        q = f"'{sh}'" if re.search(r"[^A-Za-z0-9_]", sh) else sh
        print(f"  {q}!{ref}: saved {sv}, recalculates to {nv}")
    if vol:
        print(f"  note: {len(vol)} volatile formula cell(s) (TODAY/NOW/RAND/OFFSET/INDIRECT…) may drift on the platform: {', '.join(vol[:10])}")
    print("RECALC:", "PASS" if not bad else "FAIL — fix the cells or recalculate and re-save the workbook")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main())
