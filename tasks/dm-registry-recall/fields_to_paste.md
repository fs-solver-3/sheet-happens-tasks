# Desk fields — Millbrook Health Centre diabetes register recall (Q3 2026)

## 1. Labels
- **Domain:** Healthcare
- **Category:** Extract with Rules
- **Workbook type:** System-Of-Record
- **Kind of task:** Structured-Report
- **Main ask:** Filter (or Compute)
- **Where the decisive fact lives:** Number-format-masked (T2) — or Supporting-file (T3). Pick the
  single one the Desk asks for; the unit-by-number-format (T2) is the hardest-found.
- **Time spent (hours):** _you fill in_
- **AI use:** _you fill in truthfully_

## 2. Traps (from traps.json — 3, all different families)
1. **either-or-rule · cell-value** — 6-month high-risk interval (Recall policy!B5, Follow-up HbA1c)
2. **unit-or-basis · number-format-masked** — 4 HbA1c values in % (Follow-up!C col, the 4 %-format cells)
3. **wrong-source · supporting-file** — 5 patients reviewed only on Hospital clinic reviews tab
Re-open workbook.xlsx and confirm the exact evidence cell refs before pasting (rows shift on rebuild).

## 3. Golden answer (golden.txt)
Registered 45 · High-risk 15 · Overdue std 12m 8 · Overdue high-risk 6m 6 · Overdue never reviewed 3 ·
**Total overdue 17**. Closing: "17 patients require recall as at 30 September 2026."

## 4. Rubric (rubric.json — 17 lines, 1 must-pass "total overdue 17", weights sum 25)

## 5. Your steps — write from the method in golden.txt
Register from Codebook → high-risk from HbA1c (convert the 4 %-values) → most recent review from
BOTH Follow-up and Hospital clinic reviews → 6m interval for high-risk, 12m otherwise → no review
on either tab = never reviewed.

## 6. Trap test answer (trap_answer.txt)
Registered 45 · High-risk 11 · Overdue std 8 · Overdue high-risk 0 · Never 8 · Total 16.

## Yours: prompt (prompt_questions.md), review, hours, AI-use note. You run model check + Hand in.
