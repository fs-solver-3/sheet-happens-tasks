#!/usr/bin/env python3
"""Local emulation of the Sheet Happens Desk "Check everything" QA, run BEFORE uploading.
Goal: if a task passes this lint, it should pass the platform's blocking checks (esp. rubric_check).

Usage: python3 qa_lint.py <task-dir>
  <task-dir> holds: reference.md (golden), rubric.json, prompt.md, traps.csv
Exit 0 and prints PASS if no blocking issues; prints FAIL with findings otherwise.
"""
import sys, os, json, csv, re, zipfile

def norm(s): return re.sub(r'\s+',' ',(s or '')).strip().lower()

def xlsx_decimal_cells(task):
    """Decimal cell VALUES shown in workbook.xlsx (money leaks are always decimals). The platform reads the
    DISPLAYED value regardless of cell type, and this writer stores numbers as inlineStr text ("1020.24") as
    well as numeric <v>, so scan both <v>…</v> and <t>…</t> content plus sharedStrings. Returns a set of
    round-2 floats, or None if the workbook is absent/unreadable. Only 2-decimal tokens are kept (money)."""
    p=os.path.join(task,'workbook.xlsx')
    if not os.path.exists(p): return None
    vals=set()
    DEC=re.compile(r'\d[\d,]*\.\d\d(?!\d)')
    try:
        with zipfile.ZipFile(p) as z:
            for name in z.namelist():
                if re.match(r'xl/(worksheets/sheet\d+|sharedStrings)\.xml$', name):
                    data=z.read(name).decode('utf-8','ignore')
                    for seg in re.findall(r'<v>([^<]+)</v>|<t[^>]*>([^<]+)</t>', data):
                        text=seg[0] or seg[1]
                        for m in DEC.findall(text):
                            try: vals.add(round(float(m.replace(',','')),2))
                            except ValueError: pass
    except Exception:
        return None
    return vals

def load(task):
    d={}
    for f in ['reference.md','prompt.md']:
        p=os.path.join(task,f); d[f]=open(p).read() if os.path.exists(p) else ''
    for f in ['trap_answer.md','trap-answer.md']:
        p=os.path.join(task,f)
        if os.path.exists(p): d['trap_answer']=open(p).read()
    d.setdefault('trap_answer','')
    rp=os.path.join(task,'rubric.json')
    # Two rubric schemas are in use under the same filename: tasks/ hold
    # {"criteria":[ "line text", ... ]} (plain strings, what the rest of this file
    # expects) and builder/examples hold a bare list of {text,tolerance,source,...}
    # dicts, which is what gate_lint reads. Accept either and flatten to text, so a
    # bundle written for one tool is a finding here and not a traceback.
    _r=json.load(open(rp)) if os.path.exists(rp) else []
    _c=_r.get('criteria',[]) if isinstance(_r,dict) else _r
    d['rubric']=[x.get('text','') if isinstance(x,dict) else x for x in _c]
    # rubric_spec.json (if present) carries each criterion's type: answer|trap — authoritative split
    sp=os.path.join(task,'rubric_spec.json')
    d['rubric_types']=[x.get('type') for x in json.load(open(sp))] if os.path.exists(sp) else []
    tp=os.path.join(task,'traps.csv')
    d['traps']=list(csv.DictReader(open(tp))) if os.path.exists(tp) else []
    return d

# tokens that a criterion asserts and the golden must contain
def key_tokens(crit):
    toks=set()
    for m in re.findall(r'DMR-\d+', crit): toks.add(m)                      # patient ids
    for m in re.findall(r'\d+\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}', crit): toks.add(m)  # dates
    for m in re.findall(r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\b\d+\b', crit):   # numbers incl. thousands commas ("1,830.00" is ONE token; split, it false-passed the trap-test floor)
        if re.match(r'^(19|20)\d{2}$', m): continue
        toks.add(m)
    return toks

def check(task):
    d=load(task); findings=[]; blocking=[]
    gold=norm(d['reference.md']); prompt=d['prompt.md']; pl=norm(prompt)

    # 0) rubric_count: the platform requires 15 to 50 yes/no criteria (stated on the Rubric part).
    n=len(d['rubric'])
    if n and (n<15 or n>50):
        blocking.append(f"[rubric_count] rubric has {n} criteria; the platform requires 15 to 50. "
                        f"{'Add' if n<15 else 'Remove'} criteria to land in range.")

    # 0b) criterion_precision (platform BLOCK): a criterion that checks a NUMBER must say how close is
    #     close enough — a tolerance ("within 0.5%"), a rounding ("to one decimal place"/"to the penny"),
    #     or the value written to its exact decimals. A bare integer percent like "10%" (vs "10.0%") or a
    #     bare measured integer with no decimals/tolerance trips it. (A value already written with a
    #     decimal point, e.g. 675.80 or 88.6, counts as exact-decimals and passes.)
    PRECISE=re.compile(r'within|rounded|to the penny|decimal place|nearest|±|\+/-|\d+\.\d', re.I)
    for i,c in enumerate(d['rubric'],1):
        cl=norm(c)
        bare_pct = re.search(r'\b\d+\s*(%|percent)\b', c) and not re.search(r'\d+\.\d+\s*(%|percent)', c)
        if bare_pct and not PRECISE.search(c):
            blocking.append(f"[criterion_precision] criterion {i} checks a bare percentage with no precision "
                            f"cue; write it to exact decimals (e.g. 10.0%) or anchor an exact-decimal value / "
                            f"tolerance: \"{c[:70]}\"")

    # 1) rubric_check: golden must explicitly contain every criterion's key tokens
    for i,c in enumerate(d['rubric'],1):
        miss=[t for t in key_tokens(c) if norm(t) not in gold]
        if miss:
            blocking.append(f"[rubric_check] golden answer does not state criterion {i} tokens {miss}: \"{c[:70]}\"")

    # 2) criterion_compound: two facts / lists / two numbers / 'and also'
    for i,c in enumerate(d['rubric'],1):
        nums=[n for n in re.findall(r'\d+\.\d+|\b\d+\b', c) if not re.match(r'^(19|20)\d{2}$',n) and not re.search(rf'\d+ \w+ {n}',c)]
        # "X instead of Y" / "rather than Y" / "not the ... Y" with two distinct numeric values = compound
        two_val_contrast = re.search(r'\b(instead of|rather than|not the|as opposed to)\b', norm(c)) and len(set(re.findall(r'\d+\.\d+|\b\d+\b', c)))>=2
        # a relative/consequence clause asserts a SECOND checkable fact
        rel_clause = re.search(r',\s*(which|so that|which is|and it is|so it is)\b', norm(c))
        # a parenthetical that is itself a LIST (>=2 commas, or 'and' + a comma) bundles several facts
        parens = re.findall(r'\(([^)]*)\)', c)
        list_in_paren = any(p.count(',')>=2 or (' and ' in p and ',' in p) for p in parens)
        if ' and also ' in norm(c) or '; ' in c or re.search(r',\s*and\b.*\d', c) or two_val_contrast or rel_clause or list_in_paren:
            blocking.append(f"[criterion_compound] criterion {i} bundles two facts/values (platform blocks this); "
                            f"split into one value per line: \"{c[:75]}\"")

    # 3) rubric_padding: a line that only restates the reporting date / instruction-given fact
    for i,c in enumerate(d['rubric'],1):
        if re.search(r'reporting date', norm(c)) and re.search(r'30 september 2026', norm(c)) and len(c)<70:
            findings.append(f"[rubric_padding?] criterion {i} looks like padding (restates the given date): \"{c[:60]}\"")

    # 4) prompt must say where the answer goes
    if not re.search(r'in (your|the) (reply|post|answer|response)|answer in your|in sheet|in a sheet|in a (new )?tab|in a (named )?file|reply (with|here)|here in', pl):
        blocking.append("[prompt_answer_format] the prompt does not say where the answer goes (e.g. 'here in your reply').")

    # 5) prompt trap hints
    if re.search(r"don'?t use|do not use|\bignore\b|do not trust|don'?t trust", pl):
        findings.append("[prompt_trap_hints?] prompt uses 'don't use/ignore' which can point at a trap; soften (e.g. 'work from the data rather than that tab').")

    # 6) trap evidence refs tight + resolvable
    for t in d['traps']:
        ev=t.get('evidence_location','')
        if not ev: continue
        if '(' in ev or ')' in ev:
            findings.append(f"[workbook_trap_locations] evidence has parenthetical, not a clean A1 ref: {ev}")
        for ref in re.findall(r"[A-Za-z0-9 '!]+?![A-Z]+\d+(?::[A-Z]+\d+)?", ev):
            m=re.search(r'([A-Z]+)(\d+):([A-Z]+)(\d+)', ref)
            if m:
                def coln(s):
                    n=0
                    for ch in s: n=n*26+ord(ch)-64
                    return n
                cells=(abs(coln(m.group(3))-coln(m.group(1)))+1)*(abs(int(m.group(4))-int(m.group(2)))+1)
                if cells>40: findings.append(f"[workbook_trap_locations] evidence range too broad ({cells} cells): {ref}")

    # 7) grain: group answer criteria by metric family (heuristic on keywords)
    fam={}
    for i,c in enumerate(d['rubric'],1):
        cl=norm(c)
        for k in ['hba1c','monitor','valid hba1c','review','overdue','active','coverage']:
            if k in cl: fam.setdefault(k,[]).append(i)
    # a metric family (its count + derived) with >2 answer lines referencing the same base can trip rubric_set
    for base in ['review','hba1c']:
        lines=[i for k,v in fam.items() if base in k for i in v]
        # count only 'answer'/golden-style lines (heuristic: start with 'Reports')
        ans=[i for i in set(lines) if d['rubric'][i-1].lower().startswith('reports')]
        if len(ans)>2:
            findings.append(f"[rubric_set?] metric family '{base}' has {len(ans)} report-lines ({sorted(ans)}); grain clusters can destabilise golden grading -> keep the GOLDEN crisp (each value its own sentence). Advisory: platform itself suggests derived comparison lines; if rubric_check fails, thin this family.")

    # 8) MODEL-CHECK-derived rule (from checks #1 & #2 landing too_easy): a task whose decisive facts are
    # all in plain cells lands too_easy — frontier models are thorough. Require >=1 non-cell decisive fact.
    NONCELL={'formula-text','cell-comment','header-comment','hidden-row-col','filtered-row','embedded-image',
             'image-only-sheet','pasted-email','defined-name','number-format-masked','colour-as-rule',
             'footnote-cell','pasted-web-page','hidden-sheet','supporting-file'}
    chans=[ (t.get('trap_answer_channel','') or '').strip() for t in d['traps'] ]
    if d['traps'] and not any(c in NONCELL for c in chans):
        findings.append("[too_easy_risk] (model-check lesson) no trap's channel is non-cell; in-cell-only "
                        "tasks land too_easy. Put >=1 decisive fact in a non-cell place (cell comment, hidden "
                        "sheet, image, pasted page, named range, supporting file).")

    # 9) trap_test_floor (QA rule): the trap-test (naive) answer must score >5% i.e. satisfy >=1 rubric
    # line (a trap-untouched fact like the reporting date). If it satisfies none -> it scores 0% -> block.
    naive=norm(d.get('trap_answer',''))
    if d['rubric'] and naive:
        total=len(d['rubric'])
        # RELIABLE naive passes = trap-UNTOUCHED lines the naive states correctly: instruction-given facts
        # (date, window, definitions) AND clean items the naive computes right (e.g. an unaffected
        # consignment's payable). The grader does NOT reliably credit a directional comparison built on
        # wrong numbers. Must beat an empty answer (~5%): with N lines, need > N*0.05 such lines.
        # Use WORD/number-boundary matching so a value like "5" does not match inside "55" or "91.6".
        def nhas(t):
            t=norm(t)
            return re.search(r'(?<![\w.])'+re.escape(t)+r'(?![\w.])', naive) is not None
        # also require EVERY month token (e.g. Oct-25, Feb-26) the criterion names: a looser match let
        # "Oct-25 to Mar-26" pass a criterion about "Oct-25 to Feb-26" (Ashcombe 2026-12-01 -> platform said
        # "trap test answer scores outside its range" while this rule passed).
        def toks(c):
            txt=c if isinstance(c,str) else (c.get('text') or '')
            return list(key_tokens(c))+[m.lower() for m in re.findall(r'\b[A-Z][a-z]{2}-\d{2}\b',txt)]
        # ROW-BOUND (thornbury 2026-12-07): when a criterion names an item code (P2-620, OR-3150, BF-M10x40),
        # its figures must sit on ONE line of the naive that also carries that code, and digits inside the code
        # are not figures. Matching tokens anywhere let short numbers (1, 2, 620) false-pass nearly every
        # quantity line: lint passed a 0/43 rubric that the platform failed as "outside its range".
        CODE=re.compile(r'\b[A-Z]{1,4}\d?-[A-Z0-9]+(?:x\d+)?\b')
        nlines=[norm(l) for l in d.get('trap_answer','').splitlines()]
        def ok(c):
            txt=c if isinstance(c,str) else (c.get('text') or '')
            codes=CODE.findall(txt)
            if not codes: return bool(key_tokens(c)) and all(nhas(t) for t in toks(c))
            rest=CODE.sub(' ',txt)
            nums=[m for m in re.findall(r'(?<![\d,.])\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+\.\d+|\b\d+\b',rest) if not re.match(r'^(19|20)\d{2}$',m)]
            if len(set(codes))>1:   # a list line ("eight orders: WO-…, WO-…") spans rows: each code and figure anywhere
                return all(nhas(x) for x in codes) and all(nhas(n) for n in nums)
            for l in nlines:
                if all(re.search(r'(?<![\w.])'+re.escape(norm(x))+r'(?![\w.])',l) for x in codes) and \
                   all(re.search(r'(?<![\w.])'+re.escape(norm(n))+r'(?![\w.])',l) for n in nums):
                    return True
            return False
        passed=[i for i,c in enumerate(d['rubric'],1) if ok(c)]
        reliable=passed
        score=len(passed)/total if total else 0
        if not passed:
            blocking.append("[trap_test_floor] the trap-test (naive) answer satisfies NO rubric line -> it "
                            "will score 0% (must exceed what an empty answer scores, ~5%). Add a trap-untouched or "
                            "directional line the naive also gets right, so it scores a little.")
        elif score<=0.05+1e-9:
            # MODEL-CHECK/platform lesson (healthcare 2026-11-29): the trap-test must score MORE than an
            # empty answer (~5%). It reliably earns only INSTRUCTION-GIVEN lines (date, window, definitions)
            # it states verbatim; a directional comparison on wrong numbers is NOT reliably credited. With
            # N lines it needs > N*0.05 such lines (N=20 -> >=2). Split a compound date+window line into two
            # atomic instruction-given criteria so the naive reliably clears the floor.
            blocking.append(f"[trap_test_floor] the trap-test reliably earns only {len(reliable)} instruction-"
                            f"given line(s) of {total} (~{score*100:.1f}%); the platform needs MORE than an empty "
                            f"answer (~5%). Add a 2nd atomic trap-untouched criterion the naive states verbatim "
                            f"(e.g. split reporting-date and 12-month-window into two lines).")

    # 10) too_easy_high_mean (MODEL-CHECK #4 lesson): a task can land too_easy (lower-tier mean ~0.73,
    #     "insufficient") even when EVERY trap is non-cell and graded "hard as intended" — because the
    #     rubric gives thorough models too many points they bank reliably, keeping the mean above the
    #     escalation thresholds (lower <0.6, mid/frontier <0.7). Two structural levers lower the mean:
    #     (a) minimise FREE lines (facts the instruction hands over or a naive answer states) — keep only
    #         the single trap-test-floor line free; every other line should hinge on a caught trap.
    #     (b) make difficulty COMPOUND — derived line(s) (a %, ratio, comparison, derived count) that are
    #         only correct if a trap-affected base value was caught, so one missed base cascades into
    #         several missed lines. The platform's own #4 fix added exactly such a derived count+comparison.
    if d.get('rubric_types') and len(d['rubric_types'])==len(d['rubric']):
        answer_lines=[c for c,t in zip(d['rubric'],d['rubric_types']) if t!='trap']
        trap_lines=[c for c,t in zip(d['rubric'],d['rubric_types']) if t=='trap']
    else:  # fallback heuristic when no rubric_spec.json
        trap_lines=[c for c in d['rubric'] if re.search(r'DMR-\d+|CONS-\d+|\btrap\b', c)]
        answer_lines=[c for c in d['rubric'] if c not in trap_lines]
    # Derived/cascading lines: comparisons/percentages/differences, OR a derived COUNT of items meeting a
    # trap-affected condition (e.g. "N consignments are to be REJECTED", "number of patients overdue") — such
    # a count is wrong if ANY base item is misclassified, so it cascades like a derived value.
    DERIV=re.compile(r'coverage|percent|\bratio\b|greater than|less than|lower than|\bbelow\b|\babove\b|'
                     r'higher|fewer|more than|difference|minus|without|no valid|short-?pay|shortfall|'
                     r'are to be (paid|adjusted|rejected|excluded|included)|to (pay|adjust|reject)\b|'
                     r'\bnumber (of|that)\b|how many|\bcount\b|were reviewed|overdue|'
                     r'cfads|dscr|\bheadroom\b|surplus|\bcover\b|leverage|ebitda|net debt|net interest|'
                     r'covenant|lock-?up', re.I)
    derived=[c for c in answer_lines if DERIV.search(c)]
    # genuinely-free lines = ANSWER lines (not trap lines) the naive answer fully states.
    # Match tokens on WORD/number boundaries excluding id contexts (CONS-14, DMR-14) so a count
    # criterion ("14 of 22") is not falsely matched by consignment ids in the naive table. Only count a
    # line as free on its STRONG tokens (a decimal/money figure or a >=4-digit number) — bare small
    # integers (counts) collide too easily to prove a line is free.
    def strong(toks): return [t for t in toks if ('.' in t) or len(re.sub(r'\D','',t))>=4]
    def in_naive(t):  return re.search(r'(?<![\w.,\-])'+re.escape(t)+r'(?![\w.])', naive) is not None
    naive_pass=[c for c in answer_lines
                if strong(key_tokens(c)) and naive and all(in_naive(t) for t in strong(key_tokens(c)))] \
               if d.get('trap_answer') else []
    # BLOCK (model-check evidence): every task WITHOUT a derived/compounding line scored >=0.9 (cat-xol 0.99,
    # rent 1.0) -> reliably too_easy. A derived line is necessary (not sufficient) to escalate, so require it.
    if d['rubric'] and not derived:
        blocking.append("[too_easy_high_mean] no compounding/derived answer line found. Every prior task without one "
                        "scored >=0.9 on the lower tier and landed too_easy. A rubric of independent facts lets strong "
                        "models bank points reliably. Add a derived value/comparison (a subtotal, difference, short-pay, "
                        "ratio or derived count) that is only right if a trap-affected base value was caught, so one "
                        "missed base cascades into several missed lines.")
    # 2 free lines are fine (the trap-test floor wants a 2nd safety line); fire only on EXCESS (3+).
    if len(naive_pass)>2:
        findings.append(f"[too_easy_high_mean] the naive answer already satisfies {len(naive_pass)} rubric lines "
                        f"{[d['rubric'].index(c)+1 for c in naive_pass]} — these are FREE points that inflate the "
                        "model mean toward too_easy. Keep at most TWO free lines (the trap-test floor) and make the "
                        "rest hinge on caught traps.")

    # 11a) unsolvable_risk (model-check #13 lesson): a money AGGREGATE (total/subtotal/sum) graded to a tight
    #      tolerance over MANY rows is "unsolvable" — even a strong model told the traps can't sum to the
    #      penny, so it fails for ARITHMETIC reasons (not traps), deterministically (no spread) -> band
    #      'unsolvable'. Advisory: widen tolerances on sum lines, or grade classification/counts not penny sums.
    agg_re=re.compile(r'\b(total|subtotal|sum|combined|grand total)\b', re.I)
    if d.get('rubric_types') and len(d['rubric_types'])==len(d['rubric']):
        specs=None
        sp=os.path.join(task,'rubric_spec.json')
        if os.path.exists(sp): specs=json.load(open(sp))
        if specs:
            tight_aggs=[i+1 for i,c in enumerate(specs)
                        if agg_re.search(c.get('text','')) and str(c.get('tol','')).strip() in ('','0','1')
                        and re.search(r'\d[\d,]*\.\d\d', c.get('text',''))]
            if len(tight_aggs)>=3:
                findings.append(f"[unsolvable_risk] {len(tight_aggs)} money-aggregate lines {tight_aggs} are graded "
                                "to a tight tolerance (<=1). Strong models can't sum many rows to the penny -> the "
                                "task can land 'unsolvable' (fails for arithmetic, not traps; no spread). Widen "
                                "these tolerances, or grade borderline CLASSIFICATION/counts instead of exact sums.")

    # 11b) criterion_hedge_words (platform BLOCK): a criterion states WHAT the answer gives, not HOW WELL.
    #      Quality/vagueness words ("correctly", "incorrectly", "may", "roughly", "appropriate", "clearly",
    #      "properly", "about", "approximately", "reasonable", "adequate") trip it. Rephrase factually
    #      (e.g. "billed incorrectly for 14" -> "payable differs from the invoiced amount for 14").
    # Only true quality/vagueness words. NOT factual qualifiers that double as data terms ("valid reading",
    # "correct rate") — healthcare's "valid HbA1c" criteria passed the platform, so those are allowed.
    HEDGE=re.compile(r'\b(correctly|incorrectly|accurately|roughly|approximately|appropriate(?:ly)?|'
                     r'clearly|properly|reasonabl[ey]|adequate(?:ly)?)\b', re.I)
    hedged=[(i,HEDGE.findall(c)) for i,c in enumerate(d['rubric'],1) if HEDGE.search(c)]
    if hedged:
        detail='; '.join(f"line {i} ({','.join(w)})" for i,w in hedged)
        blocking.append(f"[criterion_hedge_words] {len(hedged)} criterion/criteria use quality/vagueness words: "
                        f"{detail}. State WHAT the answer gives, not how well — rephrase factually (e.g. "
                        "'billed incorrectly' -> 'payable differs from the invoiced amount').")

    # 11) workbook_leaks_answer (platform BLOCK): a graded rubric value must not equal a single workbook
    #     cell — the solver could copy it without doing the work. Single-item "subtotals" (a consignee with
    #     one consignment) and coincidental "saving/difference" figures are the usual culprits. Checks only
    #     decimal (money) values, which is where leaks occur.
    cells=xlsx_decimal_cells(task)
    if cells:
        def dec_tokens(t): return [round(float(x.replace(',','')),2) for x in re.findall(r'\d[\d,]*\.\d\d', t)]
        leaked=[]
        for i,crit in enumerate(d['rubric'],1):
            for v in dec_tokens(crit):
                if v in cells: leaked.append((i,v))
        if leaked:
            detail='; '.join(f"line {i} = {v:,.2f}" for i,v in leaked)
            blocking.append(f"[workbook_leaks_answer] {len(leaked)} graded value(s) equal a single workbook cell: "
                            f"{detail}. A grader could copy these without doing the work. Grade a MULTI-cell "
                            "aggregate instead (drop single-item subtotals; recheck any 'saving'/'difference' figure).")

    # 12) thorough_scan_risk (MODEL-CHECK Fellgate #2 lesson, 2026-12-01): band too_easy, Frontier panel
    #     SKIPPED because Mid-tier model A scored 1/1/0.47. Its transcript shows a full openpyxl sweep: it read
    #     the embedded image, checked font.strike on every cell (found the whole-row struck clause), checked
    #     number formats for currency symbols, dumped comments, and reconciled remittances for duplicates.
    #     So "hidden" facts that a standard sweep surfaces are NOT hard for mid/frontier models. The tier gate
    #     escalates in order — if BOTH mid models don't qualify (mean<0.7, spread>0.1) the frontier panel never
    #     runs. Advisory: flag when every trap's evidence is exposed by that sweep. Partial (rich-text run)
    #     strikethrough inside a live cell is NOT exposed by a default load (cell.font.strike is False and the
    #     value reads as one live sentence) — that counts as stealth.
    try:
        scan=thorough_scan(task)
    except Exception as e:
        scan=None; findings.append(f"[thorough_scan_risk] scan skipped: {e}")
    if scan and d['traps']:
        exposed=[]; stealth=[]
        for i,t in enumerate(d['traps'],1):
            ev=(t.get('evidence_location') or '').strip(); ch=(t.get('trap_answer_channel') or '').strip()
            sh,_,rng=ev.rpartition('!'); sh=sh.strip("'")
            cells=expand_range(rng) if rng else []
            why=[]
            if any((sh,c) in scan['partial_strike'] for c in cells): stealth.append(i); continue
            if ch=='embedded-image' and sh in scan['image_sheets']: why.append('image listed by ws._images')
            if any((sh,c) in scan['whole_strike'] for c in cells): why.append('whole-cell font.strike')
            if any((sh,c) in scan['odd_currency'] for c in cells): why.append('currency number format')
            if any((sh,c) in scan['comments'] for c in cells): why.append('cell comment')
            if sh in scan['hidden_sheets']: why.append('hidden sheet listed')
            if ch in ('cell-value','') : why.append('plain cell value')
            if why: exposed.append((i,why))
            else: stealth.append(i)
        if not stealth:
            findings.append("[thorough_scan_risk] every trap is surfaced by a standard openpyxl sweep "
                            f"({'; '.join(f'trap {i}: {w[0]}' for i,w in exposed)}). Fellgate #2: mid-tier A beat "
                            "picture + whole-row strike + euro format + non-cash in 2/3 tries -> too_easy, frontier "
                            "skipped. Add a trap a sweep misses (partial rich-text strike inside a live clause, a "
                            "judgement/reclassification the sweep can't decide) and make each miss cascade.")
        else:
            findings.append(f"[thorough_scan_risk] ok: trap(s) {stealth} not surfaced by a default openpyxl sweep "
                            f"(partial-strike cells: {len(scan['partial_strike'])}). Still need BOTH mid models "
                            "below 0.7 mean for the frontier panel to run.")
        if scan['whole_strike'] and scan['partial_strike']==set():
            findings.append("[thorough_scan_risk] whole-cell strikethrough found "
                            f"({sorted(scan['whole_strike'])[:4]}) — mid models check font.strike and catch it; "
                            "prefer a struck run inside a live sentence.")

    return blocking, findings

def expand_range(rng):
    m=re.match(r'^\$?([A-Z]+)\$?(\d+)(?::\$?([A-Z]+)\$?(\d+))?$', rng.strip())
    if not m: return []
    def cn(s):
        n=0
        for ch in s: n=n*26+ord(ch)-64
        return n
    def cl(n):
        s=''
        while n: n,r=divmod(n-1,26); s=chr(65+r)+s
        return s
    c1,r1=cn(m.group(1)),int(m.group(2)); c2,r2=(cn(m.group(3)),int(m.group(4))) if m.group(3) else (c1,r1)
    return [f"{cl(c)}{r}" for c in range(c1,c2+1) for r in range(r1,r2+1)]

def thorough_scan(task):
    """What a thorough mid-tier agent's default openpyxl sweep exposes (see rule 12)."""
    import sys as _s; _s.path.append("/home/desktopuser/.local/lib/python3-extra"); import openpyxl
    p=os.path.join(task,'workbook.xlsx')
    if not os.path.exists(p): raise FileNotFoundError('no workbook.xlsx')
    wb=openpyxl.load_workbook(p)
    out=dict(whole_strike=set(), odd_currency=set(), comments=set(), image_sheets=set(), hidden_sheets=set(), partial_strike=set())
    for ws in wb.worksheets:
        if ws.sheet_state!='visible': out['hidden_sheets'].add(ws.title)
        if getattr(ws,'_images',None): out['image_sheets'].add(ws.title)
        for row in ws.iter_rows():
            for c in row:
                if c.value is None: continue
                if c.font is not None and c.font.strike: out['whole_strike'].add((ws.title,c.coordinate))
                nf=c.number_format or ''
                if re.search(r'€|\$|\[\$|EUR|USD', nf): out['odd_currency'].add((ws.title,c.coordinate))
                if c.comment: out['comments'].add((ws.title,c.coordinate))
    # partial strike: struck run inside a rich-text cell (inline or shared string)
    with zipfile.ZipFile(p) as z:
        names=[n for n in z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$', n)]
        wbx=z.read('xl/workbook.xml').decode('utf8','ignore')
        titles=re.findall(r'<sheet [^>]*name="([^"]+)"', wbx)
        sst=[]
        if 'xl/sharedStrings.xml' in z.namelist():
            sst=re.findall(r'<si>(.*?)</si>', z.read('xl/sharedStrings.xml').decode('utf8','ignore'), re.S)
        for n in names:
            idx=int(re.search(r'sheet(\d+)\.xml', n).group(1))-1
            title=titles[idx] if idx<len(titles) else n
            rel=n.replace('worksheets/','worksheets/_rels/')+'.rels'
            if rel in z.namelist():   # images via drawing parts (openpyxl drops them without PIL)
                for tgt in re.findall(r'Target="\.\./drawings/(drawing\d+\.xml)"', z.read(rel).decode()):
                    dr='xl/drawings/_rels/'+tgt+'.rels'
                    if dr in z.namelist() and 'relationships/image' in z.read(dr).decode(): out['image_sheets'].add(title)
            x=z.read(n).decode('utf8','ignore')
            for ref,body in re.findall(r'<c r="([A-Z]+\d+)"[^>]*>(.*?)</c>', x, re.S):
                runs=body
                m=re.match(r'\s*<v>(\d+)</v>', body)
                if m and 't="s"' in x.split(f'r="{ref}"')[1][:20] and int(m.group(1))<len(sst): runs=sst[int(m.group(1))]
                rr=re.findall(r'<r>(.*?)</r>', runs, re.S)
                if len(rr)>=2:
                    st=[('<strike/>' in r or '<strike val="1"/>' in r) for r in rr]
                    if any(st) and not all(st): out['partial_strike'].add((title,ref))
    return out

if __name__=='__main__':
    task=sys.argv[1] if len(sys.argv)>1 else '.'
    blocking, findings = check(task)
    # 15) trap coverage (platform "rubric trap coverage", 2026-12-02): every trap must be tagged on a rubric line.
    _rs=os.path.join(task,'rubric_spec.json'); _tr=os.path.join(task,'traps.csv')
    if os.path.exists(_rs) and os.path.exists(_tr):
        try:
            _sp=json.load(open(_rs)); _n=len(list(csv.DictReader(open(_tr))))
            _tags={str(c.get('trap')) for c in _sp if isinstance(c,dict) and c.get('trap')}
            _miss=[i for i in range(1,_n+1) if str(i) not in _tags]
            if _tags and _miss: blocking.append(f"[trap_coverage] trap(s) {_miss} are not linked to any rubric line")
        except Exception as e: findings.append(f"[trap_coverage] skipped: {e}")
    # 13) recalc (platform model-check pre-step, 2026-12-01): the platform recalculates the workbook and
    #     refuses the model check if any formula cell does not recalculate to its saved value
    #     ("' Read me '!C22: saved 100, recalculates to 99"). Mirror it with headless LibreOffice.
    wbp=os.path.join(task,'workbook.xlsx')
    if os.path.exists(wbp) and '--no-recalc' not in sys.argv:
        import subprocess
        try:
            r=subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),'recalc_gate.py'), wbp],
                             capture_output=True, text=True, timeout=600)
            out=(r.stdout or '').strip().splitlines()
            if r.returncode==1: blocking.append("[recalc] workbook fails the platform recalculation check: "+" | ".join(l.strip() for l in out[:12]))
            elif r.returncode==0: findings.append("[recalc] ok: "+(out[0] if out else 'pass'))
            else: findings.append("[recalc] could not run: "+" ".join(out[-2:] or [r.stderr[-200:]]))
        except Exception as e:
            findings.append(f"[recalc] could not run: {e}")
    # 14) pictures (2026-12-02): picture traps must really carry a decodable, readable picture on the evidence
    #     sheet with nothing pointing at it; images are saved for the builder to VIEW against the golden.
    if os.path.exists(wbp) and '--no-pictures' not in sys.argv:
        import subprocess
        try:
            r=subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)),'picture_check.py'), task],
                             capture_output=True, text=True, timeout=120)
            lines=[l.strip() for l in (r.stdout or '').splitlines() if l.strip()]
            if r.returncode==1: blocking.append("[pictures] "+" | ".join(l for l in lines if l.startswith(('X','PICTURES'))))
            else:
                for l in lines:
                    if l.startswith('!'): findings.append("[pictures] "+l[1:].strip())
                findings.append("[pictures] "+next((l for l in lines if l.startswith('PICTURES')),'no output')
                                +" — VIEW the saved image(s) and confirm the figures match the golden")
        except Exception as e:
            findings.append(f"[pictures] could not run: {e}")
    # 15) records_authorised + sheet count (Calder 2026-12-02/03): the dashboard's "Rubric lines are fair" check BLOCKED v20
    #     ("can be read two ways") because piece counts needed corrections to keyed records that no rule allowed.
    #     v21 added one contract sentence; there the check could not run, so the fix is reasoned, not proven. Advice only.
    try:
        if os.path.exists(wbp):
            with zipfile.ZipFile(wbp) as _z:
                _txt=' '.join(re.sub(r'<[^>]+>',' ',_z.read(nm).decode('utf-8','ignore')) for nm in _z.namelist()
                              if re.match(r'xl/(sharedStrings|worksheets/sheet\d+)\.xml$',nm))
                _ns=len([nm for nm in _z.namelist() if re.match(r'xl/worksheets/sheet\d+\.xml$',nm)])
            _d=load(task)['traps']
            _rec=[i for i,x in enumerate(_d,1) if re.search(r'\b(keyed|mistyped|transposed|digits? swapped|month swapped|dates? swapped)\b',(x.get('description') or ''),re.I)]
            if _rec and not re.search(r'(clerical|keying|typing|recording) errors?|errors? (in|of) (the |any |either )?[^.]{0,40}(records?|entries)|corrected to the actual',_txt,re.I):
                findings.append(f"[records_authorised] trap(s) {_rec} need a keyed record to be corrected, but no text in the workbook allows it. "
                                "The dashboard can block this as 'can be read two ways'. Add one plain rule (e.g. clerical errors are corrected to what actually happened) and keep two proofs per correction.")
            if _ns>10: findings.append(f"[sheet_count] {_ns} sheets; the dashboard advises 3-10 for a manufacturing file. Drop a sheet nothing uses.")
    except Exception as e:
        findings.append(f"[records_authorised] skipped: {e}")
    print(f"=== qa_lint: {task} ===")
    if blocking:
        print(f"BLOCKING ({len(blocking)}):")
        for b in blocking: print("  X", b)
    for f in findings: print("  -", f)
    print("RESULT:", "FAIL (blocking)" if blocking else ("PASS (with advisories)" if findings else "PASS clean"))
    sys.exit(1 if blocking else 0)
