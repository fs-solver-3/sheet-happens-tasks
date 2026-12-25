#!/usr/bin/env python3
"""mirror_score.py — generic scorer for the mirror check (any task, any session).

Usage: python3 mirror_score.py <mirror_score.json> <answer.md>
Prints "<score> failed [line numbers]" (the format platform_sim.sh expects).

<mirror_score.json> lists the rubric lines in rubric order. Each line is one of:
  {"label": "Total revenue", "value": 5805259, "tol": 2}
      -> finds the first number after the label on the same line (table "Label | 1,234" or
         "Label: 1,234"), commas/£/GBP stripped, passes if |x - value| <= tol.
  {"regex": "DSCR:\\s*([\\d.]+)", "equals": "1.21"}
      -> first capture group must equal the string (case-insensitive).
  {"regex": "...", "value": 0.01, "tol": 0}
      -> first capture group parsed as a number, compared with tolerance.
  {"present": "regex"}
      -> passes if the regex matches anywhere (e.g. the reporting date is stated).
  {"near": ["DMR-114", "withdraw|analyser B"], "window": 250, "unless": "not valid|excluded"}
      -> passes if every pattern matches within `window` characters of a match of the FIRST pattern
         (a patient-level trap line: the ID is mentioned together with the right handling), and the
         optional `unless` regex does NOT match inside that same window (wrong handling).
  {"absent": "regex"}
      -> passes if the regex does NOT match anywhere (e.g. a deleted rule was not applied).
A line may combine several kinds; it passes only if all of them pass.
Optional per line: "text" (the rubric wording, for humans).
"""
import sys, re, json


def num(s):
    s = s.replace(",", "").replace("£", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        x = float(s)
    except ValueError:
        return None
    return -x if neg else x


def _near(line, t):
    pats = line["near"]; w = int(line.get("window", 250)); unless = line.get("unless")
    for m in re.finditer(pats[0], t, re.I):
        seg = t[max(0, m.start() - w): m.end() + w]
        if all(re.search(p, seg, re.I) for p in pats[1:]) and not (unless and re.search(unless, seg, re.I)):
            return True
    return False


def check(line, t):
    kinds = [k for k in ("label", "regex", "present", "near", "absent") if k in line]
    if len(kinds) > 1 or kinds[0] in ("present", "near", "absent"):
        ok = True
        if "present" in line: ok &= re.search(line["present"], t, re.I) is not None
        if "near" in line: ok &= _near(line, t)
        if "absent" in line: ok &= re.search(line["absent"], t, re.I) is None
        if "label" in line or "regex" in line:
            ok &= check({k: v for k, v in line.items() if k not in ("present", "near", "absent", "window", "unless")}, t)
        return ok
    if "label" in line:
        m = re.search(re.escape(line["label"]) + r"[^\n|:]*[|:]\s*(?:GBP|£)?\s*(\(?-?[\d,]+(?:\.\d+)?\)?)", t, re.I)
        x = num(m.group(1)) if m else None
        return x is not None and abs(x - float(line["value"])) <= float(line.get("tol", 0))
    m = re.search(line["regex"], t, re.I)
    if not m:
        return False
    g = m.group(1) if m.groups() else m.group(0)
    if "equals" in line:
        return g.strip().lower() == str(line["equals"]).strip().lower()
    x = num(g)
    return x is not None and abs(x - float(line["value"])) <= float(line.get("tol", 0))


def main():
    if len(sys.argv) < 3:
        sys.exit("usage: mirror_score.py <mirror_score.json> <answer.md>")
    spec = json.load(open(sys.argv[1]))
    lines = spec["lines"] if isinstance(spec, dict) else spec
    t = open(sys.argv[2], errors="replace").read()
    ok = [check(l, t) for l in lines]
    fail = [i + 1 for i, o in enumerate(ok) if not o]
    print(f"{sum(ok) / len(ok):.4f}", "failed", fail)


if __name__ == "__main__":
    main()
