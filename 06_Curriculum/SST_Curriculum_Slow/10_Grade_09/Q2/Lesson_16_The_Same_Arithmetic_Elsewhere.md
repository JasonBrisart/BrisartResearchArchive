# Lesson 16 — The Same Arithmetic Elsewhere
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | If the B.2 rule fits bakery and weather records, what does a good fit on social records show? |
| **By the end** | Students run the B.2 update on two non-social records, relabel the symbols for each, and write a bounded statement saying what a well-fitting table shows (the rule tracks the record under the stated conventions) and what it does not show (that an internal identity simulation exists or produced the record). |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.2 Loop Dynamics; SST 6.0 Final Synthesis (read as a claim) |
| **Before** | [Lesson 15 — Changing the Learning Rate](Lesson_15_Changing_The_Learning_Rate.md) |
| **After** | [Lesson 17 — Observed, Inferred or Unmeasured](../Q3/Lesson_17_Observed_Inferred_Or_Unmeasured.md) |
| **Student material** | [Printout](Printouts/Lesson_16_Printout.md) · [Homework](Homework/Lesson_16_Homework.md) · [Q2 Project — A Worked Loop Notebook](Project/Q2_Project.md) (due after this lesson) |
| **Materials** | Printout (relabelling table, Marrow Lane Bakery table, Brightwater weather station table, Pell Run 1 table from Lesson 14, SST 6.0 quotation, "shows / does not show" frame, exit ticket) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

S_{t+1} = S_t + α·ε_t is a general rule for correcting a forecast by a fraction of its last error. Nothing in the arithmetic is about people. A shop can use it to forecast demand; a weather station can use it to forecast temperature. If the same rule, with the same α, produces a table that tracks a bakery's sales as neatly as it tracks Pell's coded feedback, then a neat-looking social table cannot by itself be evidence that an *identity simulation* is doing the work. The numbers show what the rule computes; the meaning of S_t ("Internal identity simulation at time t", SST Appendix B.1) is something SST adds.

Term taught today:

- **fit** — A model fits a record when its computed predictions come close to the record's observed values; fit alone does not show which mechanism produced the record.

SST 6.0 makes a measurement claim: "identity coherence can be measured by tracking emotional prediction accuracy, feedback congruence, and simulation stability across contexts" (SST 6.0). Read it as a claim the manuscript makes, not as something shown. Today's lesson gives students one reason to be careful with it: prediction accuracy, in the sense of small errors in a table like ours, is produced by the same rule whether or not anything about identity is involved.

**What a fit can show here:** under the stated conventions (f(S) = S, α = 0.5, the coding scale) the B.2 rule's predictions moved toward the record's values. **What it cannot show:** that the record was produced by an identity simulation, that SST's mechanism is right, or that any rival account is wrong. Quarter 3 (Lesson 19) turns this into a method: rival explanations and observations that tell them apart.

**The misunderstanding this lesson prevents (M6):** "a model that fits the numbers proves SST's mechanism." Correct arithmetic feels like confirmation; the bakery shows it is not.

## Opening Problem (7 minutes)

On the board, the Pell Run 1 table from Lesson 14 with the column headings covered (only numbers showing):

| t | ? | ? | ? | ? | ? | ? |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |

Ask: "Without the headings, could you tell whether this table is about a radio host, a bakery or a thermostat?" (2 minutes in pairs, 5 whole class.)

Likely answers and what to do:
- "No: it's just numbers." Strong. Ask: then where does the "identity" part of the table live? (In the headings and in what we say the symbols mean.)
- "Yes, the −2 looks like a feedback code." Point out that −2 could be a temperature difference or "2 loaves too many". Scale is a convention.
- "It must be social because the errors shrink like a person learning." Write it on the board; the Workshop tests it on a bakery.

## Mini-Lesson (11 minutes)

Script:

> Here is the rule with new labels. In a bakery, S_t is the number of loaves the manager plans to bake on day t, F_t is the number of loaves customers actually asked for, ε_t is demand minus the plan, and α says what fraction of the shortfall the manager adds the next day. Same formula, same α = 0.5, same four lines.
>
> If a table fits, ask two questions every time. One: what does the fit show? Two: what would be equally true if the record came from a bakery?

### Worked example

Marrow Lane Bakery (invented). The manager plans 40 loaves of the seeded loaf for day 1. Customers ask for 52 every day that week. Each day she adds half the shortfall to the next day's plan (α = 0.5; she uses the plan as the forecast, so F̂_t = S_t).

Relabelling (printed in the printout):

| Symbol | Pell's record | Marrow Lane Bakery |
|---|---|---|
| S_t | internal identity simulation (SST Appendix B.1) | loaves planned for day t |
| F̂_t | predicted feedback, = S_t under f(S) = S | loaves forecast, = plan |
| F_t | archivist's feedback code | loaves customers asked for |
| ε_t | feedback minus prediction | demand minus forecast (shortfall) |
| α | learning rate, 0.5 (classroom convention) | fraction of shortfall added, 0.5 (manager's rule) |

| t (day) | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 40 | 40 | 52 | 12 | 6 | 46 |
| 2 | 46 | 46 | 52 | 6 | 3 | 49 |
| 3 | 49 | 49 | 52 | 3 | 1.5 | 50.5 |
| 4 | 50.5 | 50.5 | 52 | 1.5 | 0.75 | 51.25 |

Answer: forecasts 46, 49, 50.5, 51.25 for days 2–5; errors 12, 6, 3, 1.5. In this run the error halves each day while demand stays at 52, exactly the pattern of Pell's weeks 3–5. (Half-loaves are a feature of the rule; a real manager would round. That is another reminder that the rule, not the bakery, made the numbers.)

### Non-example

A bakery newsletter (invented): "The forecasts fit demand so well that the manager's plan clearly has a personality that learns what customers think of it." The table fits, but the newsletter reads mechanism into it: nothing in the numbers shows a personality or customers' opinions of the plan. Students should see the same move in "Pell's errors shrank, so his identity simulation synchronized with his listeners": it is the bakery claim with different nouns.

## Workshop (20 minutes)

### Guided practice

Brightwater weather station (invented). The station's simple forecaster predicts the afternoon high for a coastal week. Day 1 forecast: 10 °C. Observed highs: 18, 18, 18, 14 °C. Rule: next forecast = forecast + 0.5 × (observed − forecast).

Relabel first (printout table: *Symbol · Weather station meaning*): S_t = forecast for day t; F_t = observed high; ε_t = observed minus forecast; α = 0.5.

Then fill the table together:

| t (day) | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 10 | 10 | 18 | 8 | 4 | 14 |
| 2 | 14 | 14 | 18 | 4 | 2 | 16 |
| 3 | 16 | 16 | 18 | 2 | 1 | 17 |
| 4 | 17 | 17 | 14 | −3 | −1.5 | 15.5 |

Frame: "While the observed high stayed at ___, the error ___. When it changed at day ___, the error ___." Expected: while the high stayed at 18 the error halved (8, 4, 2); when it dropped to 14 on day 4 the error changed sign (−3). Point out: this is the same shape as Pell's Run 1, where the feedback switched at week 3.

### Independent application

Put Pell's Run 1 table (Lesson 14) beside the bakery and weather tables.

Tasks: (a) For each of the three tables, write the errors in order and say what happens to their size while the observed value stays the same. (b) Complete the frame: "The fit of Pell's table shows ___. It does not show ___, because ___." (c) Name one thing that is true of Pell's record and not of the bakery's, that SST would need in order to say Pell's table is about an identity simulation.

Expected answers: (a) Pell: −2, −1 (F = 0), then 0.5, 0.25, 0.125 (F = 1): sizes halve while F holds. Bakery: 12, 6, 3, 1.5: halve. Weather: 8, 4, 2 then −3: halve while the high holds, change when it changes. (b) "The fit of Pell's table shows that, with f(S) = S and α = 0.5 (classroom conventions), the B.2 rule's predictions moved toward the archivist's codes. It does not show that an internal identity simulation produced Pell's record, or that SST's mechanism is right, because the same rule with the same α fits a bakery and a weather station equally well, where no identity simulation is involved." (c) Accept any of: the record is about a person in a social role; F is an emotional response of other people; the manuscript says S_t is an "Internal identity simulation". Strong answers add that these are features of the *interpretation*, not of the numbers, so they would need evidence beyond the table (a Quarter 3 question).

## Discussion (8 minutes)

1. SST 6.0 says identity coherence "can be measured by tracking emotional prediction accuracy, feedback congruence, and simulation stability across contexts". Ask: after today, what would you want to know before accepting a measurement like that?
   *Expected reasoning:* Strong: what is being predicted, on what scale, with which f and α, and what else besides an identity simulation could produce accurate predictions (habit, a simple forecasting rule, the coder's own habits). Prediction accuracy can be high in a bakery.
   *Common wrong answer:* "Nothing; it's in the manuscript."
   *Response:* It is a claim in 6.0; the manuscript reports no study that measured it (Lesson 8).
2. "If the B.2 rule fitted Pell's record *badly*, would that count against SST?"
   *Expected reasoning:* Strong: not on its own either; a bad fit might come from our conventions (f, α, the scale, the coder) rather than from SST's idea, and B.2 does not fix any of those. Good and bad fits are both results about the rule-plus-conventions.
   *Common wrong answer:* "Yes, it would disprove SST."
   *Response:* Which part failed, SST's idea or our choice of α = 0.5? Lesson 15 showed α alone changes everything.
3. "Is it a weakness of SST that its formula also works for bread?"
   *Expected reasoning:* Strong: not necessarily. Many theories use general mathematics; what matters is what the theory adds to the formula and how that addition could be checked. The weakness would be treating the formula's fit as if it checked the addition. Accept a reasoned answer either way; a well-argued criticism of SST earns the same credit as a defence.
   *Common wrong answer:* "Yes, so SST is just about bread."
   *Response:* The formula is shared; ask what SST says the numbers stand for (B.1's "Internal identity simulation at time t") and how that claim, not the formula, could be checked.

## Exit and Close (4 minutes)

**Exit ticket**
1. Marrow Lane, rye loaf: plan 20, demand 28 each day, α = 0.5. Give the forecasts for days 2 and 3.
2. Which of these does a well-fitting B.2 table on Pell's record show? (A) The rule's predictions moved toward the codes under our conventions. (B) Pell has an internal identity simulation.
3. In the bakery table, what does S_t stand for?

**Answers**
1. Day 1: ε = 8, forecast day 2 = 24; day 2: ε = 4, forecast day 3 = 26. 2. A. 3. The loaves planned (forecast) for day t.

Close: "This quarter we learned to read the symbols, compute errors, refuse bad subtractions, declare f and α, and run the rule. We also found its limit: a fitting table does not show what produced the record. Next quarter asks what a record can show: which parts of the loop anyone actually observed." The Q2 Project is due now; the Q2 Test (50 minutes) follows in its own period.

## Support and extension

- **Support:** the relabelling table is printed with the Pell column filled; students fill only the bakery and weather columns, one symbol at a time, before computing.
- **Support:** for the bounded statement, give the "shows / does not show / because" frame with a word bank: *rule, conventions, f(S) = S, α, predictions, codes, mechanism, identity simulation, bakery*.
- **Extension:** Design a fourth, non-social record (for example a library's weekly book-return forecast) on which the B.2 rule with α = 0.5 would fit *badly* for four steps. Give the numbers, compute the errors, and explain what feature of the record defeats the rule (for example, observed values that swing up and down each week, so each correction is chasing last week's value).

## Homework notes

Homework: Fallow Street Bike Workshop (invented); inner-tube stock. The workshop orders 30 tubes for week 1; customers use 22 each week; α = 0.5 ("order next week = this week's order + half of (used − ordered)").

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 30 | 30 | 22 | −8 | −4 | 26 |
| 2 | 26 | 26 | 22 | −4 | −2 | 24 |
| 3 | 24 | 24 | 22 | −2 | −1 | 23 |

- Task 1 (2 points): the table (1 for rows 1–2, 1 for row 3; error carried forward).
- Task 2 (1 point): relabelling: S_t = tubes ordered for week t (the forecast); F_t = tubes used in week t; ε_t = used minus ordered.
- Task 3 (2 points): the identical-looking social table shows that the rule's predictions moved toward the codes under the stated conventions (1); it does not show an identity simulation or SST's mechanism, because the same rule fits the tube orders where no identity is involved (1). No credit for "so SST is wrong" or "so SST is right".
