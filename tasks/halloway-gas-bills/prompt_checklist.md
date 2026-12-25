# What the Instruction (prompt) has to cover — write it in your own words

1. Who you are and why: Corrin's November 2026 gas bills arrived and you don't want them approved until you know what each site should really have cost.
2. The job: rebuild November yourself from the meter reads and the Corrin contract, for **every site on the Corrin contract** (do not list the sites by code — the solver has to find them).
3. Where the answer goes: a table with exactly these headings: `Site | Volume (m³) | Energy (kWh) | Energy charge (£) | Net charge (£)`, one row per site.
4. Units and rounding:
   - volume = what the meter recorded, in cubic metres, before any correction factor, to two decimals;
   - kWh as whole numbers;
   - pounds to the penny;
   - net charge = energy charge plus standing charge, before CCL and VAT.
5. Two lines under the table, worded exactly:
   - `Total net charge: £X`
   - `Overcharged by Corrin: £X` = the sum of the differences on the sites where Corrin's invoice is higher than your figure.
6. Do NOT mention: strikethrough, number formats, meter multipliers, sub-meters, supply start dates, swapped dates, LDZ/CV choice, imperial meters, rollover, or any other trap.
