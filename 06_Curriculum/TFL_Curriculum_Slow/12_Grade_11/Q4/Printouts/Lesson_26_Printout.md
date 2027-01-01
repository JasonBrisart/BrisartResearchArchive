# Lesson 26 Printout — Can the Weights Be Recovered?
**Grade 11** · Measurement and Rivals · **Quarter 4** · **50 minutes**

Name: ______  Date: ______

## Opening problem

Two teams (invented) were given Dataset A and asked for the weights of the hidden weighted sum.

> Team North: ‘0.5, 0.3, 0.2. Check row 1: 0.5×4 + 0.3×6 + 0.2×6 = 2.0 + 1.8 + 1.2 = 5.0. It fits.’
> Team South: ‘0.5, 0.5, 0. Check row 1: 0.5×4 + 0.5×6 + 0 = 2.0 + 3.0 = 5.0. It fits.’

**Dataset A** (produced by a weighted sum with no constant term; weights hidden)

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 4 | 6 | 6 | 5.0 |
| 2 | 2 | 8 | 8 | 5.0 |
| 3 | 6 | 2 | 2 | 4.0 |
| 4 | 8 | 4 | 4 | 6.0 |

One team must be wrong. Which? Check both sets on all four rows.

## Key idea

- Classroom model (Convention 1 — a classroom convention, not a manuscript value): `F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)`, 0–10 scales. Core 2.5 names "relative integration weights" but gives no numbers; its compact form "is offered only as a notational summary of what the preceding subsections already state in full."
- **Identifiable (parameter):** a parameter is identifiable from a dataset if only one value of it fits the data.
- If two inputs are equal in every row, the data see only the **sum** of their weights.
- E(t) gets no weight in integration: "Affective state is deliberately absent from this relation" (Core 2.5); affect "does not alter integration weighting" (Core 2.3). But the second Core 2.1 table says "The current state reflects the best available integration of input, memory, simulation, and affect." (source tension 1; the course follows 2.3 and 2.5).
- In the Lantern studies F(t) is never recorded. These datasets are model exercises.

## Worked example — Dataset B

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 6 | 0 | 0 | 3.0 |
| 2 | 0 | 0 | 5 | 1.0 |
| 3 | 2 | 4 | 6 | 3.4 |

Row 1: 6·wI = 3.0 → wI = 0.5. Row 2: 5·wS = 1.0 → wS = 0.2. Row 3: 1.0 + 4·wM + 1.2 = 3.4 → wM = 0.3. Each weight has one value: all identifiable.

**Non-example:** ‘0.5/0.3/0.2 fits Dataset A, so those are the weights.’ One set fitting is not only one set fitting.

## Practice — Dataset A

| Candidate set (wI/wM/wS) | Row 1 | Row 2 | Row 3 | Row 4 | Fits? |
|---|---|---|---|---|---|
| 0.5 / 0.3 / 0.2 | | | | | |
| 0.5 / 0.5 / 0 | | | | | |
| 0.5 / 0.1 / 0.4 | | | | | |

Rewrite the model for these data: F = ____ · Input + ____ · Minfo

| What the data fix | What they cannot fix | One row that would fix it |
|---|---|---|
| | | |

**Dataset C** (two more rows from the same hidden model, with E(t) added)

| Row | Input | Minfo | Sim | E | F |
|---|---|---|---|---|---|
| 1 | 6 | 2 | 2 | 1 | 4.0 |
| 2 | 6 | 2 | 2 | 9 | 4.0 |

What weight do these rows give E? Can they confirm Core 2.3? Why or why not?

________________________________________________

## On your own — Dataset D (a different hidden weighted sum)

| Row | Input | Minfo | Sim | F |
|---|---|---|---|---|
| 1 | 2 | 6 | 2 | 3.2 |
| 2 | 8 | 0 | 8 | 5.6 |
| 3 | 4 | 10 | 4 | 5.8 |

(a) Which two columns move together? (b) What is identifiable? Show the working. (c) Give two weight sets that both fit all three rows. (d) Write one row that would make every weight identifiable.

## Exit ticket

1. Rows (Input, Minfo, Sim, F) = (10, 0, 0, 5.0) and (0, 4, 4, 2.0), from a hidden weighted sum. What is identifiable, and what is not?

   ________________________________________________

2. Finish the sentence: *A model that fits the data perfectly …*

   ________________________________________________
