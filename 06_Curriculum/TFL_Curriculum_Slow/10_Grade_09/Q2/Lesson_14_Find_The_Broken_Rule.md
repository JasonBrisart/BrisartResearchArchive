# Lesson 14 — Find the Broken Rule
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | Where does a flawed trace break the rules, and which rule exactly? |
| **By the end** | Students audit a four-cycle trace row by row, mark each rule break with the rule (T1, T2 or T3) and the Core passage behind it, distinguish a rule break from a value that is wrong only because an earlier row was wrong, and leave alone a step that looks odd but follows the rules; they say which breaks are against a Core statement and which are against a classroom convention. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions |
| **Before** | [Lesson 13 — Tracing Five Cycles](Lesson_13_Tracing_Five_Cycles.md) |
| **After** | [Lesson 15 — Repair and Re-run](Lesson_15_Repair_And_Rerun.md) |
| **Student material** | [Printout](Printouts/Lesson_14_Printout.md) · [Homework](Homework/Lesson_14_Homework.md) |
| **Materials** | Printout (tracing rules card, Ines's trace, the audit table, Kit's trace); two colours of pen (one for rule breaks, one for "follows from an earlier error") |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 13 built traces. Today students read someone else's trace as an auditor. An audit has a stricter standard than "this looks wrong": every flagged cell must name the rule it breaks and the passage behind the rule. And an auditor must tell two kinds of wrong cell apart:

- a **rule break**: the row does something T1, T2 or T3 forbids;
- a **value that follows from an earlier error**: the row applies the rules correctly, but to a number that was already wrong.

Only the first is a new error. Marking the second as a new error double-counts. (Lesson 15 names this kind of downstream damage and measures it.)

The rules and the passages behind them:

| Rule | What it forbids | Passage behind it | Core commitment or classroom convention? |
|---|---|---|---|
| T1 | `E(t)` in the F line, in any form | Core 2.5: "Affective state is deliberately absent from this relation."; Core 2.3: it "does not contribute representational content to the integrated state and does not alter integration weighting." | The exclusion of `E(t)` is a Core commitment; the weighted-sum form is a convention |
| T2 | Keeping a simulation when `E(t)` < 5, or releasing it when `E(t)` ≥ 5; rounding on persistence | Core 2.5: "Persistence of Sim(t) into the next cycle depends on E(t)" | That persistence depends on `E(t)` is Core; the value 5, the release rule and the rounding are conventions |
| T3 | Any extra term | Core 3.4 (closure; Lesson 9) | Core commitment |

The last column matters. Breaking T1 or T3 goes against something the Core states. Breaking T2 by releasing at `E(t)` = 6 goes against our convention (5); under a different classroom threshold, say 7, releasing at 6 would be right. Both are errors in a trace that declares threshold 5, but they are errors of different kinds.

**The misunderstanding this lesson prevents:** "Every wrong-looking number is its own mistake." Errors propagate; an auditor finds the row where the rules were broken.

## Opening Problem (7 minutes)

On the board (also on the printout):

> One row of a trace (weights 0.5, 0.3, 0.2; threshold 5; classroom conventions):
> `Input` = 6, `Minfo` = 4, `Sim` = 5, `E` = 9.
> The student wrote: F = 3.0 + 1.2 + 1.0 + 0.9 = 6.1, so `Sim(t+1)` = 5.
> Is anything wrong? If so, which rule?

Students work alone (2 minutes), then pairs.

- *"0.9 is 0.1 × E, so E got into F."* Correct: T1 break. Correct F = 3.0 + 1.2 + 1.0 = 5.2.
- *"Sim(t+1) should be 6 because F is 6.1."* Ask: what is `E(t)`? 9, at least 5, so the simulation persists at 5. The persistence decision was right. Only the F is wrong.
- *"Nothing, it's just a bit higher."* Ask: where does 0.9 come from? None of the three contributions is 0.9.

Close: "One break, one right decision, in the same row. Today we audit a whole trace and name every break precisely."

## Mini-Lesson (11 minutes)

Script:

> An audit has three moves per row. One: recompute F with T1 from the row's own `Sim(t)`. Two: check the persist-or-release decision with T2. Three: look for any extra term (T3).

> If a row's numbers are wrong but the row followed the rules from a wrong starting `Sim`, it is not a new break. Mark it in your second colour: *follows from an earlier error*.

> For each break, write the rule and the passage. T1: Core 2.5 and 2.3. T2: Core 2.5's persistence rule, with our convention of 5. T3: Core 3.4.

### Worked example

Ines's trace (invented). Pier 3; scale 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now". Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 5 (classroom conventions).

| Cycle | Input | Minfo | Sim | E | Ines's working | Ines's F | Ines's decision | Ines's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 6 | 5 | 8 | 2.0 + 1.8 + 1.0 | 4.8 | persist | 5 |
| 2 | 5 | 6 | 5 | 4 | 2.5 + 1.8 + 1.0 + 0.1·4 | 5.7 | release | 6 |
| 3 | 8 | 6 | 6 | 6 | 4.0 + 1.8 + 1.2 | 7.0 | release | 7 |
| 4 | 8 | 5 | 7 | 2 | 4.0 + 1.5 + 1.4 + 0.5 (for luck) | 7.4 | — | — |

Audit of rows 1 and 2, worked:

- **Row 1.** T1: 0.5·4 + 0.3·6 + 0.2·5 = 2.0 + 1.8 + 1.0 = 4.8. Matches. T2: `E(1)` = 8 ≥ 5, persist, `Sim(2)` = 5. Matches. T3: nothing extra. **No break.**
- **Row 2.** T1: 0.5·5 + 0.3·6 + 0.2·5 = 2.5 + 1.8 + 1.0 = 5.3. Ines added 0.1·`E(2)` = 0.4, giving 5.7. **Break of T1**: `E(t)` entered the F line. Behind it: Core 2.5, "Affective state is deliberately absent from this relation." T2 decision: `E(2)` = 4 < 5, release. Her *decision* is right; but she rounded her wrong F (5.7 → 6). The correct release gives `Sim(3)` = 5.3 rounded = 5. Her `Sim(3)` = 6 follows from the T1 break; it is not a second break.

### Non-example

An auditor writes beside row 4: *7.4 looks too high, so something's wrong here.*

This looks like auditing but names no rule and no passage, and it could not tell a reader whether row 4 broke a rule or inherited a wrong `Sim`. (In fact row 4 does both: it has its own T3 break and also inherits `Sim(4)` = 7 from earlier.) An audit entry must say which rule, where, and why.

## Workshop (20 minutes)

### Guided practice

Rows 3 and 4 together. Audit table columns: *Row · Recomputed F from the row's own Sim · Rule break? (T1/T2/T3) · Passage · Values that follow from an earlier error*.

- **Row 3.** Ines's `Sim(3)` = 6 (inherited). Recompute from her row: 4.0 + 1.8 + 1.2 = 7.0, which matches her F; no T1 break in this row. T2: `E(3)` = 6 ≥ 5, so the simulation must persist: `Sim(4)` = `Sim(3)`. Ines released. **Break of T2**: Core 2.5's persistence rule with the classroom threshold 5 (at or above 5, the simulation persists). Mark in the second colour: her `Sim(3)` = 6 and F = 7.0 follow from the row-2 error (correct values would be `Sim(3)` = 5, F = 6.8).
- **Row 4.** Ines's working has "+ 0.5 (for luck)". **Break of T3**: an extra term; closure, Core 3.4. Also in the second colour: `Sim(4)` = 7 follows from the row-3 break (and the row-2 break before it).

Summary the class should reach: three rule breaks (row 2 T1, row 3 T2, row 4 T3), plus several values that follow from earlier errors. Ask: which breaks go against a Core statement? (Row 2, T1, and row 4, T3.) Which goes against our convention? (Row 3, T2: releasing at 6 is wrong only because our threshold is 5.)

### Independent application

Kit's trace (invented), the same Pier 3 scale. Weights (0.4, 0.3, 0.3), threshold 5, `Sim(1)` = 3 (classroom conventions).

| Cycle | Input | Minfo | Sim | E | Kit's working | Kit's F | Kit's decision | Kit's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 4 | 3 | 6 | 2.4 + 1.2 + 0.9 | 4.5 | persist | 3 |
| 2 | 7 | 5 | 3 | 5 | 2.8 + 1.5 + 0.9 | 5.2 | release (5 is not above 5) | 5 |
| 3 | 9 | 5 | 5 | 2 | 3.6 + 1.5 + 1.5 | 6.6 | release | 7 |
| 4 | 9 | 6 | 7 | 2 | 3.6 + 1.8 + 2.1 + 0.4 (ferry company's reputation) | 7.9 | — | — |

Students audit every row alone. Expected answers:

| Row | Rule break? | Passage | Follows from an earlier error |
|---|---|---|---|
| 1 | None. F = 4.5 is right, and persisting without rounding is right (`E(1)` = 6 ≥ 5; rounding happens only on release). | — | — |
| 2 | **T2**: `E(2)` = 5 is *at* the threshold, so the simulation persists; `Sim(3)` should be 3. | Core 2.5 persistence rule; threshold 5 "at or above" (convention) | — |
| 3 | None in this row: F = 6.6 is right for `Sim(3)` = 5, and release at `E(3)` = 2 is right. | — | `Sim(3)` = 5, F = 6.6 and `Sim(4)` = 7 (correct: `Sim(3)` = 3, F = 6.0, `Sim(4)` = 6) |
| 4 | **T3**: "+ 0.4 (ferry company's reputation)" is an extra term. | Core 3.4 (closure) | `Sim(4)` = 7 (correct: 6) |

Planted trap: row 1. Students who mark "4.5 should be rounded to 5" have rounded on persistence; T2 rounds only on release.

## Discussion (8 minutes)

1. *Which of Ines's breaks would still be breaks if the class chose a threshold of 7 instead of 5?*
   *Expected reasoning:* The T1 break (row 2) and the T3 break (row 4) would remain: they go against Core 2.5 and Core 3.4, which no convention changes. The row-3 release at `E(3)` = 6 would become *correct* under threshold 7. Strong answers conclude that T2 breaks are judged against the trace's declared convention, while T1 and T3 breaks are judged against the Core. Common wrong answer: "All three are equally wrong." Respond: equally wrong in this trace, but for different reasons.

2. *Kit's reputation term: could it have been absorbed instead of added?*
   *Expected reasoning:* A long-standing view that the ferry company is reliable fits the belief prior (Lesson 10). But the belief prior constrains retrieval and simulation across cycles (Core 2.4); it is not an argument of integration, so absorbing it still gives it no term in the F line. Its influence, if any, would show in how `Minfo(t)` and `Sim(t)` are coded. Common wrong answer: "Absorb it, so add it as a fourth term." Respond: absorption means using what is already declared; a fourth term is an addition, and the belief prior has no term in the F line at all.

3. *Why mark "follows from an earlier error" in a different colour instead of just circling everything wrong?*
   *Expected reasoning:* So that the auditor finds the cause, not every symptom; fixing the cause will fix the symptoms. It also stops double-penalising. This prepares Lesson 15. Common wrong answer: "A wrong number is a wrong number." Respond: if you repaired only the circled rows that follow from an earlier error, would the trace be right? (No: the cause would still be there.)

## Exit and Close (4 minutes)

**Exit ticket**

1. A row has `E(t)` = 5 and the student wrote "release". Rule broken? Correct decision?
2. A row's working is 1.5 + 2.4 + 1.2 + 0.7 where 0.7 = 0.1·`E(t)`. Rule broken and passage?
3. A row's F is wrong, but recomputing from the row's own `Sim(t)` gives the same F the student wrote. Is this row's F a T1 break?

**Answers**

1. T2; at the threshold the simulation persists, so `Sim(t+1)` = `Sim(t)`.
2. T1; Core 2.5 "Affective state is deliberately absent from this relation." (Core 2.3 also acceptable.)
3. No; F follows T1 from the row's own `Sim(t)`, so the wrong value follows from an earlier error (a wrong `Sim(t)` carried in). The row could still break T2 if its persist-or-release decision is wrong; check that separately.

Close: "You found the breaks. Next lesson you repair a new flawed trace, measure how far each break travels, and discover that fixing one break can leave the final answer exactly where it was."

## Support and extension

**Support.** Provide a three-box checklist strip per row: *T1: recompute F from this row's Sim — same? / T2: E ≥ 5? persist : release — same? / T3: any extra term?* Students tick or cross each box before writing anything. Let them first audit only rows 1–2 of Kit's trace, then add rows 3–4.

**Extension.** Design a four-row trace (weights 0.5, 0.3, 0.2; threshold 5) with exactly one rule break whose effect never reaches the final F. Explain why the break does not travel. (Hint: a T1 break in a row whose `E(t)` is at least 5 changes that row's F but not the next `Sim`.)

## Homework notes

The homework ([Homework](Homework/Lesson_14_Homework.md)) audits Tove's trace of an invented case: Ansel at the Harbour Town tram stop, expecting the tram. Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 4. Rows (Input, Minfo, E): (3, 6, 7), (6, 6, 2), (7, 7, 3), (8, 7, 6). Tove's values: F 4.1, 5.2, 6.6, 7.4; `Sim(t+1)` 4, 5, 5.

- **Task 1 (3 points; 1 per break, rule and location both needed).** Row 2: Tove used `E(2)` = 2 in place of `Sim(2)` = 4 (working 3.0 + 1.8 + 0.4), a **T1** break (Core 2.5). Row 3: `E(3)` = 3 < 5 but she kept the simulation, a **T2** break. Row 4: "+ 0.3 for the crowd at the stop", a **T3** break (Core 3.4).
- **Task 2 (1 point).** Any one inherited value with its correct value: row 3's `Sim` = 5 (correct 6), row 3's F = 6.6 (correct 6.8), or row 4's `Sim` = 5 (correct 7). The correct final F, for reference, is 4.0 + 2.1 + 1.4 = 7.5.
- **Task 3 (1 point).** The crowd is something at the stop that Ansel can see and hear, so it belongs in how `Input(t)` is coded (absorbed into `Input(t)`), not as a fourth term.
