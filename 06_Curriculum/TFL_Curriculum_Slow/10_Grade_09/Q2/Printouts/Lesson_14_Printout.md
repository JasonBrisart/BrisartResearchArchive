# Lesson 14 Printout — Find the Broken Rule
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

One row of a trace (weights 0.5, 0.3, 0.2; threshold 5; classroom conventions):
`Input` = 6, `Minfo` = 4, `Sim` = 5, `E` = 9.
The student wrote: F = 3.0 + 1.2 + 1.0 + 0.9 = 6.1, so `Sim(t+1)` = 5.

Is anything wrong? If so, which rule?

_______________________________________________________________

## Key idea

**Tracing rules card**

- **T1 — Integration.** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` (classroom model; classroom convention). `E(t)` never appears in this line (Core 2.5: "Affective state is deliberately absent from this relation.").
- **T2 — Persistence and release.** If `E(t)` ≥ 5, `Sim(t+1)` = `Sim(t)`. If `E(t)` < 5, `Sim(t+1)` = F(t) rounded to the nearest whole number, halves rounding up. (Threshold 5, release rule and rounding: classroom conventions, not manuscript values.)
- **T3 — Closure.** No other term may be added to any line (Core 3.4).

Audit each row in three moves: recompute F from the row's own `Sim(t)` (T1); check the persist-or-release decision (T2); look for any extra term (T3).

Two kinds of wrong cell:
- **rule break**: the row does something T1, T2 or T3 forbids (mark in colour 1);
- **follows from an earlier error**: the row applied the rules correctly to a number that was already wrong (mark in colour 2).

| Rule | Passage behind it | Core commitment or classroom convention? |
|---|---|---|
| T1 | Core 2.5 (and Core 2.3: affect "does not contribute representational content to the integrated state and does not alter integration weighting") | Leaving `E(t)` out is Core; the weighted-sum form is a convention |
| T2 | Core 2.5: "Persistence of Sim(t) into the next cycle depends on E(t)" | Dependence on `E(t)` is Core; the value 5, release and rounding are conventions |
| T3 | Core 3.4 (closure) | Core commitment |

## Worked example

Ines's trace (invented). Pier 3 scale: 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now". Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 5 (classroom conventions).

| Cycle | Input | Minfo | Sim | E | Ines's working | Ines's F | Ines's decision | Ines's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 4 | 6 | 5 | 8 | 2.0 + 1.8 + 1.0 | 4.8 | persist | 5 |
| 2 | 5 | 6 | 5 | 4 | 2.5 + 1.8 + 1.0 + 0.1·4 | 5.7 | release | 6 |
| 3 | 8 | 6 | 6 | 6 | 4.0 + 1.8 + 1.2 | 7.0 | release | 7 |
| 4 | 8 | 5 | 7 | 2 | 4.0 + 1.5 + 1.4 + 0.5 (for luck) | 7.4 | — | — |

- **Row 1.** F = 2.0 + 1.8 + 1.0 = 4.8. `E(1)` = 8 ≥ 5, persist. No break.
- **Row 2.** Correct F = 2.5 + 1.8 + 1.0 = 5.3. Ines added 0.1·`E(2)`: **T1 break** (Core 2.5). Her release decision is right, but she rounded her wrong F; correct `Sim(3)` = 5. Her `Sim(3)` = 6 follows from the T1 break.

Not an audit entry: *7.4 looks too high, so something's wrong here.* (No rule, no passage, no way to tell a break from an inherited value.)

## Practice

Audit rows 3 and 4 of Ines's trace.

| Row | Recomputed F from the row's own Sim | Rule break? (T1/T2/T3) | Passage | Values that follow from an earlier error |
|---|---|---|---|---|
| 3 | | | | |
| 4 | | | | |

Which of Ines's breaks go against a Core statement, and which against a classroom convention?

_______________________________________________________________

## On your own

Kit's trace (invented), Pier 3 scale. Weights (0.4, 0.3, 0.3), threshold 5, `Sim(1)` = 3 (classroom conventions).

| Cycle | Input | Minfo | Sim | E | Kit's working | Kit's F | Kit's decision | Kit's Sim(t+1) |
|---|---|---|---|---|---|---|---|---|
| 1 | 6 | 4 | 3 | 6 | 2.4 + 1.2 + 0.9 | 4.5 | persist | 3 |
| 2 | 7 | 5 | 3 | 5 | 2.8 + 1.5 + 0.9 | 5.2 | release (5 is not above 5) | 5 |
| 3 | 9 | 5 | 5 | 2 | 3.6 + 1.5 + 1.5 | 6.6 | release | 7 |
| 4 | 9 | 6 | 7 | 2 | 3.6 + 1.8 + 2.1 + 0.4 (ferry company's reputation) | 7.9 | — | — |

| Row | Rule break? (T1/T2/T3 or none) | Passage | Follows from an earlier error |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |

## Exit ticket

1. A row has `E(t)` = 5 and the student wrote "release". Rule broken? Correct decision?

   _______________________________________________________________

2. A row's working is 1.5 + 2.4 + 1.2 + 0.7, where 0.7 = 0.1·`E(t)`. Rule broken and passage?

   _______________________________________________________________

3. A row's F is wrong, but recomputing from the row's own `Sim(t)` gives the same F the student wrote. Is this row's F a T1 break?

   _______________________________________________________________
