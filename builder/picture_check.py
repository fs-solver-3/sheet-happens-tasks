#!/usr/bin/env python3
"""picture_check.py — harness check for picture (embedded-image / image-only-sheet) traps. Any task, any session.

Usage: python3 picture_check.py <task-dir> [--out <dir>]
  <task-dir> holds workbook.xlsx and traps.csv (columns evidence_location, trap_answer_channel).
Checks, per picture in the RAW xlsx (openpyxl drops images without PIL, so this reads the zip):
  1. PLACED   — every picture trap's evidence sheet really carries a picture (drawing -> image relation).
  2. OPENS    — each image decodes with Pillow; reports pixel size and file size.
  3. READABLE — warns if the image is small (shorter side < 500 px) or the anchor box is shrunk below ~70%
                of the image's native size (text gets hard to read for a model and a reviewer).
  4. NO POINTER — warns if any cell, comment or sheet name points at the picture ("see picture/image/
                attached/scan/screenshot/letter below") — a pointer makes the trap easy.
  5. CONTENT  — saves every image to --out (default: <system temp>/picture_check/<task>) so the builder
                VIEWS it and confirms the decisive figures match the golden (no OCR on this box).
Exit 0 = no blockers (warnings may print), 1 = blocker (picture trap with no picture, or image fails to open).
"""
import sys, os, re, csv, zipfile, io, posixpath
import xml.etree.ElementTree as ET
sys.path.append("/home/desktopuser/.local/lib/python3-extra")

M = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PR = "http://schemas.openxmlformats.org/package/2006/relationships"
XDR = "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
POINTER = re.compile(r"\b(see|refer to|per)\b[^.\n]{0,40}\b(picture|image|scan|screenshot|attached|letter|notice) ?(below|beside|right|on this tab|attached)?|\bpicture\b|\bscreenshot\b|\bscanned\b", re.I)


def rels(z, part):
    d, b = posixpath.split(part)
    rp = posixpath.join(d, "_rels", b + ".rels")
    if rp not in z.namelist():
        return {}
    out = {}
    for r in ET.fromstring(z.read(rp)):
        t = r.get("Target")
        out[r.get("Id")] = (r.get("Type", ""), posixpath.normpath(posixpath.join(d, t)) if not t.startswith("/") else t.lstrip("/"))
    return out


def sheets(z):
    wb = ET.fromstring(z.read("xl/workbook.xml")); wr = rels(z, "xl/workbook.xml"); out = []
    for s in wb.find(f"{{{M}}}sheets"):
        out.append((s.get("name"), wr[s.get(f"{{{R}}}id")][1], s.get("state", "visible")))
    return out


def pictures(z):
    """[(sheet, media_part, anchor_cell, ext_px(w,h) or None)]"""
    out = []
    for name, part, _ in sheets(z):
        for _, (typ, tgt) in rels(z, part).items():
            if not typ.endswith("/drawing") or tgt not in z.namelist():
                continue
            dr = ET.fromstring(z.read(tgt)); drels = rels(z, tgt)
            for anc in list(dr):
                fr = anc.find(f"{{{XDR}}}from")
                cell = None
                if fr is not None:
                    c = int(fr.find(f"{{{XDR}}}col").text); r = int(fr.find(f"{{{XDR}}}row").text)
                    col = ""; n = c + 1
                    while n: n, k = divmod(n - 1, 26); col = chr(65 + k) + col
                    cell = f"{col}{r + 1}"
                ext = anc.find(f"{{{XDR}}}ext")
                px = (int(ext.get("cx")) / 9525, int(ext.get("cy")) / 9525) if ext is not None else None
                for blip in anc.iter(f"{{{A}}}blip"):
                    rid = blip.get(f"{{{R}}}embed")
                    if rid in drels:
                        out.append((name, drels[rid][1], cell, px))
    return out


def texts(z):
    """[(where, text)] for every cell string, comment and sheet name."""
    out = []
    sst = []
    if "xl/sharedStrings.xml" in z.namelist():
        for si in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(f"{{{M}}}si"):
            sst.append("".join(t.text or "" for t in si.iter(f"{{{M}}}t")))
    for name, part, _ in sheets(z):
        out.append((f"sheet name '{name}'", name))
        x = ET.fromstring(z.read(part))
        for c in x.iter(f"{{{M}}}c"):
            t = c.get("t"); v = c.find(f"{{{M}}}v")
            if t == "s" and v is not None: out.append((f"{name}!{c.get('r')}", sst[int(v.text)]))
            elif t == "inlineStr": out.append((f"{name}!{c.get('r')}", "".join(e.text or "" for e in c.iter(f"{{{M}}}t"))))
        for _, (typ, tgt) in rels(z, part).items():
            if typ.endswith("/comments") and tgt in z.namelist():
                for cm in ET.fromstring(z.read(tgt)).iter(f"{{{M}}}comment"):
                    out.append((f"{name}!{cm.get('ref')} comment", "".join(e.text or "" for e in cm.iter(f"{{{M}}}t"))))
    return out


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    task = os.path.abspath(sys.argv[1]); wbp = os.path.join(task, "workbook.xlsx")
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(__import__("tempfile").gettempdir(), "picture_check", os.path.basename(task))
    z = zipfile.ZipFile(wbp)
    pics = pictures(z)
    block, warn, ok = [], [], []
    # 1. placed
    traps = []
    tp = os.path.join(task, "traps.csv")
    if os.path.exists(tp):
        traps = [t for t in csv.DictReader(open(tp)) if (t.get("trap_answer_channel") or "").strip() in ("embedded-image", "image-only-sheet")]
    pic_sheets = {p[0] for p in pics}
    for t in traps:
        # evidence may list several refs ("Sheet!A1, Sheet!I2"); placed if any ref's sheet holds a picture
        shs = [r.rpartition("!")[0].strip().strip("'") for r in (t.get("evidence_location") or "").split(",") if "!" in r]
        sh = next((s for s in shs if s in pic_sheets), shs[0] if shs else "")
        (ok if sh in pic_sheets else block).append(f"[placed] picture trap evidence '{t['evidence_location']}': " + ("picture present on that sheet" if sh in pic_sheets else "NO picture on that sheet"))
    if not pics:
        print("PICTURES: none in workbook" + (" — BLOCK: a picture trap has no picture" if traps else ""))
        return 1 if traps else 0
    # 2-3. opens / readable
    try:
        from PIL import Image
    except ImportError:
        Image = None; warn.append("[opens] Pillow not importable — install it (see qa-local-lint memory)")
    os.makedirs(out, exist_ok=True)
    for sh, media, cell, px in pics:
        data = z.read(media); dest = os.path.join(out, f"{sh.replace(' ', '_')}_{posixpath.basename(media)}")
        open(dest, "wb").write(data)
        line = f"{sh}!{cell} <- {media} ({len(data)//1024} KB)"
        if Image:
            try:
                im = Image.open(io.BytesIO(data)); im.load(); w, h = im.size
                line += f", {w}x{h}px"
                if min(w, h) < 500: warn.append(f"[readable] {sh}!{cell}: image only {w}x{h}px — small text may be unreadable")
                if px and (px[0] < 0.7 * w or px[1] < 0.7 * h):
                    warn.append(f"[readable] {sh}!{cell}: shown at {px[0]:.0f}x{px[1]:.0f}px, below 70% of native {w}x{h} — shrunk on the sheet")
            except Exception as e:
                block.append(f"[opens] {sh}!{cell}: image does not decode ({e})")
        ok.append(f"[opens] {line} -> saved {dest}")
    # 4. pointer
    for where, txt in texts(z):
        if txt and POINTER.search(txt):
            warn.append(f"[pointer] {where}: \"{txt[:90]}\" may point solvers at the picture")
    print(f"=== picture_check: {task} ===")
    for b in block: print("  X", b)
    for w in warn: print("  !", w)
    for o in ok: print("  ok", o)
    print(f"  NEXT [content]: VIEW the saved image(s) in {out} and confirm the decisive figures match the golden.")
    print("PICTURES:", "FAIL" if block else ("PASS (with warnings)" if warn else "PASS"))
    return 1 if block else 0


if __name__ == "__main__":
    sys.exit(main())
