# Lesson 26 — Can the Weights Be Recovered?
**Grade 11** · Measurement and Rivals · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | If a classroom model fits the data, do we know its weights? |
| **By the end** | Students solve for the weights of a weighted-sum classroom model from rows that separate the inputs, show that two or more weight sets fit a dataset in which two inputs always move together, say exactly which combination of weights is identifiable, and say why E(t) gets no weight under Core 2.3 and 2.5. |
| **Source** | Core 2.1 Core Variables (both tables); Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 25 — What Can Be Traced?](Lesson_25_What_Can_Be_Traced.md) |
| **After** | [Lesson 27 — How Far the Claim Reaches](Lesson_27_How_Far_The_Claim_Reaches.md) |
| **Student material** | [Printout](Printouts/Lesson_26_Printout.md) · [Homework](Homework/Lesson_26_Homework.md) |
| **Materials** | Printout (the two fitted answers for the Opening problem; Datasets A–D; a fit-check grid; exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Core 2.5 names "relative integration weights" as part of TFL's parameter structure: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window." It gives no numbers and no formula beyond `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`, and it says of that line: "This compact form is offered only as a notational summary of what the preceding subsections already state in full." That is source tension 2 — no numbers anywhere — and it is why the course has always used a labelled classroom model:

`F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)` on 0–10 scales — Convention 1, a classroom convention, not a manuscript value.

Today the model is run backwards. Suppose a dataset was produced by a weighted sum of this form (no constant term) whose weights we do not know. Can we get the weights back from the rows?

**Identifiable (parameter):** a parameter is identifiable from a dataset if only one value of it fits the data.

The answer depends on the rows, not on the fit. If some row isolates an input (the other two are 0), or enough rows vary the inputs independently, each weight has one value. But if two inputs are equal in every row, the data only ever see their *sum*. Then many weight sets fit perfectly, and only the sum is identifiable. A perfect fit is not evidence that you have found *the* weights.

Two more points belong in the same lesson.

- **Affect has no weight.** Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting." Core 2.5: "Affective state is deliberately absent from this relation." So a classroom model of integration has no E term. Source tension 1 returns here: the second table in Core 2.1 says "The current state reflects the best available integration of input, memory, simulation, and affect." Someone who fitted a model and found a weight for E could point to that row; it would still sit against Core 2.3 and 2.5, which are the explicit rule statements, and the first Core 2.1 table marks E(t) "Persistence control only — not an integration input". The course follows 2.3 and 2.5 and discloses the tension.
- **These are model exercises.** In every study this year F(t) is not recorded (Lesson 25, Card B). The datasets below have an F column only because a classroom model produced it. Recovering weights is a way to learn what a fit can and cannot tell you; it is not something any Lantern study could do with its records.

**The misunderstanding this lesson prevents (misconception 7):** "If a model fits the data, its weights are known."

## Opening Problem (7 minutes)

Print the two answers (invented, from another class) on the board. Both teams were given Dataset A (below) and asked for the weights.

> Team North: ‘0.5, 0.3, 0.2. Check row 1: 0.5×4 + 0.3×6 + 0.2×6 = 2.0 + 1.8 + 1.2 = 5.0. It fits.’
> Team South: ‘0.5, 0.5, 0. Check row 1: 0.5×4 + 0.5×6 + 0 = 2.0 + 3.0 = 5.0. It fits.’

**Dataset A** (produced by a weighted sum; weights hidden)

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 4 | 6 | 6 | 5.0 |
| 2 | 2 | 8 | 8 | 5.0 |
| 3 | 6 | 2 | 2 | 4.0 |
| 4 | 8 | 4 | 4 | 6.0 |

Ask: *One team must be wrong. Which?* Pairs check both sets on all four rows.

Expected: both sets fit every row (Team North: 5.0, 5.0, 4.0, 6.0; Team South: 2.0 + 3.0 = 5.0, 1.0 + 4.0 = 5.0, 3.0 + 1.0 = 4.0, 4.0 + 2.0 = 6.0). Neither team made an arithmetic error.

What to do with answers:
- *‘North is right, those are the course weights.’* The course weights are a convention we chose; the question was what *these data* say. The data cannot prefer one.
- *‘Then the data are broken.’* Ask what is special about the Minfo and Sim columns. Someone will see that they are equal in every row. Leave the question open for the Mini-Lesson.

## Mini-Lesson (11 minutes)

Script: *A weighted sum adds up weight times input. If Minfo and Sim are always equal, then wM·Minfo + wS·Sim is always (wM + wS)·Minfo. The data see the sum of the two weights, never the split. So any split with the right sum fits — North's, South's, and infinitely many others. A weight is identifiable only if one value fits. To recover each weight you need rows where the inputs do not move together; the easiest are rows that switch two inputs off.*

Write the definition of *identifiable (parameter)* on the board.

### Worked example

**Dataset B** (same hidden weighted sum, new rows)

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 6 | 0 | 0 | 3.0 |
| 2 | 0 | 0 | 5 | 1.0 |
| 3 | 2 | 4 | 6 | 3.4 |

1. Row 1 has only Input: 6·wI = 3.0, so wI = 0.5.
2. Row 2 has only Sim: 5·wS = 1.0, so wS = 0.2.
3. Row 3: 0.5×2 + 4·wM + 0.2×6 = 3.4 → 1.0 + 4·wM + 1.2 = 3.4 → 4·wM = 1.2 → wM = 0.3.
4. Each weight has exactly one value that fits: all three are identifiable from Dataset B. The hidden model was the Convention 1 classroom model.

Point out: Dataset B settles Team North versus Team South (South's wS = 0 fails row 2: 0 ≠ 1.0). The rows did the work, not the quality of the fit.

### Non-example

*‘Dataset A: 0.5/0.3/0.2 fits all four rows, so the weights are 0.5, 0.3 and 0.2.’*

The fit is real; the conclusion is not. Showing that one set fits is not showing that only one set fits. Team South's set fits too, and so does 0.5/0.1/0.4 (row 1: 2.0 + 0.6 + 2.4 = 5.0; row 3: 3.0 + 0.2 + 0.8 = 4.0). What Dataset A supports is: wI = 0.5, and wM + wS = 0.5; the split is not identifiable.

## Workshop (20 minutes)

### Guided practice

Dataset A, together. Printout grid headings: *candidate set · row 1 · row 2 · row 3 · row 4 · fits?*, then *what the data fix · what they cannot fix · one row that would fix it*.

1. Check the three candidate sets 0.5/0.3/0.2, 0.5/0.5/0 and 0.5/0.1/0.4 on all four rows (all fit: 5.0, 5.0, 4.0, 6.0).
2. Rewrite the model for these data: F = wI·Input + (wM + wS)·Minfo.
3. Solve with two rows. Rows 3 and 2: 6·wI + 2·(wM + wS) = 4.0 and 2·wI + 8·(wM + wS) = 5.0. From the first, wI = (4.0 − 2s)/6 with s = wM + wS; substituting, 2(4.0 − 2s)/6 + 8s = 5.0 → 8 − 4s + 48s = 30 → s = 0.5, and wI = 0.5. Rows 1 and 4 check.
4. Identifiable: wI = 0.5 and the sum wM + wS = 0.5. Not identifiable: wM and wS separately.
5. A row that would fix it: any row with Minfo ≠ Sim, for example (0, 0, 5) or (0, 10, 0).

Then **Dataset C**, briefly. A column for E(t) is added to two rows the hidden model produced:

| Row | Input | Minfo | Sim | E | F |
|---|---|---|---|---|---|
| 1 | 6 | 2 | 2 | 1 | 4.0 |
| 2 | 6 | 2 | 2 | 9 | 4.0 |

E changes from 1 to 9 and F does not move. In these rows the fitted weight for E is 0. That is what Core 2.3 and 2.5 require of integration. Say plainly: the rows came from a classroom model that has no E term, so they obey the Core; they cannot confirm it. Then ask the tension-1 question: *which Core passage could someone cite if a fit had given E a weight?* (The second Core 2.1 table: "The current state reflects the best available integration of input, memory, simulation, and affect.") The course reads 2.3 and 2.5 as the rule.

### Independent application

**Dataset D** (a different hidden weighted sum of the same form)

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 2 | 6 | 2 | 3.2 |
| 2 | 8 | 0 | 8 | 5.6 |
| 3 | 4 | 10 | 4 | 5.8 |

Students: (a) say which two columns move together; (b) find what is identifiable; (c) give two weight sets that both fit all three rows; (d) write one row that would make every weight identifiable.

Expected answers:
- (a) Input and Sim are equal in every row, so F = (wI + wS)·Input + wM·Minfo.
- (b) Row 2: 8·(wI + wS) = 5.6, so wI + wS = 0.7. Row 1: 2×0.7 + 6·wM = 3.2 → 6·wM = 1.8 → wM = 0.3. Row 3 checks: 4×0.7 + 10×0.3 = 2.8 + 3.0 = 5.8. Identifiable: wM = 0.3 and wI + wS = 0.7.
- (c) Any two with wM = 0.3 and wI + wS = 0.7, for example 0.5/0.3/0.2 and 0.7/0.3/0 (row 1: 1.4 + 1.8 = 3.2; row 2: 5.6; row 3: 2.8 + 3.0 = 5.8), or 0.3/0.3/0.4.
- (d) Any row with Input ≠ Sim, for example (10, 0, 0) or (0, 0, 5).

## Discussion (8 minutes)

1. *Could Calder Street Lab recover integration weights from the Lantern records?*

   *Expected reasoning:* Not with its records. F(t) is not recorded in any Lantern study (Lesson 25, Card B), and our datasets had an F column only because a classroom model produced it. Core 2.5 names weights but gives no numbers or form, so even the weighted sum is our choice (Convention 1).

   *Common wrong answer:* ‘Yes, use the persistence runs as F.’

   *Response:* A persistence run counts how long a written prediction recurs — a record of Sim(t) over windows, governed by E(t) (Core 2.5's second relation). It is not the integrated state. Using it as F would mix the two relations Core 2.5 keeps apart.

2. *If we add the rule that the three weights must sum to 1, does Dataset A become identifiable?*

   *Expected reasoning:* No. wI = 0.5 already, so the rule only says wM + wS = 0.5 — which the data already said. Any split still fits.

   *Common wrong answer:* ‘Yes, a constraint always pins things down.’

   *Response:* Ask them to write two weight sets that satisfy the rule and fit all rows (0.5/0.3/0.2 and 0.5/0.5/0). A constraint helps only if it says something the data do not.

3. *Dataset C gave E a weight of 0. Is that evidence for Core 2.3?*

   *Expected reasoning:* No. The rows were produced by a classroom model with no E term; a model built to follow the Core cannot test it. It shows only what a fit would look like if E had no weight.

   *Common wrong answer:* ‘Yes, the data show affect doesn't enter integration.’

   *Response:* Ask where the F column came from. Then ask what result would have been possible: none other, given how the rows were made.

## Exit and Close (4 minutes)

**Exit ticket**
1. Rows (Input, Minfo, Sim, F) = (10, 0, 0, 5.0) and (0, 4, 4, 2.0), from a hidden weighted sum. What is identifiable, and what is not?
2. Finish the sentence: *A model that fits the data perfectly …*

**Answers**
1. wI = 0.5 (row 1); wM + wS = 0.5 (row 2: 4·(wM + wS) = 2.0); wM and wS separately are not identifiable because Minfo = Sim in the only row that contains them.
2. … may still leave its weights unknown, if more than one set of weights fits equally well.

Close: *A good fit told us less than we thought. Next lesson asks the same question about conclusions: a good result — how far can it reach?*

## Support and extension

- **Support:** for students stuck on the algebra, start with Dataset B only and the prompt *find a row where two inputs are 0*. For Dataset A, give the rewritten form F = wI·Input + s·Minfo with s = wM + wS and ask them to find wI and s.
- **Extension:** write a four-row dataset from the Convention 1 model in which *no* single row isolates an input but all three weights are still identifiable (for example, rows (2, 4, 6), (6, 2, 0), (0, 6, 4), (4, 4, 4)). Show the solution, then change one row so the weights stop being identifiable and explain why.

## Homework notes

The homework uses the Pelling Street classroom model (invented, weights hidden).

- **Task 1 (3 points):** rows (5, 0, 0, 3.0), (0, 0, 10, 3.0), (2, 10, 0, 2.2). wI = 3.0/5 = 0.6 (1); wS = 3.0/10 = 0.3 (1); 0.6×2 + 10·wM = 2.2 → wM = 0.1 (1). Error carried forward on wM.
- **Task 2 (1 point):** a second dataset with Sim = 0 in every row: (4, 2, 0, 2.6), (0, 6, 0, 0.6). wI = 0.6 and wM = 0.1 fit; wS is not identifiable because Sim is 0 in every row, so any value of wS fits (both parts needed for the point).
- **Task 3 (1 point):** two rows identical except E = 2 and E = 8, both F = 3.4. In these rows E gets no weight, which is what Core 2.3 and 2.5 require; the rows came from a classroom model and cannot confirm the Core (both parts needed).
