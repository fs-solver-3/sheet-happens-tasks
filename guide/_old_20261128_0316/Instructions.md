**Project Sheet Happens Expert Instructions**

| Read this first: what isn't allowed Prompts written with AI. Write every prompt yourself, in your own words. AI can help with the workbook, formulas, golden answer and rubric, as long as you say so in your AI-use note and check every figure yourself. Repeating a recipe. Every task needs its own scenario, workbook structure and kinds of traps. Handing in tasks that repeat the same build and the same kinds of traps with new names and numbers isn't allowed. Sharing or reusing work. Don't share templates, prompts, workbooks or build scripts with other experts, and don't hand in anything someone else built. One account per person. Inaccurate AI-use notes. Your AI-use note, and any note you leave on the AI-writing check, must say exactly how you used AI. Tasks that break these rules will be rejected and won't be paid, and we may remove you from the project.Note: admins spotcheck the approval queue, and problematic tasks might get sent back from the approval queue.  |
| :---- |

**Companion docs.** These instructions cover the rules and how to build a task. Read them with:

* [Examples by Domain](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit): a full worked example for each of the 12 domains, each with a workbook to download. Read the one for your domain before you build.  
* [Failure-Mode Guide](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit): what’s stumping the agents right now, and Appendix A (prompt fixes, trap ideas, patterns to avoid and how to get variance).  
* [Data Studio Guide](https://docs.google.com/document/d/1klNYOLBPXMJ17e5lVLbkz5huQnz4yK22ZwhLSX-pHsk/edit): how to build and edit your workbook in Data Studio.

# **Overview** 

**Welcome to Project Sheet Happens**  
We’re excited to work with you\! You'll be helping us build realistic spreadsheet tasks, drawn from your own field, that push the limits of frontier AI agents. In this project, you’ll build a working Excel workbook, a short request from a colleague or manager, a golden answer and a grading rubric; AI agents then try to complete the request inside a sandbox.

We are collecting tasks across 12 domains: **finance, healthcare, engineering, manufacturing, insurance, real estate, legal, HR, agriculture, energy, logistics and public sector**. Build tasks in the domain(s) where you have real working experience, around the kinds of files people in that field actually use.

The skill being tested and taught is careful professional work: following a request’s inclusion rules exactly, reading every source the workbook offers (cell comments, formatting, images and supporting tabs), and not trusting a summary that answers a slightly different question.

💡Study [an example first](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.0). Open the example for your field in [Examples by Domain](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.0), download its workbook and solve it yourself before you build: find the traps in the file, then check your answer against the golden answer and the rubric. Each example is a full-size task, and solving one should take a professional 45 to 90 minutes of checking tab against tab and comment against cell. This is the care we are looking for.

**Onboarding Checklist**  
Before submitting your first task, make sure you have:

1. Joined our \#project-sheet-happens [channel](https://experts.afterquery.com/chat)  
2. Joined [Project Sheet Happens](https://experts.afterquery.com/projects/sheet-happens) as an expert on the AfterQuery platform   
3. **Read this whole instruction document before getting started**

After you’ve completed those steps, you’ll be able to make submissions of the tasks in this project on our platform [here](https://experts.afterquery.com/projects/sheet-happens).

**Payment**

* You’ll be paid per ACCEPTED task (acceptance criteria below). From Nov 17, we only accept tasks that stump the strongest (frontier) agents, paid \$350 each. We no longer accept tasks that only stump the stronger (mid-tier) or standard agents. Frontier bonus: if 5 or more of your tasks in one week (Monday to Sunday, PT) are accepted at the frontier tier, each of those tasks earns an extra \$50.  
  * High-quality tasks take about 2-3 hours to make  
  * Domain-specific failure mode bonus: an extra \$50 for each new failure mode that comes from your field, paid when the first task that uses it is accepted. The trap has to turn on a rule, convention or standard from your field that a model gets wrong when it takes the numbers at face value; where the fact sits (a struck row, a number format, a picture, a comment) doesn’t make it domain-specific. It has to be deterministic: the file states the rule or names the standard, and applying it gives one objectively correct answer that can’t be argued another way. DM Nathan the task ID and a line on the failure mode, or ask before you build it to check it’s new.  
  * Other bonuses, and promotion to senior expert/reviewer, based on performance  
* Payments are sent for all accepted tasks via Stripe every Friday

**Working Expectations**

* You have 72 hours from when you're added to the project to submit your first task  
  * *If you are unable to, you will be offboarded*  
    * Under special circumstances, *you may be given a discretionary extension*

**Questions**  
If you have any questions, message us in the Project Sheet Happens channel. We’re here to help. We look forward to seeing your submissions\!

# **Task Requirements**  {#task-requirements}

**Please review these thoroughly to get a sense of the tasks we’re looking for.**

## **1\. Complexity Checks**

- [ ] **Analytical:** Your task must chain at least 3 steps across at least 2 tabs or sources (AT LEAST one lookup step and one reasoning step) \- *anything less will not stump a frontier model\!*  
  * Lookup steps: finding the right row or record, reading cell comments, formatting, images, logs and supporting tabs, etc.  
  * Reasoning steps: unit or currency conversion, applying inclusion, eligibility or timing rules, recalculating a total or ratio, reconciling a draft or report to the workbook, repairing a formula, etc.  
- [ ] **Hard:** Your task must be such that a professional takes 45–90 minutes to solve it  
  * The answer should hinge on AT LEAST two silent traps that a careful professional catches and a rushed one misses (see [Appendix A3 of the Failure-Mode Guide](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit#heading=h.ib6pdosqdayl) for trap ideas, A4 for what to avoid and A5 for variance)  
- [ ] **Not contrived: Avoid puzzle‑only gimmicks (filler tabs, tiny fonts, misleading file names, missing facts) and maintain task fairness**; please maintain authenticity, *or else you will be offboarded*

💡**How do we know if a task is good?** A careful human gets it fully right, while a quick reader who only checks the obvious tab gets most items right but misses one or two things that matter.

## **2\. [Technical Constraints](#2.-technical-constraints)** {#2.-technical-constraints}

* **How your task is accepted.** Your task is tried by AI agents in up to three groups. Each agent attempts it three times (five when its average lands close to a cut-off), and a judge scores every attempt against your rubric. Each stronger group only runs once the group before it is stumped:  
  * **Standard agents (3 agents, always run first): if they can solve your task, the check stops here and the task is too easy. We no longer accept tasks at this level. The stronger agents run only if at least two of the three standard agents each average below 0.5.**  
  * **Stronger (mid-tier) agents (2 agents): your task lands at Medium if both agents vary (a spread of more than 0.1 across their own attempts) and both average below 0.7. From Nov 17, Medium tasks are no longer accepted or paid**  
  * **Strongest (frontier) agents (3 agents, run only if both stronger agents average below 0.6): your task lands at Frontier if at least one of the three varies (a spread of more than 0.1 across its own attempts) and averages below 0.7. Paid \$350, plus the frontier bonus (see Payment)**  
  * Variance is checked per agent: the agent whose scores vary has to be the same one that averages under the bar. One agent varying while a different agent scores low is not enough  
  * Only tasks that land at Frontier are accepted and paid (see Payment). A task that lands below Frontier is sent back and can’t be accepted  
  * Every agent runs at its highest reasoning level. A full pass on some attempts is fine, as long as these conditions hold  
  * Aim for at least one graded item that the strongest agents miss on most attempts, for a reason a careful professional would catch (see [Appendix A3 of the Failure-Mode Guide](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit#heading=h.ib6pdosqdayl) for trap ideas)  
* **Your scores must vary.** If every attempt gets the same score, the task can’t be accepted, even if the average looks right, because the agents learn from the difference between their better and worse attempts. See [Appendix A5 of the Failure-Mode Guide](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit#heading=h.8prt1563tpmm) for how to build variance in  
* Each attempt is scored by an LLM judge against your rubric (see 4\. Rubric)  
  * A task where every agent scores 0 is usually broken or unfair, not hard  
  * Agents work in a sandbox with Python, LibreOffice and OCR, and see only the files you provide

  These are difficult task requirements to satisfy, and we anticipate that it will take a few tries to understand what a high-quality, accepted task looks like. Our advice is to be patient, and develop a grasp of what the agents are bad at (their “failure modes”) through every task you submit. **As a general rule, start from a realistic request and build the traps in from the beginning, rather than bolting them on afterwards.**

# 

# **Task Creation Instructions**

Every task has these parts: the labels, the workbook, the prompt, the golden answer, the traps, your steps (the expert annotation), the rubric and the trap test answer. You build them in the Desk on the platform, on your own or with the Data Studio assistant, which can draft and check parts for you. Read the [Data Studio guide](https://docs.google.com/document/d/1klNYOLBPXMJ17e5lVLbkz5huQnz4yK22ZwhLSX-pHsk/edit) before you use it. Your job is the judgement: a realistic request, well-placed traps, and checking everything the assistant produces. The prompt must always be your own writing. The sections below cover each part. 

## **1\. Workbook and Sources**

For this project, you will build the workbook (and any supporting files) the agent receives. It should be the kind of file people in your field actually work in, and that is not just financial models: systems of record (a claims register, a patient census, a lease or asset register), workflow spreadsheets (a case tracker, a shift roster, a shipment log, a permit tracker) and models (a budget, a schedule, a rate or capacity model) all count.

**Building the workbook with the assistant.** In the Desk, the Data Studio assistant can draft the workbook from your materials (screenshots of real-looking files, emails and notes, sample tables, and a description of each tab and how the tabs link); you then check and correct what it produces. You can also build the workbook in Excel and import it, and you must do that when your traps use cell comments, struck-through rows, pictures or hidden rows, which the assistant can't create. Either way, you are responsible for every value in it.

Your materials must satisfy the following requirements:

- [ ] It must look and behave like a real working file from your field, using synthetic or publicly available data (i.e. 10Ks, 10Qs for finance-related workbooks)  
  * Never use confidential client, patient or employer data, or invent facts about a real organization (note, you don’t have to anonymize names taken from public sources).   
  * It must be a working file (a model, tracker, register or log), not a static table  
  * Formulas must be live and recalculate without errors, and charts and images must survive your edits  
- [ ] Every fact the answer needs must be in the materials  
  * This includes facts that live only in a cell comment, a struck-through row, an image or a supporting file in the spreadsheet. State any case-specific convention (e.g. “count only claims reported after the policy start date”) somewhere the agent can find it

  **Please make sure your workbook passes the recalculation check on the platform before writing the request.**

💡The best tasks come from a workbook that looks like a real working file from your field: several tabs, notes, a log, comments from colleagues (e.g. a hospital’s bed-management tracker with admission logs, an insurer’s claims register with adjuster notes, a construction schedule with change orders, or a deal team’s debt schedule). A thin workbook with one table will not meet the task requirements, no matter how clever the request. Silent traps hide naturally in realistic files (i.e. conflicting information that would require a prompt to clarify, information stored across two tabs, multiple versions of the same table, etc.), so build the file first and the traps will follow.

## **2\. Prompt**

This is the core of your task design. **Please put substantial thought into this,** as it largely determines the quality and difficulty of your task. Your prompt must satisfy the following requirements:

- [ ] It must read like a real email or message from a colleague, manager or client in your field (e.g. a VP, a partner, a charge nurse, a project manager)  
- [ ] It must state the deliverable exactly (table headings, columns and closing lines, or a saved workbook if the task is to fix or update the file)  
- [ ] It must never tell the model where or how to look (e.g. “check the comments on tab X”)  
- [ ] It must be fair; that is, if another expert were to solve your task, they must be able to arrive at the same answer  
  - [ ] Your prompt must be as unambiguous as possible  
    * If the answer depends on an inclusion, timing or classification rule, the rule must be stated in the prompt or the materials. See [Appendix A of the Failure-Mode Guide for examples](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit#heading=h.d8cwjtsc8z5c)  
    * When two sources conflict, the prompt or the materials must say which one wins (e.g. “Sarah’s comment supersedes the term sheet”)  
    * *For any residual rounding ambiguity, use tolerances in the rubric*  
  - [ ] Your solution should not rely on niche knowledge beyond standard practice in your field  
- [ ] **It must not be answerable by copying a number already calculated on a summary tab; if it is, change the question**

💡Be realistic with your prompt design\! Start from a request someone in your field would actually send, then let the traps come from the work. See [Appendix A of the Failure-Mode Guide](https://docs.google.com/document/d/1MlGHhOSPBFeMRFguHXWenZaDcqMUxZc2fT6t9Mi3O4M/edit#heading=h.d8cwjtsc8z5c) for traps that worked and traps that didn’t, or the Definitions Guide for inspiration. This is key to creating a difficult, fair task.

## 

**🚨Please do not use AI to generate your prompts. AI is not good at writing the prompts necessary for this collection; the value comes from your judgement about what a real request looks like. If we flag you, you will be offboarded immediately.**

##  **3\. Golden Answer**

Work out the correct answer yourself, from scratch, using only the inputs in your materials. Never copy it from a formula you are asking the agent to check.

- [ ] The correct answer must be in the exact format the prompt asks for  
- [ ] **Responsible AI use is allowed:** you may use a model to help write formulas or a script that computes the answer, but you must check every figure, and you are accountable for the result  
- [ ] **Avoid your own planted traps:** before submitting, confirm that your golden answer handles every trap correctly (e.g. it uses the fact that lives only in a comment, and ignores the struck-through term)  
- [ ] For numeric answers, note the tolerance you will accept for rounding (e.g. “USD 184.0m, within 0.1”)  
- [ ] Make sure your golden answer scores 100% on your own rubric

**With the assistant:** the Data Studio assistant can draft your golden answer, the method and every figure, from your workbook. Check every figure yourself before you hand in.

## **4\. Rubric**

The rubric is a list of 15–50 binary (yes/no) criteria that together define a correct answer. An LLM judge reads each agent’s final answer (and any files it saves) and marks every criterion as met or not met; the task score is the share of criteria met. So every criterion must be something a judge can check from the answer alone.

**Where criteria come from**

* **The golden answer:** criteria for required figure, row, item or conclusion  
* **Your planted failures:** criteria for traps, checking that the answer avoids it  
* Together, the criteria should test **instruction following** (scope, format, closing lines), **accuracy** (figures, inclusions and exclusions) and, where the prompt asks for them, **stylistic choices** (units, rounding, table layout)

**Best practices**

* **Atomic:** one fact or requirement per criterion  
* On the platform: give each criterion a weight and say whether it comes from your golden answer or a trap (with the trap’s row number). Weights must add up to at least 5, and at least one criterion must be marked must-pass (the one an answer can’t be right without).  
* **Verifiable:** a judge can check it from the answer; give a tolerance for numbers and accept equivalent wording and formats where necessary  
* **Independent:** no criterion depends on another. Avoid chains where one upstream mistake fails five downstream criteria; score the input as its own criterion instead  
* An empty answer should score 0

**Example criteria**

* Good: “States net debt as USD 184.0m (within 0.1).”  
* Good: “States Term Loan B as USD 50.0m, the £40.0m sterling loan converted at 1.25 USD per GBP.”  
* Bad: “Gets the totals right and formats the table correctly.” (two requirements in one, and vague)  
* Bad: “The net leverage is correct given the net debt and LTM EBITDA above.” (depends on other criteria)

**With the assistant:** the Data Studio assistant can draft rubric lines from your golden answer and traps and check them against your prompt. You decide what each line checks and how strict it is, and you verify every line.

💡Quick QA before you submit: write three answers yourself (a correct one, an empty one, and one that falls for your trap) and check that the rubric scores them 1, 0 and somewhere in between.

## **5\. Expert Annotation**

This encodes the **optimal solution** to the task, consisting of numbered steps showing how a careful professional actually solves it.

On the platform this is two parts. Your steps: one row per step, with the step number, kind (lookup or calculation), location (sheet and cell) and detail. Traps: one row per trap, with description, wrong\_answer, evidence\_location, trap\_family, trap\_answer\_channel and trap\_plant\_recipe. Evidence locations must name exact cells (at most 25), e.g. 'Debt schedule'\!D9, not a whole row or sheet. Trap family and “where the evidence lives” must use the exact codes the platform lists. Trap family: wrong-source, decoy-value, excluded-candidate, hidden-member, non-cell-fact, unit-or-basis, withheld-figure, either-or-rule, aggregation, formula-semantics, dirty-data, hidden-state, superseded-content or format-and-other. Where the evidence lives: cell-value, formula-text, cell-comment, header-comment, hidden-row-col, filtered-row, embedded-image, image-only-sheet, pasted-email, defined-name, number-format-masked, colour-as-rule, footnote-cell, pasted-web-page, hidden-sheet or supporting-file. Any other wording shows as “to fix” and keeps Your steps locked.

Each step must either be:

* One lookup, with its exact location (sheet name and cell, the comment, or the image)  
* One reasoning

For each trap (if applicable), also record:

* What the trap is, and why a person could plausibly fall for it  
  * The wrong answer it causes  
  * Where the evidence that resolves it lives (sheet and cell, comment, log, image or prompt)  
* **🚨It should be granular enough such that another expert following your annotation can easily arrive at the same answer. If we cannot reproduce your golden answer using your annotation, it will be rejected.**

  **This is the most important part of the task in terms of quality. Please ensure your expert annotation is indeed the optimal solution, with exact cell references and clearly explained steps.**

**Example: Your steps and Traps, filled in ([Finance example in Examples by Domain](https://docs.google.com/document/d/1X7HhyeAISrbQHclT936hjMl3OIuhOcmmFOvBS37_Vk4/edit?tab=t.5r67629xp5f4), covenant test)**

**Your steps** (an excerpt; the platform numbers the rows, you fill Kind, Where and What you found)

* lookup · 'Debt schedule'\!D8:D11 · Term Loan A 150.0, Term Loan B £40.0m (the format on D9), revolving facility 12.0, finance leases 6.0.  
* calculation · 'Debt schedule'\!D9, 'Terms'\!B14 · Term Loan B \= 40.0 x 1.25 \= USD 50.0m.  
* calculation · 'Debt schedule'\!D8:D11 · Total debt \= 150.0 \+ 50.0 \+ 12.0 \+ 6.0 \= 218.0.  
* calculation · 'Cash'\!C12, 'Terms'\!B8 · Net debt \= 218.0 \- 34.0 \= 184.0.  
* lookup · 'P\&L'\!C20:G20 · Quarters 17.0, 15.0, 16.0 and 14.0. G20 is \=SUM(D20:F20), so it leaves out Q4 2025\.  
* calculation · 'P\&L'\!C20:F20 · LTM EBITDA \= 17.0 \+ 15.0 \+ 16.0 \+ 14.0 \= 62.0.  
* calculation · 'Terms'\!B10 · Leverage \= 184.0 / 62.0 \= 2.97x, within the 3.00x maximum. Pass.

**Traps** (both rows)

**Trap 1**

* What the trap is: Term Loan B is drawn in sterling, and only the number format shows it.  
* Tempting wrong answer: Takes 40.0 as dollars: Term Loan B 40.0, total debt 208.0, net debt 174.0.  
* Where the evidence sits: 'Debt schedule'\!D9 (value 40.0, shown as £40.0m); 'Terms'\!B14 (1.25 USD per GBP).  
* Family: unit-or-basis  
* Where the evidence lives: number-format-masked  
* How it's planted: Typed 40 and gave that one cell a custom £ format. The column heading says only "Drawn (m)".

**Trap 2**

* What the trap is: The cell labelled LTM EBITDA adds three quarters, not four.  
* Tempting wrong answer: Takes the labelled cell: LTM EBITDA 45.0 and interest cover 3.63x; with Trap 1's net debt, leverage 3.87x, both covenants "breach" and margin 4.00%.  
* Where the evidence sits: 'P\&L'\!G20 (=SUM(D20:F20)); quarters in 'P\&L'\!C20:F20; 'Terms'\!B5.  
* Family: formula-semantics  
* Where the evidence lives: formula-text  
* How it's planted: Left the range one column short, as happens when a quarter is rolled forward. The value still looks plausible, and the interest rows beside it sum all four quarters.

Each trap also needs at least one rubric line linked to it, or the hand-in check blocks the task.

##  **6\. Submission Gates**

### **6.1 Pre-submission Gates**

1. **Recalculation Check:** Your workbook recalculates with no error cells, and saved values match the formulas  
2. **Rubric Check:** Your three test answers (correct, empty, and one that falls for your trap) score 1, 0 and partial  
   * Also check that no answers, notes or rubric text appear in the files the agent receives. Since the Oct 29 platform update: the workbook needs at least 3 tabs (no CSV, TSV or TXT uploads); the rubric needs 15–50 lines; the prompt, golden answer and trap test answer must each be under 15,000 characters; the prompt must say what form the answer takes and where it goes; stray spaces, a golden number in the prompt, or a typed number in a total row next to formulas block the hand-in; and before the agents run, a strong agent given your prompt, files and traps must score at least 70% reproducing your golden answer. If a check shows a warning, you can still hand in, but you need to write a short reason for each warning you override, pointing to the cell or rule that settles it. Your reviewer reads it.

### **6.2 Post-submission Gates**

1. **Technical Constraints (see [Task Requirements](#task-requirements))**  
   * Once your task has been successfully submitted, the agents will automatically begin to attempt to solve it. This can take up to two hours, so we **highly recommend submitting more tasks while you wait**  
     * **You can submit a maximum of 3 tasks concurrently while your attempts are being evaluated**  
   * If your task does not satisfy the requirements, it will be sent back to you with the results and the agents’ answers  
2. **Fairness Review (see [Task Requirements](#task-requirements))**  
   * A reviewer reads every agent miss. If a miss is a defensible reading of an ambiguous prompt, the task comes back to you to tighten  
   * Similarly, if a miss is caused by a lack of inputs or unfair rubric, your task will undergo revision

# **Definitions Guide**

**You will be asked to add a “Category” tag to your task. We are starting with four categories, and will add more as we get tasks and feedback from experts in other domains. The examples come from different domains to show the range.**

On the platform’s Labels step (the first step of every task) you’ll fill in these fields, then click Save:

* Domain: the subject area, one of the domains you’re assigned to.  
* Category: one of the four categories below (or Other).  
* Workbook type: Model (inputs flow through formulas to outputs), System-Of-Record (a register or ledger of rows) or Workflow-Spreadsheet (a tracker or checklist people work through).  
* Kind of task: the shape of the answer. Pinpoint-Lookup (one figure), Condition-Enumeration (every item that meets a rule), Structured-Report (several figures in a set layout), Decision-With-Rule, Reconcile or Draft.  
* Main ask: what the solver mostly has to do. Lookup, Enumerate, Filter, Compute, Currency-Convert, Date-Logic, Reconcile, Decide, Draft or Flag-Absence.  
* Where the decisive fact lives: e.g. Cell-Value, Formula-Text, Cell-Comment, Hidden-Row-Col, Filtered-Row, Embedded-Image, Pasted-Email, Hidden-Sheet or Supporting-File.  
* Time spent: hours spent on the task, all parts together.  
* AI use: which AI tools you used and for what, or None.

  **🚨The “examples” below are only meant to be inspiration for the basis of your task design. Please do NOT use them verbatim because they will most likely NOT yield an accepted task.**

| Category | Example |
| :---- | :---- |
| **Extract with Rules**   *Find every record that qualifies under the request’s rules, across several tabs or sources.* |  |
|  | Agriculture: “Can you work out what Aldous Grain owe Pennyfold Farm for the winter wheat they collected in August?” |
|  | Insurance: “List every open claim over \$50k reported more than 90 days ago, excluding any already in subrogation.” |
|  | Real estate: “Which leases expire or have a break option in the next 18 months, and how much annual rent is at risk?” |
|  | Healthcare: “Which patients on this week’s discharge list still have no follow-up booked within 7 days, as the new policy requires?” |
|  | Logistics: “Pull every shipment that missed its delivery window last quarter because of a carrier delay, not a customer change.” |
| **Review a Draft**   *Check a colleague’s draft (a report, summary, page or chart) against the workbook; say what is wrong and give the right figures.* |  |
|  | Engineering: “Before Friday’s review, can you check the graduate’s 28-day cube summary for the Hadleigh Marsh footbridge deck pours against the lab log and the spec?” |
|  | HR: “Before the headcount report goes to the board, check each department total against the HR system export and fix the ones that are wrong.” |
|  | Public sector: “Check the grant spending summary against the ledger and tell me which line items don’t reconcile, with the right figures.” |
|  | Energy: “Review the monthly generation report and correct any plant whose output or capacity factor doesn’t match the meter data.” |
|  | Healthcare: “Check next month’s nurse staffing summary against the roster and flag any unit that falls below its required ratio.” |
| **Scenario or Repair**   *Put new inputs or assumptions through an existing model, schedule or tracker, or fix its formulas and send back a working file.* |  |
|  | Manufacturing: “Pricing review for the P-40 pump is on Tuesday. Can you cost one unit at current standard, and then again on the January rates?” |
|  | Manufacturing: “The capacity model double-counts changeover time; fix it and tell me the new weekly output for each line.” |
|  | Logistics: “Re-run next week’s delivery schedule assuming the Ogden depot closes for two days; which orders miss their window?” |
|  | Agriculture: “Update the irrigation budget for the revised water allocation and tell me which fields go over.” |
|  | Legal: “Update the case budget for the new trial date and tell me which phases now exceed the client’s cap.” |
|  | Engineering: “Re-run the load calculations for the revised floor plan and tell me which beams now exceed their rated capacity.” |
|  | Real estate: “Re-run the rent roll with a 3% cap on CPI increases and tell me the new year-two rental income for each building.” |
| **Model and Project**   *Build a new model, forecast or project plan from the workbook’s data and assumptions, and send back an artifact (tables, jsons, etc.)* |  |
|  | Finance: “Build a three-year cash flow projection for the new store from the cost and sales assumptions tab, and tell me when it breaks even.” |
|  | Healthcare: “Project next quarter’s bed demand by ward from the last two years of admissions, and tell me which weeks we run over capacity.” |
|  | Engineering: “Build the schedule and cost model for the bridge retrofit from the contractor bids and phase list; when does it finish and what does it cost?” |
|  | HR: “Model next year’s salary cost by department if we move to the new pay bands and make the planned hires.” |
|  | Energy: “Build a 20-year payback model for the rooftop solar proposal from the installer quotes and tariff sheet.” |

