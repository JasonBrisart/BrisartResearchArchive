# Lesson 14 Printout — Running the Loop for Five Steps
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

Pell, Sunday show (invented): S_1 = 2, F_1 = 0, so S_2 = 1 (Lesson 13).

Week 2: the archivist codes F_2 = 0 again. Compute S_3.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 2 | 1 | | 0 | | | |

If the archivist keeps coding 0 every week, what do you guess happens to the simulation and the error? ______________

## Key idea

- **iteration** — Running the same rule again on its own output, step after step.

SST 3.1: "This is not a copy of the prior model but a recursive update, incorporating both past experiences and new contextual inputs."

**Rule for the table:** the S_{t+1} at the end of each row is copied into the S_t box of the next row (↙).

**Conventions box:** feedback scale −3..+3; f(S) = S; α = 0.5 (each a classroom convention, not a manuscript value).

**Allowed conclusion:** "In this run, with these conventions, the error …". Not: "Pell learned …", "the error will reach zero …".

## Worked example

Run 1: Pell, Sunday show, weeks 1–5. F = 0, 0, 1, 1, 1.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |
| 4 | 0.75 | 0.75 | 1 | 0.25 | 0.125 | 0.875 |
| 5 | 0.875 | 0.875 | 1 | 0.125 | 0.0625 | 0.9375 |

Bounded conclusion: *In this run, with these conventions, the error shrank in size whenever the feedback stayed the same from one week to the next, and changed when the feedback changed.*

**Not this:** "By week 5 Pell's error was only 0.125, proving he had learned what his Sunday listeners want."

## Practice

Run 2 (what if): S_1 = 2, F = 0, 0, 0, 2, 2.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | | 0 | | | |
| 2 | | | 0 | | | |
| 3 | | | 0 | | | |
| 4 | | | 2 | | | |
| 5 | | | 2 | | | |

Plot ε against t for Run 1 (●) and Run 2 (○).

```
 ε
 +2 |
 +1 |
  0 |-----------------------------
 −1 |
 −2 |
     1     2     3     4     5    t
```

Frame: "In Run ___, while the feedback stayed at ___, the error ___. When the feedback changed at week ___, the error ___."

______________________________________________

## On your own

Harrow Point (invented): Ilse, September outings 1–4. S_1 = 0; coach's codes F = −2, −2, 1, 1.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 0 | | −2 | | | |
| 2 | | | −2 | | | |
| 3 | | | 1 | | | |
| 4 | | | 1 | | | |

(b) Bounded sentence about the error column: ______________________________________________

(c) A crew member says: "Ilse's simulation ended at 0.375, so she was nearly right by outing 4." What can and can't the table support?

______________________________________________

## Exit ticket

1. Row t ends with S_{t+1} = 0.75. What goes in the S_t box of the next row? ______
2. S_1 = 0, F = 2, 2 (α = 0.5, f(S) = S, classroom conventions). ε_1 = ___ ε_2 = ___ S_3 = ___
3. Which is the bounded conclusion? (A) "The error shrank in this run while feedback stayed at 2." (B) "The simulation learned the true feedback." ______
