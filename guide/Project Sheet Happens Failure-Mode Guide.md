**Project Sheet Happens Failure-Mode Guide**  
What’s stumping the agents right now, how to read your model check, and an appendix of prompt fixes, trap ideas and patterns to avoid. Read it alongside the [Expert Instructions](https://docs.google.com/document/d/18zeEZU7GBFPpxgCn9TslY2z07hBzZ0xsbExmeDOPHDY/edit) and the [Examples by Domain](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit).

# **What's stumping the agents**

This guide is about how to find what the agents miss. It isn't a list of tricks to copy. The strongest agents learn fast, and a trap that worked last month may not work now. The habit that keeps working is to look at your workbook the way an agent reads it, and to put the decisive fact where that reading doesn't go.

## **The short version**

* Agents read every cell value and formula carefully. They re-add totals, check cell types, tie out registers and compare mirrored balances. A trap that lives in plain values is usually caught.  
* They are much weaker at things that aren't plain values: formatting that carries meaning, pictures nothing points to, one decisive note among hundreds of routine ones, and reference tables their own formulas rely on.  
* Your trap has to beat the mid-tier agents too. The frontier agents only come in when BOTH mid-tier agents score low, so a trap that only one of them misses is not enough. Pair it with one the other misses, on the same rubric lines.  
* Use two or three independent traps, each on its own rubric lines, with unequal weights. One trap deciding most of the score is fragile and tends to be sent back.  
* Keep the request natural. A prompt that says "check everything ties" turns the agents into trap hunters.  
* Every trap must be fair: one answer per line, reachable from the file.  
* A good route: rules from your own field that decide the answer exactly and that every professional applies without being told. Agents tend to fall back on the generic approach.

## **How the agents work, and why simple traps fail**

The agents don't skim. They open the workbook with code, as a meticulous analyst with unlimited time would:

* **They recompute every formula** and compare the result with the stored value.  
* **They re-add every total**, and check that balances which should match do match: subtotals, intercompany pairs, opening plus movements against closing, rates against their inverses.  
* **They check every cell's type and look for odd entries:** numbers stored as text, typed numbers sitting over formulas, links to the wrong year or tab, ranges one row short.  
* **They do this even in large workbooks.** Size doesn't hide anything.

So these traps get caught almost every time, in finance and elsewhere:

* formula errors;  
* totals that don't tie;  
* exact duplicates (the same row, amount or reference twice);  
* broken links;  
* wrong-period references;  
* hard-coded overrides;  
* numbers stored as text;  
* duplicated or reversed export rows.

Don't build a task on them. The agents are as good at tie-outs as your best reviewer.

They are much weaker at three things:

1. **Information that isn't a plain value:** formatting that carries meaning, pictures, and one decisive note among many routine ones.  
2. **Questioning reference data** that the workbook's own formulas already rely on.  
3. **Rules of your field that nobody wrote down in the file**, where the generic approach gives a different number from the one a professional would give.

The rest of this guide is about finding those.

### **What the agents’ checks don’t cover**

The agents’ checks are thorough but predictable, and they leave gaps. These kinds of decisive facts have been missed again and again in recent approved tasks. Rebuild the idea in your own field; don’t copy a layout.

* **A unit or scale shown only by number format, on a few entries deep in a long log.** For example, a handful of amounts formatted to display “k”, or hours formatted to display “days”, inside a ledger of several hundred rows. The agents read long ledgers as values and only print formatting for small tabs or the first rows.  
  * It stops working when the tab is short, the stored value looks implausible, or the first instance sits near the top.  
  * It is fair because the spreadsheet shows the unit. Make sure the file fixes the conversion (for example, the day length on the rate card).  
* **A total re-posted alongside its own breakdown.** One document appears both as a single total line and as its itemised lines, under the same reference, among many genuine multi-line documents whose extra lines don’t add up to anything. The agents test for identical rows, not for lines that sum to another line.  
  * Make it fair with a second proof, such as a bank statement or remittance showing one payment.  
  * Don’t group the rows with Excel’s outline feature; that grouping is visible in the file’s structure.  
* **A withdrawn row on a small reference table that the workbook’s own lookup formulas still read. Examples: a rate band, tier, reserve or holdback. The agents look at formatting on the big data tab, not the small lookup tab.**  
  * Write the fallback into the method (for example, “where no accelerator is in force, the base rate applies”), so the withdrawn row has exactly one meaning.  
* **A record the file proves wrong, while a written rule points to it.** For example, “the latest submission replaces the earlier one”, where the true latest submission carries a date before the reference it quotes even existed. Agents often notice the conflict and still follow the rule’s literal reading.  
  * Fair ONLY when two independent facts in the file settle the answer.  
  * Never tell the solver to “go by” the source that is wrong.  
* **An entry filed under a transposed ID.** For example, a customer or rep number with two digits swapped. The agents trust ID columns as join keys.  
  * Use it only when two facts prove it: the entry is dated before that account existed, AND it exactly matches an open item on the true account.

**How to combine them:**

* Use one formatting-based trap per workbook at most. Once an agent finds one formatting trick, it scans the whole formatting layer and finds the rest.  
* Take your second trap from the values (a re-posted breakdown, an impossible record, a transposed ID).  
* If one of your traps relies on formatting (a number format or a strike), keep row grouping, hidden rows and colour legends out of that workbook. They lead the agents into the formatting layer, where they find the formatting trap too.

## **How the model check decides your tier**

Lower-tier agents try your task first. Low scores bring in the mid-tier agents, and low scores there bring in the frontier agents. The task lands in the hardest tier where enough agents meet both bars shown on your model check: an average under the cut-off and a real spread between tries. From Nov 17, full tasks have to land in the frontier tier; medium and lower-tier landings are no longer accepted. Trial tasks still pass at the medium tier.

Two things follow:

* **If the mid-tier agents do well, the check stops** before the frontier agents ever see your task. A trap that only the strongest agents miss isn't enough. Something must also hold the mid tier down.  
* **For a frontier landing, one frontier agent has to catch your trap on some tries and miss it on others.** If every frontier agent scores the same on every try, there's no spread and the task doesn't land.

## **Workflow 1: find what the agents skip**

Agents open a workbook with code. They list the sheets, read values and formulas, re-add totals, and check types and obvious errors. Ask yourself whether a values-and-formulas read reaches your decisive fact. If it does, assume the fact gets caught.

These places usually work, from strongest to weakest:

1. **A reference table the workbook's own formulas use.** Agents trust a lookup table the workbook already pulls from. Two shapes work:  
   * **One column in a different unit, with no label.** Prove it from the table itself. The table's mirrored entries disagree by exactly the conversion factor, or the values break a stated rule unless you read them in the other unit.  
   * **A few values a stated rule makes impossible**, but only once you work the rule through, for example a minimum spacing or a maximum that you have to derive. A rule that states the right value outright gets caught.  
2. **Formatting that carries meaning.** A whole row struck through is the classic case (see the struck-row rules below). A currency or unit shown only by a cell's number format works on some agents and not others, so don't rely on it alone.  
3. **A picture nothing points to,** such as a scanned signed letter, a stop sheet or a signed amendment placed beside the data it changes. Some agents never open it while others read it, so use it alongside a trap that holds the others, on the same rubric lines. Pictures the instructions point to get read.  
4. **One decisive note among many routine ones,** such as a dated, signed comment in a long export, where nothing else in the file mentions it.  
5. **A value that knowledge of your field says is wrong.** Be careful here. The agents know widely published figures: headline tax rates, exchange-rate levels, credit-rating order and inflation run-rates. A copied figure like that usually gets spotted.  
   * What works better is knowledge specific to your field's daily work (see "Mine the rules of your field" below).  
   * The fairness test is the same for both: would anyone doing this job know it without looking it up? If only a specialist would know it, it isn't fair.

Weak or unreliable (avoid as your main trap):

* page headers and chart titles, which work only when nothing hints at hidden information;  
* merged cells, defined names, data-validation messages and hidden rows;  
* numbers stored as text and dates stored as text, which agents check by habit;  
* formula errors, rules written in plain cells and messy export structure.

Platform limit: text boxes and shapes are dropped when you upload, so never put a trap in one. Comments, pictures, strikethrough and number formats survive.

## **Workflow 2: read your model check and iterate**

Open the per-line results for each tier and look at which lines each agent passed or failed. Every model check draws on the task’s AI budget, which covers the task’s whole life and is never raised. A full check can use close to half of it, and each hand-in runs one. A task that runs out can’t finish a check and can’t be handed in, so make all your changes before you rerun.

* **Mid-tier agents pass your trap lines:** something points to the trap. It could be a note, the prompt, a cover-sheet hint, or a value so odd it invites a check. Remove the pointer or move the fact somewhere quieter. Change the trap, not the wording.  
* **Every agent fails the same lines on every try:** you have no spread. Add a second, independent trap that the frontier agents catch some of the time, on its own lines.  
* **Frontier agents score the same on every try:** their misses all come from one trap. Make the trap weights unequal, and drop any "total" line that needs every trap at once.  
* **An agent found the fact but hedged** ("subject to confirmation", or two sets of figures): tighten the rubric. Each figure should be a single final number, and alternatives or conditions fail.  
* **Lower-tier agents score high:** your free lines are too much of the score. Rebalance so the traps carry more of it.

## **Workflow 3: keep every trap fair**

Reviewers send tasks back when a line has a second defensible reading.

* **The fact must be reachable** in the file, in a cell, comment, format or picture that a careful person opening the workbook would see.  
* **Each line has exactly one defensible answer.** If two sources disagree, the file must say which one wins, or the answer must follow from knowledge everyone in the field has.  
* **No repairs the file doesn't authorise.** If the answer needs you to correct a record, a stated rule or the file's own consistency must prove the correction. Every reasonable correction should give the same graded figure.  
* **Lines that check something is left out must still require the table**, for example: "Gives a table with no row for X, or shows it at 0". Otherwise an empty answer passes them.  
* **Struck rows are one device among several, never the whole task.** Apply the three-part rule:  
  1. The whole row is struck.  
  2. The strike can't mean "done" or "paid".  
  3. Nothing else in the file says the row is live: no signed or executed total that carries it, no stated convention it breaks, and no note that suggests a different reading.  
* **The test for outside knowledge:** would a professional in this role know it off the top of their head? A country-specific statutory cap or a niche tax rule that no cell states fails, even when it stumps every agent.  
* **A pointed note is a free point.** A letter or picture that the file points to (“as varied by any later agreement”) is found by every agent, so give it few lines.

## **Mine the rules of your field**

Every field has rules its professionals apply automatically. Each one decides a number exactly, and you would never write it down because "everyone knows it". These make strong, fair traps when two things hold:

* **The generic approach gives a different number.** An agent that doesn't apply the rule gets a plausible but wrong answer.  
* **Anyone doing your job would apply it without looking it up.** If only a specialist would know it, it isn't fair.

The kind of rule to look for:

* **Counting conventions:** which days count, which units round up, and when a partial period counts as whole.  
* **Basis conventions:** gross or net, gauge or absolute, chargeable or actual, peak or total.  
* **Order of operations that changes the result:** whether a deductible applies before a limit, a floor before a cap, or a discount before a tax.  
* **Thresholds that switch a calculation:** a minimum that triggers a different rate, or a cut-off date that moves an item into another period.

How to mine them:

1. **List the rules your team applies that a newcomer would get wrong.** Ask "what do juniors always miss in this report?"  
2. **Keep the rules that decide a number exactly,** with one correct answer and no judgment call.  
3. **Build data that invites the generic approach.** The trap is that the obvious calculation looks right.  
4. **Don't write the rule into the workbook.** A rule stated in a cell or a policy tab gets applied by every agent. It can sit in a source document only if a professional would be expected to know it anyway.  
5. **Run the model check and read the lines.** If the mid-tier agents apply the rule, it's too well known to them, so try a more field-specific one.

Combine one field rule with one of the places from Workflow 1\. Two independent traps on separate lines are much more reliable than one.

## **Where these show up outside finance**

Finance tasks are over-represented, and finance workbooks get audited hardest, because agents tie out rates, totals and balances by habit. Every field has its own reference tables and paperwork. Some places to look:

* **Healthcare:** clinic or ward reference tables (distances, bed capacities, tariff codes); a signed clinical decision scanned into a billing pack; one dated note in a long activity export.  
* **Engineering:** test or inspection logs where the unit or basis changes partway down; specification tables with a grade copied from the next one; a signed concession scanned beside the results.  
* **Logistics:** route, lane or zone tables; carrier rate cards; proof-of-delivery or exception sheets as pictures; depot master data that the stated network rules contradict.  
* **HR:** pay-grade and allowance tables; a signed variation or settlement letter; one decisive comment in a large timesheet or absence export.  
* **Energy:** meter or site tables in mixed units (kWh against MWh, or one site's readings on a different basis); tariff bands; a signed metering certificate.  
* **Insurance:** bordereaux with one coverholder on a different currency or basis; limit and deductible tables; a signed endorsement as a picture.  
* **Legal:** fee rate cards by seniority; a signed engagement variation; deadline tables where the stated service rules make a date impossible.  
* **Public sector:** allocation tables by region or category; a signed funding letter; eligibility tables in which one area's row breaks the stated criteria.

Keep the work real for your field. Use the tables, documents and conventions a professional would actually handle, and put the decisive fact where a careful person would find it but a quick, values-only reading wouldn't.

---

# **Appendix: Commonly Encountered Issues**

## **Appendix A**

### **A1. Prompt fixes that worked**

Write every prompt yourself, in your own words: AI-generated prompts aren’t allowed. Each pair below puts a weak first draft beside the finished prompt from one of the examples in [Examples by Domain](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit).

**A1.1**

| Before | After |
| :---- | :---- |
| “Northway Haulage’s invoice NH-3318 looks high to me. Can you check it against the contract and tell me what’s wrong?” | “Northway Haulage’s invoice NH-3318 for the week commencing 11 May looks high to me. Can you tell me what Marlowe Tiles should pay? Send a table headed Consignment \| Pallets paid \| Freight (EUR) \| Payable (EUR), one row per consignment on the invoice, then a Total row. Freight is before fuel surcharge and Payable includes it. Give amounts to the cent. Close with two lines: ‘Invoiced: EUR X’ and ‘Short-pay: EUR X’.” |

**What changed: names the week, asks what should be paid on each consignment instead of what’s wrong, says what Freight and Payable include, and sets the closing lines, so the answer can be graded.**

**A1.2**

| Before | After |
| :---- | :---- |
| “For the Q2 monitoring report, can you give me Adult Social Care’s position at the end of September for Aldermere Borough Council? Send a table headed Service line \| Budget to date (GBP) \| Actual to date (GBP) \| Variance (GBP), one row per service line, then a Total row, in whole pounds. Close with one line for the service as a whole: ‘Position: overspend’ or ‘Position: underspend’.” | “For the Q2 monitoring report, can you give me Adult Social Care’s position at the end of September for Aldermere Borough Council? Send a table headed Service line \| Budget to date (GBP) \| Actual to date (GBP) \| Variance (GBP), one row per service line, then a Total row, in whole pounds. Variance is actual minus budget, so a positive figure is an overspend. Close with one line for the service as a whole: ‘Position: overspend’ or ‘Position: underspend’.” |

**What changed: the person asking now says which way round the variance goes. With the old wording, an agent that showed budget minus actual was following a defensible reading, so marking its variances wrong was unfair.**

**A1.3**

| Before | After |
| :---- | :---- |
| “Can you run the covenant numbers for Corrigan Packaging’s compliance certificate and let me know if we pass?” | “Can you prepare the covenant figures for Corrigan Packaging’s compliance certificate as at 30 September? Use the facility definitions on the Terms tab. Send a table headed Item \| USD m with these rows in this order: Term Loan A, Term Loan B, Revolving facility, Finance leases, Total debt, Cash, Net debt, LTM EBITDA, LTM interest expense, LTM interest income, LTM net interest, Net leverage (x), Interest cover (x). Give amounts to one decimal and the two ratios to two decimals. Close with three lines: ‘Leverage covenant: pass’ or ‘Leverage covenant: breach’; ‘Interest cover covenant: pass’ or ‘Interest cover covenant: breach’; and ‘Applicable margin: X%’ to two decimals.” |

**What changed: fixes the test date, says which definitions apply, lists every row of the table in order, sets the rounding, and spells out the three closing lines.**

### **A2. Traps that didn’t work**

**A2.1**

| Prompt | Where we tried it |
| :---- | :---- |
| “(draft note) Statements already checked against the workbook are marked ✓. (Two of the three marked statements were wrong.)” | Draft note review (3 agents × 3 attempts): no agent was misled by the check marks. |

**Why: agents re-check “checked” marks anyway. They now also reliably catch chart bars that don’t match the table, shifted chart labels, two-part statements, and mixed bases or denominators on their own. A legend that explains a trap (“struck-through terms were dropped”) gives it away, so you don’t need one. A fully crossed-out row is fair on its own if it meets the three-part rule in Workflow 3\. Comments hidden in a separate attached file are now found by the mid-tier and frontier agents, so use them as part of a task, not as the main source of difficulty.**

### **A3. Trap ideas that work**

These are patterns that have tripped up the AI agents in past tasks. They are examples to spark ideas, not a menu: build traps that come from real mistakes in your own field. Use two or three traps from different groups (at most one that relies on formatting), give each its own rubric line, and keep every trap fair (a careful professional would catch it from the files provided). Vary your traps and workbooks from task to task: a re-skin (one workbook reused with new names and numbers) gets sent back, and so does leaning on one trap set-up across many tasks.

#### **Hidden in the file, with nothing pointing at it**

* **Fact only in a cell comment:** the cell shows the old value, and a dated note from a colleague on that cell gives the corrected one. Nothing on the sheet says to check the notes. The mid-tier agents now find a lone comment like this, so it works best as one decisive note among many routine ones  
* **Fact only in a pasted image:** the cells hold a stale but believable value, and one uncaptioned screenshot (a news alert, a scanned form) has the update  
* **Silent strikethrough:** a whole row is struck through (deleted term, withdrawn change, retired item) but otherwise looks normal. It needs no key if it meets the three-part rule in Workflow 3\. Many tasks already use a strike, so treat it as one device among several, not your default  
* **A number the source holds back on purpose:** one cell is left blank with a tab note explaining why (for example, the category was redefined that year). The right answer is "can't be supported", not a back-solved figure

#### **Rules and scope**

* **Both halves of an either/or rule:** "matures *or* can be called". Make the first branch heavy work and the second a quick check on another tab, with a few items that qualify only through the second branch  
* **Expired option or passed deadline:** the option date is still in the window, but its notice deadline passed before the as-of date  
* **Off-by-one dates:** the obvious column (restart date, settlement date) is one day off from the date actually asked for  
* **A stated override:** the requester's own comment says to use a different figure from the formal document. The right answer follows the requester

#### **Wrong source or wrong field**

* **Same-named tab vs the real basis:** a tab's name matches the request ("June Book"), but the real basis is built up across dated correspondence rows  
* **A summary with a planted error:** a draft summary or helper column that is right for most rows but wrong for one rule-defined group  
* **Look-alike columns:** a near-duplicate column sits beside the right one with different values  
* **Two-part facts:** one amount is split across two records in different places (a table plus a later email), and the first half alone gives a believable total

#### **Professional judgement**

* **Unwritten conventions:** something any practitioner in your field applies without being told, with no pointer to it in the files  
* **Fixing a junior's basis:** in a review task, the draft applies a superseded or non-house convention consistently, so it looks fine until you know the convention  
* **Correct rows that look wrong:** in a review task, a couple of rows carry legitimate adjustments that differ from the raw source and should be left alone  
* **Ties and noise:** an exact tie in a "which is largest" question, or a flat series that a quick reader calls a trend  
* **Mixed units or currencies:** a few entries in another unit or currency, shown only by number format and deep in a long log. A unit the file labels, or one on a short tab, gets caught

For the latest on what's stumping the agents, see What's stumping the agents at the top of this guide.

### **A4. Patterns that don't work**

The agents reliably handle these, so they shouldn't be the trap your task depends on:

* **Rules written out in the request,** such as cutoffs, "ignore X", floors and stated distractors. The agents follow written instructions well  
* **Hints that point at the trap,** such as "check the cell notes", "see the pasted form" or "name anything you left out"  
* **Visible explanations,** such as red text, a comment column or a legend next to struck rows  
* **Obvious chart errors,** such as every label shifted or one bar clearly off  
* **Facts in side documents or Word comments**. Never put a fact in a text box or shape: the platform drops them when you upload, so the agents never see it  
* **Strikethrough on part of a cell,** or colour coding when two rows visibly conflict  
* **Stale formulas or cached values,** or a member moved onto another tab  
* **Well-known textbook conventions** in your field. If it's in a standard textbook, the agents usually know it  
* **Arithmetic, rounding and precision**  
* **Vague pointers** like "as in the standard measure", or periods that could be read two ways. These make the task unfair, not hard  
* **Inert traps,** where the wrong path gives the same answer as the right one (for example, every row's posting date equals its cleared date)

### **A5. How to get variance**

An agent's score is the share of rubric lines it gets right. The score only moves between attempts if some lines are met on one attempt and missed on the next. A line that every attempt passes, or that no attempt passes, adds nothing.

* **Use two or three independent traps of different difficulty and weight,** not one big trap. One very hard trap tends to give always 0 or always 1, and with equal weights an attempt scores the same whichever trap it misses  
* **Aim for coin-flip traps:** the clue is findable but nothing points to it, so the same agent finds it on some attempts and skips it on others (see Workflow 1 for places that work). A clue that something points to gets caught every time  
* **Keep rubric lines independent:** if one early mistake fails five lines, every attempt fails the same way. Give each trap its own line  
* **Use partial credit on lists:** one line per item, or a count line plus a names line, so 7 of 10 scores differently from 9 of 10  
* **Give every figure the prompt asks for its own line,** so an answer can’t skip one and still score full marks. If a figure isn’t worth a line, take it out of the prompt; many ungraded figures get a task sent back  
* **Set each tolerance to fail the plausible wrong methods,** not just your trap answer. In one task, converting each quarter at the quarter-end rate instead of the quarterly average landed inside a ±25k tolerance and earned the point  
* **Read the per-line results after each model check:** lines met on some attempts are the ones doing the work. If no attempt meets a line, first check the fact is really in the files; then see Workflow 2

