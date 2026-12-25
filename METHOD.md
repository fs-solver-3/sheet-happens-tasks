# Project Sheet Happens — working method

How to build, check and submit a task. Written from building AQ-SHEET-02220
(Brackhurst Vale HCD Q2 recharge), which landed **mid tier** on 26 Nov 2026.

Everything here is measured from that build unless marked as quoted from the
guide. Where theory and outcome disagreed, both are recorded.

---

## 1. What actually has to happen

### The ladder

Lower-tier models try the task first. Low scores pull in the mid tier, and low
scores there pull in the frontier tier. The task lands in the **hardest tier
where enough models meet both bars**.

| Tier | Bar |
|---|---|
| Lower | at least **2 of 2** models each average **under 0.60** AND spread **over 0.10** across their own tries |
| Mid | at least **2 of 2** models each average **under 0.70** AND spread **over 0.10** |
| Frontier | at least **1 of 3** models averages **under 0.70** AND spread **over 0.10** |

Both bars apply **to the same model**. One model varying while a different one
scores low is not enough.

- A model whose average lands **within 0.05 of a cut-off gets more tries, 5 in all.**
- Shared model results count toward both tiers; each model runs once.
- Each number is one try: the share of rubric lines it met, 0 to 1.
- Spread is the sample standard deviation across that model's own tries.

### What passes

- **Trial task: mid tier or harder.** A task only the lower-tier models find
  hard does not pass.
- **Full task (from 17 Nov): frontier only.** Mid and lower landings are no
  longer accepted.
- You get **one trial task**. If it is rejected the trial ends. Fixing a task
  that was sent back does not count as a new attempt.

### Budget — the constraint nobody mentions up front

> "Every model check draws on the task's AI budget, which covers the task's
> whole life and is never raised. A full check can use close to half of it, and
> each hand-in runs one. A task that runs out can't finish a check and can't be
> handed in, so make all your changes before you rerun."

**Make every change before you run a check.** Treat each check as roughly half
your remaining budget. Do not run one to "see what happens".

---

## 2. The variance maths — do this before you build anything

This is the part that decides whether the task can pass, and it is pure
arithmetic. Work it out on paper first.

### Build the score lattice

Classify every rubric line by which traps it depends on:

- **Free lines** — met whenever the basic work is right (order counts, the
  untrapped drug's figures)
- **Trap-N lines** — wrong if and only if trap N is missed
- **All-trap lines** — totals, which need every trap at once

Then score = `(free + Σ trapN_lines·caught_N + all_lines·(all caught)) / total`

For AQ-SHEET-02220: free 5, trap1 2, trap2 2, trap3 4, all-three 4, total 17.

| Traps caught | Lines | Score |
|---|---|---|
| all three | 17 | **1.000** |
| miss 1 only *or* miss 2 only | 11 | **0.647** |
| miss 3 only *or* miss 1&2 | 9 | **0.529** |
| miss 1&3 *or* miss 2&3 | 7 | **0.412** |
| miss everything | 5 | **0.294** |

### Then check the gates against the lattice

Enumerate every 3-try (or 5-try) combination of reachable rungs and test both
bars. Two failure modes show up immediately:

- **Rungs too close together.** Adjacent rungs here differ by 0.118. Three
  tries spanning only adjacent rungs give sd ≈ 0.068 — fails the 0.10 bar.
  You need tries that span **at least two rungs**.
- **A perfect try wrecks the average.** One 1.000 among three forces the mean
  to at least (1.000 + 2x)/3. For mid (bar 0.70) the other two must sit at or
  below 0.55.

### The free-lines rule

Your free lines set the floor. With 5 of 17 free, no agent can ever score below
0.294 — so the lower tier cannot average under 0.40 if it also catches any trap
reliably. The guide says it plainly:

> "**Lower-tier agents score high:** your free lines are too much of the score.
> Rebalance so the traps carry more of it."

Keep free lines to a small minority. 5 of 17 (29%) was on the high side and the
Desk flagged all five as **"Always met"**.

### The all-trap totals — unresolved

The guide says:

> "**Frontier agents score the same on every try:** their misses all come from
> one trap. Make the trap weights unequal, and drop any 'total' line that needs
> every trap at once."

My analysis agreed: four such lines (23% of the rubric) create a cliff from
0.647 straight to 1.000 with nothing between, which should make a frontier
landing impossible.

**But the actual mid-tier result passed with them in place** — Model A hit
0.65 / 0.53 / 0.65 / 1.00 / 0.65 and cleared both bars. Treat the guide's rule
as right for frontier and unproven for mid. If you are chasing frontier, drop
them. If you need mid, they are survivable.

---

## 3. Evidence channels — measured catch rates

**This is the most useful thing learned.** Over 18 agent tries across two tiers,
the channel a fact lives in determined whether it was ever found:

| Channel | Trap | Caught | Why |
|---|---|---|---|
| **Cell comment** | ORION-4 study funding | **14 / 18 (78%)** | two independent routes in |
| **Cell value** | aggregation / roll-up line | **7 / 18 (39%)** | needs the agent to construct the right test |
| **Cell formatting** | struck-through price row | **1 / 18 (6%)** | effectively invisible |

### Why comments are nearly always found

Agents reach them two ways, and either suffices:

```python
# route 1 — openpyxl
for row in ws.iter_rows():
    for c in row:
        if c.comment: print(c.comment.text)

# route 2 — unzip the container
import zipfile
zipfile.ZipFile('workbook.xlsx').read('xl/comments/comment1.xml')
```

A try that only scans **cell values** (`iter_rows(values_only=True)`) for
keywords will never see a comment. That split — does the agent query comments
at all — was the single largest source of spread in this task.

### Why formatting survives

Agents routinely unzip the workbook, list its parts, check `sheet_state`,
hidden rows and hidden columns — and **never open `styles.xml`**. Reading a
strikethrough means mapping style indices through the style table to cells,
which no try did in 18 attempts.

**Design implication:** a formatting trap is the durable one. A comment trap is
a coin-flip. Use the comment for the trap you want *sometimes* found (that is
your spread), and formatting for the one you want rarely found.

Caveat from the guide, which matches: *"Comments hidden in a separate attached
file are now found by the mid-tier and frontier agents, so use them as part of
a task, not as the main source of difficulty."*

---

## 4. Trap design

### Families and channels — use the platform's exact wording

Families: `Superseded content` · `Aggregation` · `Fact outside the cells`
Channels: `A colour that means something` · `A cell value` · `A cell comment`

Three traps, three different families, on **separate rubric lines**, with
**unequal weights**. Each trap gets attributed to exactly one trap in the
rubric — the Desk rejects "Traps 1, 2, 3" on one line.

### The three-part fairness rule

A trap is fair only when all three hold:

1. **One meaning.** A struck row on a price list cannot mean "done" or "paid".
   If a second reading is defensible, a reviewer sends it back.
2. **Nothing contradicts it.** No other cell, note or column says the row is live.
3. **The method is written down.** `Notes` states the rule the trap turns on
   (e.g. "costed from the presentations **in force**") without pointing at the
   instance.

### Trap 2's defect — learn from this one

The rituximab roll-up trap was **unfair as built**, and an agent said so in
writing:

> "I have charged the dose recorded as received … **which is what the rules
> require**."

The Notes said *"the dose received is what is charged, not the dose on the
prescription"* — which instructs the agent to discard the Regimen reference,
the one thing that resolves the trap. And the three lines carried **no marker**
distinguishing a roll-up from a third bag: same date, route, setting, status,
consecutive line refs.

**Fix pattern:** give the roll-up line an evidence channel — a distinct line-ref
prefix, blank Route and Prescriber — so it reads as a summary row, not a dose
received. A careful reader excludes it; a column-sum still double-counts it.

It also had the opposite problem: of 58 multi-line orders, **only the 3 planted
ones** had a line equal to the sum of the others. Zero false positives means any
agent that runs the test lands exactly on the trap set. Plant decoys.

### Anti-pointers — the silent killer

Three places in the pack said the Stock issues tab was "for information only".
An agent wrote back: *"Stock issues tab not used (information only)."* The pack
was instructing agents to skip the tab holding a trap's second proof.

**Grep your own pack for phrases that tell an agent not to look somewhere.**

### Keep the formatting layer clean

> "If one of your traps relies on formatting (a number format or a strike), keep
> row grouping, hidden rows and colour legends out of that workbook. They lead
> the agents into the formatting layer, where they find the formatting trap too."

---

## 5. The reconciliation anchor — a trap for the author

If the pack contains a draft for the solver to check against, **do not let the
draft be exactly the all-traps-missed answer.**

What happened: the draft reproduced every trap error, so any trap the agent
missed produced a drug that matched the draft **to the penny**. That agreement
is two parties making the same mistake, but it reads as confirmation.

Result: **10 of 10 lower-tier tries caught exactly one trap.** Never zero, never
two. (Under independence, P(exactly one) ≈ 0.58, so ten running is p ≈ 0.004.)
In the agents' words:

> "which is the whole movement. Everything else in the draft checks out."
> "Movement against the draft: GBP 0.00"

The draft is a stopping rule: find one discrepancy, explain it, declare the
reconciliation closed.

**Fix pattern:** base the draft on an earlier data extract so it differs from
the naive answer on *every* line for reasons unrelated to the traps. Nothing
ever "agrees to the penny", so there is no false all-clear and no stopping rule.

(The mid tier broke the pattern on its own and the task passed anyway — but
this is the first thing to fix if a rerun is ever needed.)

---

## 6. Rubric

### Shape

- 15 to 50 criteria. 17 worked.
- Every line carries a tolerance: `Exact` or `Within GBP 0.50`.
- Exactly **one must-pass**.
- House phrasing only: `Gives X as N and no other figure for it.` or
  `Includes the line "…".`
- `and no other figure for it` closes off hedged answers — the guide:
  *"An agent found the fact but hedged … tighten the rubric. Each figure should
  be a single final number, and alternatives or conditions fail."*
- Never two lines that cannot both be true (two lines each saying the answer
  *"Closes with"* something — an answer closes with one thing). Use
  "Includes the line".

### Scoring

The model check uses **share of criteria met, unweighted**. The platform also
takes a per-criterion weight; both must look sane, but the unweighted column is
what decides the tier. `score_rubric.py` reports both.

---

## 7. Build pipeline

Scripts live beside the workbook. All carry a path shim so they run from any
directory.

```
python build_workbook.py          # generate the workbook deterministically
python bake_cached_values.py      # write computed values into <v> elements
python check_recalc.py            # evaluate every formula, report error cells
python verify_from_workbook.py    # re-derive the answer from the saved file alone
python final_audit.py             # cross-check every figure in task.md
python check_gates.py             # pre-submission gates measurable locally
python check_prompt.py my.txt     # does your prompt carry every constraint, leak nothing
python score_rubric.py            # score each pattern of trap misses
python show.py "Price file" 1 20  # read-only viewer; cannot damage the file
python finalise.py                # move the baked file into place
```

**`verify_from_workbook.py` is the important one.** It re-derives the golden
answer from the saved workbook alone — cell values, the strikethrough, the
comments — reading only what an agent can read. If it disagrees with
`golden_figures.json`, the workbook does not support its own answer.

**`show.py` is read-only by design** so that inspecting the workbook can never
repeat the WPS damage below.

---

## 8. Platform and file gotchas

### `<strike val="0"/>` — the one that cost most

openpyxl writes `<strike val="0"/>` when you pass `strike=False`. Excel, WPS and
openpyxl all honour the value. **The platform's importer tested for the element,
not its value, and rendered every price row struck through.**

```python
# right: only the withdrawn row carries a <strike> element at all
c.font = Font(size=10, strike=True) if not in_force else Font(size=10)
```

Guard it:

```python
assert '<strike val="0"' not in styles_xml
assert styles_xml.count("<strike") == 1
```

### Never save the workbook from WPS Office or Google Sheets

WPS stripped the number format from all five date columns, leaving raw serials
(`46188`). Guard that dates are still `datetime` with a non-`General` format.

### Cached values

openpyxl writes formulas with no stored result. The platform's recalculation
gate wants saved values that match. Bake them, and **remove `fullCalcOnLoad`** —
that flag tells a reader the stored values are not authoritative, which reads as
"no calculated values".

### Prompt AI-detection

The Desk blocks at **50% "likely written by AI"**. The instruction must be your
own writing. The reliable route is to answer a few questions about the task in
your own words and assemble the instruction from those answers — redrafting
flagged prose just produces more flagged prose.

### Never upload as a Supporting file

The solver sees supporting files. These all state or derive the answer:

```
task.md  AQ_SUBMIT.md  SUBMISSION_GUIDE.md  HANDIN.md
fields_to_paste.md  requirements_audit.md  computed_figures.md
golden_figures.json  *.py
```

### Heredocs

Bash heredocs repeatedly broke patches in this build (`\n` expanded, `\s`
warnings) while reporting success. For critical edits use the Edit tool, or a
quoted heredoc (`<<'EOF'`) and verify afterwards.

---

## 9. Submission sequence

1. Brief → Labels → Workbook → Instruction → Golden answer → Traps →
   Your steps → Rubric → Trap test answer
2. **Check everything**
3. **Model check** — once, with every change already made
4. Read the per-line results (Workflow 2) before changing anything
5. **Hand in** — this runs a check of its own, so do it deliberately

Yours alone, never filled in by an assistant:

- the instruction / prompt
- "Your review"
- hours spent
- the AI-use note

> "Responsible AI use is allowed: you may use a model to help write formulas or
> a script that computes the answer, but you must check every figure, and you
> are accountable for the result."

### After a pass — protect the artefact

**The passing workbook exists only on the Desk.** Download it immediately and
keep it. In this build the local file had already been rebuilt past the version
that passed, `build_workbook.py` had been modified with it, and no `.bak`
survived — so the passing file could not be reproduced locally.

Do not re-upload anything after a pass.

---

## 10. Reading a failed check

| Symptom | Cause | Fix |
|---|---|---|
| "Not enough qualifying models" | no model met **both** bars | see which bar — usually spread |
| Every agent fails the same lines every try | no spread; a trap is invisible | add an independent trap on its own lines, or give the invisible one a second channel |
| Mid-tier agents pass your trap lines | something points at the trap | remove the pointer, not the trap |
| Frontier agents all score the same | all misses come from one trap | unequal trap weights; drop all-trap totals |
| Lower-tier agents score high | free lines carry too much | rebalance toward traps |

The Desk's own "Lines most tries missed" advisories are marked **"Hard as
intended"** when a line is doing its job. That is not a request to change it.

---

## 11. What the passing run looked like

AQ-SHEET-02220, 26 Nov 2026. **Mid-tier: meets the bar.** Frontier: not needed.

| Tier | Model | Tries | Average | Spread | |
|---|---|---|---|---|---|
| Lower | A | 0.53 0.41 0.53 0.53 0.53 | 0.51 | 0.05 | fail |
| Lower | B | 0.53 0.41 0.53 0.53 0.41 | 0.48 | 0.06 | fail |
| **Mid** | **A** | 0.65 0.53 0.65 **1.00** 0.65 | **0.696** | **0.178** | **pass** |
| **Mid** | **B** | 0.29 0.53 0.53 | **0.450** | **0.139** | **pass** |

Model A cleared the average bar by **0.004**. The margins:

| Counterfactual | Result |
|---|---|
| as it happened | avg 0.696, spread 0.178 — pass |
| the 1.00 had been another 0.65 | spread 0.054 — fail |
| one 0.53 had been a 0.65 | avg 0.720 — fail |
| two tries had hit 1.00 | avg 0.766 — fail |

A passing task sits in a narrow band between "too uniform" and "too easy". Build
the lattice first and aim at the middle of that band, not the edge.

### Workbook at a glance

11 tabs · 480 administration lines · 397 orders · ~345 live formulas ·
33 cell comments · 1 struck row · 17 rubric criteria · 3 traps

Calibration: the project's own published worked example was solved by hand
first, 15/15, before this task was designed.
