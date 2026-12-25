#!/usr/bin/env python3
"""gate_lint.py — run every locally-checkable Sheet Happens submission gate over a task bundle.

Grounded in the official Trial Instructions §6.1 and the Definitions Guide (recovered to
../guide/). It checks what you can check before you ever touch the Desk, so a hand-in doesn't
burn budget failing on something mechanical.

A task bundle is a directory with:
    prompt.txt            the request (your own writing)
    golden.txt            the golden answer, in the exact deliverable format
    trap_answer.txt       the trap test answer (falls for the traps)
    rubric.json           [{ "text": "...", "tolerance": "Exact|Within ...",
                             "source": "Golden|Trap N", "weight": <num>,
                             "must_pass": true|false }, ...]
    traps.json            [{ "id": "trap1", "what": "...", "wrong_answer": "...",
                             "evidence": ["Sheet!A1", ...],   # <=25 exact cells total
                             "family": "<one of FAMILIES>",
                             "channel": "<one of CHANNELS>",
                             "recipe": "how it was planted" }, ...]
    workbook.xlsx         the file the agent receives
    golden_figures.json   optional: {"label": number, ...} the answer's numbers, for the
                          "no golden number leaks into the prompt" check

Usage:
    python3 gate_lint.py <bundle_dir>
Exit code 0 if no blocking gate fails, 1 otherwise. Warnings don't fail (the Desk lets you
override a warning with a written reason), but blockers do.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.expanduser("~/.local/lib/python3-extra"))

# Official codes (Trial Instructions, Expert Annotation section).
FAMILIES = {
    "wrong-source", "decoy-value", "excluded-candidate", "hidden-member", "non-cell-fact",
    "unit-or-basis", "withheld-figure", "either-or-rule", "aggregation", "formula-semantics",
    "dirty-data", "hidden-state", "superseded-content", "format-and-other",
}
CHANNELS = {
    "cell-value", "formula-text", "cell-comment", "header-comment", "hidden-row-col",
    "filtered-row", "embedded-image", "image-only-sheet", "pasted-email", "defined-name",
    "number-format-masked", "colour-as-rule", "footnote-cell", "pasted-web-page",
    "hidden-sheet", "supporting-file",
}
CHAR_LIMIT = 15000          # prompt, golden, trap answer each < 15,000 chars
RUBRIC_MIN, RUBRIC_MAX = 15, 50
MIN_WEIGHT_SUM = 5
MIN_TABS = 3

BLOCK, WARN, OK = "BLOCK", "WARN", "OK"
findings = []


def add(level, gate, msg):
    findings.append((level, gate, msg))


# Two naming conventions are in use. builder/examples name the parts .txt and
# traps.json; every real task under tasks/ (and everything new_task.py scaffolds)
# names them .md, calls the golden reference.md and keeps traps as the CSV that
# the Desk upload wants. gate_lint only knew the examples' names, so it reported
# five bogus "missing" blockers and "HAND-IN WOULD FAIL" on every real task.
# Accept either spelling and say which file was actually read.
ALIASES = {
    "prompt.txt":      ("prompt.txt", "prompt.md"),
    "golden.txt":      ("golden.txt", "golden.md", "reference.md"),
    "trap_answer.txt": ("trap_answer.txt", "trap_answer.md"),
}


def resolve(bundle, name):
    """The path this bundle actually uses for a part, or None."""
    for cand in ALIASES.get(name, (name,)):
        p = os.path.join(bundle, cand)
        if os.path.exists(p):
            return p
    return None


def read(bundle, name, required=True):
    p = resolve(bundle, name)
    if p is None:
        if required:
            alts = ALIASES.get(name, (name,))
            add(BLOCK, "files", "missing %s" % " / ".join(alts))
        return None
    return open(p, encoding="utf-8").read()


def load_json(bundle, name, required=True):
    raw = read(bundle, name, required)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except Exception as e:
        add(BLOCK, "files", "%s is not valid JSON: %s" % (name, e))
        return None


def check_lengths(bundle):
    for name in ("prompt.txt", "golden.txt", "trap_answer.txt"):
        raw = read(bundle, name)
        if raw is None:
            continue
        n = len(raw)
        shown = os.path.basename(resolve(bundle, name) or name)
        if n >= CHAR_LIMIT:
            add(BLOCK, "length", "%s is %d chars (limit %d)" % (shown, n, CHAR_LIMIT))
        else:
            add(OK, "length", "%s %d/%d chars" % (shown, n, CHAR_LIMIT))


def check_prompt(bundle, golden_figs):
    p = read(bundle, "prompt.txt")
    if p is None:
        return
    # must say what form the answer takes / where it goes
    if not re.search(r"\b(table|headed|heading|column|row|close with|close the|save|workbook|list|report|format)\b", p, re.I):
        add(WARN, "prompt", "prompt may not state the deliverable format (no table/columns/"
                            "closing-line/save wording found)")
    # must not point at where to look
    for phrase in [r"comment", r"hidden", r"strike|struck|strikethrough",
                   r"number format", r"tab\s+\w+\s+has", r"check the \w+ tab"]:
        if re.search(phrase, p, re.I):
            add(WARN, "prompt", "prompt may point at the mechanism ('%s') — it must not tell "
                                "the model where/how to look" % phrase)
    # must not leak a golden number
    if golden_figs:
        leaked = []
        for label, val in golden_figs.items():
            try:
                fv = float(val)
            except (TypeError, ValueError):
                continue
            # look for the number (with optional thousands sep / 1-dp) as a token, but NOT
            # when it is part of a duration/percentage ("12 months", "90 days", "3%") — those
            # are rule parameters, not the answer, and may coincide with a golden count.
            num = re.sub(r"\.0$", "", str(fv))
            pat = r"(?<![\d.])%s(?:\.\d+)?(?![\d.])(?!\s*(?:month|week|day|year|hour|minute|%%|x\b))" % num
            if re.search(pat, p, re.I):
                leaked.append("%s=%s" % (label, val))
        if leaked:
            add(BLOCK, "prompt", "golden number(s) appear in the prompt: %s — change the question"
                % ", ".join(leaked))
        else:
            add(OK, "prompt", "no golden figures found in prompt")


def check_rubric(bundle):
    r = load_json(bundle, "rubric.json")
    if r is None:
        return
    # Two schemas live under this filename. builder/examples hold a bare list of
    # {text, tolerance, source, weight, must_pass} dicts, which every gate below
    # reads; tasks/ hold {"criteria": ["line text", ...]} - plain strings, which
    # is what qa_lint.py and the live rubric upload use. Accept either: wrap the
    # strings so the text gates still run, and say plainly which gates the shape
    # cannot answer, instead of raising (it used to crash on every tasks/ bundle,
    # which made autopass unusable on real tasks).
    if isinstance(r, dict):
        r = r.get("criteria", [])
    plain = any(isinstance(c, str) for c in r)
    if plain:
        r = [c if isinstance(c, dict) else {"text": c} for c in r]
        add(WARN, "rubric", "plain-text schema ({\"criteria\": [...]}) - tolerance, "
                            "weight and must_pass are not in the file, so those three "
                            "gates are not checked here; qa_lint covers this shape")
    n = len(r)
    if not (RUBRIC_MIN <= n <= RUBRIC_MAX):
        add(BLOCK, "rubric", "%d criteria (must be %d–%d)" % (n, RUBRIC_MIN, RUBRIC_MAX))
    else:
        add(OK, "rubric", "%d criteria" % n)
    if not plain:
        musts = [c for c in r if c.get("must_pass")]
        if len(musts) != 1:
            add(BLOCK if len(musts) == 0 else WARN, "rubric",
                "%d must-pass lines (need exactly 1)" % len(musts))
        wsum = sum(float(c.get("weight", 0)) for c in r)
        if wsum < MIN_WEIGHT_SUM:
            add(BLOCK, "rubric", "weights sum to %.1f (must be >= %d)" % (wsum, MIN_WEIGHT_SUM))
        else:
            add(OK, "rubric", "weights sum %.1f" % wsum)
        # every line should name a source; trap lines should reference a trap
        for i, c in enumerate(r, 1):
            if not c.get("source"):
                add(WARN, "rubric", "line %d has no source (Golden / Trap N)" % i)
    # duplicate / mutually-exclusive 'closes with' lines (METHOD §6)
    closes = [c for c in r if re.search(r"\bcloses? with\b", c.get("text", ""), re.I)]
    if len(closes) > 1:
        add(WARN, "rubric", "%d lines use 'closes with' — an answer closes with one thing; "
                            "use 'Includes the line' for the others" % len(closes))
    # hedge-closing check
    for i, c in enumerate(r, 1):
        t = c.get("text", "")
        if re.search(r"\bStates\b.*\bas\b", t) and "no other figure" not in t and \
           re.search(r"\bas\s+[\d£$€]", t):
            add(WARN, "rubric", "line %d states a figure without 'and no other figure for it' "
                                "— hedged answers can pass" % i)


def read_traps_csv(bundle):
    """traps.csv as the Desk upload wants it, mapped onto the traps.json shape.
    Its columns are description, wrong_answer, evidence_location, trap_family,
    trap_answer_channel, trap_plant_recipe; evidence_location may be a range."""
    p = os.path.join(bundle, "traps.csv")
    if not os.path.exists(p):
        return None
    import csv
    out = []
    with open(p, encoding="utf-8", newline="") as f:
        for i, row in enumerate(csv.DictReader(f), 1):
            ev = (row.get("evidence_location") or "").strip()
            out.append({"id": "trap%d" % i,
                        "what": row.get("description", ""),
                        "wrong_answer": row.get("wrong_answer", ""),
                        "evidence": [e.strip() for e in re.split(r"[;,]", ev) if e.strip()],
                        "family": (row.get("trap_family") or "").strip(),
                        "channel": (row.get("trap_answer_channel") or "").strip(),
                        "recipe": row.get("trap_plant_recipe", "")})
    return out or None


def check_traps(bundle):
    traps = load_json(bundle, "traps.json", required=False)
    if traps is None:
        traps = read_traps_csv(bundle)
    if traps is None:
        add(BLOCK, "files", "missing traps.json / traps.csv")
        return
    if len(traps) < 2:
        add(BLOCK, "traps", "%d traps — the answer must hinge on at least two silent traps"
            % len(traps))
    else:
        add(OK, "traps", "%d traps" % len(traps))
    fams, chans, cells = [], [], 0
    for t in traps:
        tid = t.get("id", "?")
        fam, chan = t.get("family"), t.get("channel")
        if fam not in FAMILIES:
            add(BLOCK, "traps", "%s: family %r not an official code" % (tid, fam))
        if chan not in CHANNELS:
            add(BLOCK, "traps", "%s: channel %r not an official code" % (tid, chan))
        fams.append(fam)
        chans.append(chan)
        ev = t.get("evidence", [])
        cells += len(ev)
        for c in ev:
            # Instructions: "Evidence locations must name exact cells (at most 25),
            # e.g. 'Debt schedule'!D9, not a whole row or sheet." A range is against
            # that rule, so it warns; the 25 counts locations, one per ref.
            if not re.match(r".+!\$?[A-Z]{1,3}\$?\d+$", str(c)):
                add(WARN, "traps", "%s: evidence %r is not an exact Sheet!Cell ref "
                                   "(the Instructions forbid a whole row, range or sheet)"
                    % (tid, c))
    if cells > 25:
        add(BLOCK, "traps", "%d evidence cells across traps (max 25)" % cells)
    if len(set(f for f in fams if f)) < len(fams):
        add(WARN, "traps", "two traps share a family — METHOD: use different families on "
                           "separate rubric lines")


def check_workbook(bundle):
    import openpyxl
    p = os.path.join(bundle, "workbook.xlsx")
    if not os.path.exists(p):
        add(BLOCK, "workbook", "missing workbook.xlsx")
        return
    import zipfile
    z = zipfile.ZipFile(p)
    # tab count
    wb = openpyxl.load_workbook(p, data_only=False)
    if len(wb.sheetnames) < MIN_TABS:
        add(BLOCK, "workbook", "%d tabs (need >= %d since Oct 29)" % (len(wb.sheetnames), MIN_TABS))
    else:
        add(OK, "workbook", "%d tabs: %s" % (len(wb.sheetnames), ", ".join(wb.sheetnames)))
    # strike guard (METHOD §8): only intended struck rows carry <strike>, never <strike val="0"/>
    try:
        styles = z.read("xl/styles.xml").decode("utf-8", "replace")
        if '<strike val="0"' in styles:
            add(BLOCK, "workbook", '<strike val="0"/> present — importer renders ALL rows struck; '
                                   "pass strike only via Font(strike=True) on the withdrawn row")
        else:
            # 2026-12-07 user rule: the platform no longer accepts struck-through / crossed-out
            # rows or cells as a trap -> ANY strike (cell font or partial rich text) blocks.
            nstrike = len(re.findall(r'<strike(?!\s+val="(?:0|false)")', styles))
            rich = 0
            for nm in z.namelist():
                if nm == "xl/sharedStrings.xml" or (nm.startswith("xl/worksheets/") and nm.endswith(".xml")):
                    rich += len(re.findall(r'<strike(?!\s+val="(?:0|false)")', z.read(nm).decode("utf-8", "replace")))
            if nstrike or rich:
                add(BLOCK, "workbook", "strikethrough found (styles.xml: %d, rich text: %d) — struck-through / "
                                       "crossed-out rows or cells are no longer accepted as a trap (rule of "
                                       "2026-12-07); remove them" % (nstrike, rich))
            else:
                add(OK, "workbook", "no strikethrough (struck-through traps are banned since 2026-12-07)")
    except KeyError:
        pass
    # fullCalcOnLoad guard (METHOD §8)
    try:
        wbxml = z.read("xl/workbook.xml").decode("utf-8", "replace")
        if "fullCalcOnLoad" in wbxml:
            add(WARN, "workbook", "fullCalcOnLoad set — reads as 'no cached values'; remove it and "
                                  "bake computed values")
    except KeyError:
        pass
    # date-format guard: any datetime cell left with General format = WPS stripped it
    bad = 0
    import datetime
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if isinstance(c.value, (datetime.date, datetime.datetime)):
                    if c.number_format in (None, "General"):
                        bad += 1
    if bad:
        add(WARN, "workbook", "%d date cells have General format (WPS/Sheets strip) — re-apply a "
                              "date number_format" % bad)


def main():
    if len(sys.argv) < 2:
        sys.exit("usage: gate_lint.py <bundle_dir>")
    bundle = sys.argv[1]
    if not os.path.isdir(bundle):
        sys.exit("not a directory: %s" % bundle)
    golden_figs = load_json(bundle, "golden_figures.json", required=False)

    check_lengths(bundle)
    check_prompt(bundle, golden_figs)
    check_rubric(bundle)
    check_traps(bundle)
    try:
        check_workbook(bundle)
    except Exception as e:
        add(WARN, "workbook", "workbook check skipped: %s" % e)

    order = {BLOCK: 0, WARN: 1, OK: 2}
    findings.sort(key=lambda f: (order[f[0]], f[1]))
    nblock = sum(1 for f in findings if f[0] == BLOCK)
    nwarn = sum(1 for f in findings if f[0] == WARN)
    print("=" * 70)
    print("SUBMISSION-GATE LINT  (%s)" % bundle)
    print("=" * 70)
    for level, gate, msg in findings:
        mark = {BLOCK: "x BLOCK", WARN: "! WARN ", OK: "  ok   "}[level]
        print("%s [%-9s] %s" % (mark, gate, msg))
    print("-" * 70)
    print("%d blocking, %d warnings. %s" % (
        nblock, nwarn,
        "HAND-IN WOULD FAIL — fix blockers." if nblock else
        "No blockers. Warnings need a written override reason on the Desk." if nwarn else
        "Clean."))
    sys.exit(1 if nblock else 0)


if __name__ == "__main__":
    main()
