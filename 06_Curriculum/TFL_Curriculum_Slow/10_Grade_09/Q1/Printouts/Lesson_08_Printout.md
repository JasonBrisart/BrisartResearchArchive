# Lesson 8 Printout — One Record, Two Answers

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

**Invented record, Pier 3.** Coded on the 0–10 scale (classroom convention, not a manuscript value): `Input(t)` = 4, `Minfo(t)` = 6, `Sim(t)` = 8, and the record gives `F(t)` = 6.0.

Find a valid weight set (each at least 0, sum 1) that gives exactly 6.0.

Weights: ( ____ , ____ , ____ )   Check: ____________________________

## Key idea

- **underdetermined**: said of parameter values when the available records fit more than one set of values.

One record gives one equation. It can **rule out** weight sets and **tie the weights together** by a condition, but it can leave many sets that fit. A fit shows a set is *consistent with* the record, not that it is *the* set.

The record is invented and coded. The Core gives no weight values (Core 2.5) and "does not fix a single observational scheme" (Core 4.6).

(Core 2.4 uses "underdetermined" about *input*. Our term is about *parameter values*.)

## Worked example

| Weights (w1, w2, w3) | `Input(t)` 4 | `Minfo(t)` 6 | `Sim(t)` 8 | `F(t)` | Fits 6.0? |
|---|---|---|---|---|---|
| (0.4, 0.2, 0.4) | 1.6 | 1.2 | 3.2 | 6.0 | yes |
| (0.2, 0.6, 0.2) | 0.8 | 3.6 | 1.6 | 6.0 | yes |
| (0.5, 0.3, 0.2) | 2.0 | 1.8 | 1.6 | 5.4 | no |

The condition:
1. `F(t)` = 4·w1 + 6·w2 + 8·w3
2. w1 = 1 − w2 − w3
3. `F(t)` = 4·(1 − w2 − w3) + 6·w2 + 8·w3 = 4 + 2·w2 + 4·w3
4. 4 + 2·w2 + 4·w3 = 6, so **w2 + 2·w3 = 1**

**Non-example:** *"We tried (0.4, 0.2, 0.4) and it gave exactly 6.0, so those are the weights that produced the record."* Another set fits equally well.

## Practice — every fitting set (with the class)

Steps: choose w3 → w2 = 1 − 2·w3 → w1 = 1 − w2 − w3 → check each weight is at least 0 → check `F(t)`.

| w3 | w2 = 1 − 2·w3 | w1 = 1 − w2 − w3 | Valid? | `F(t)` check |
|---|---|---|---|---|
| 0 | | | | |
| 0.2 | | | | |
| 0.25 | | | | |
| 0.4 | | | | |
| 0.5 | | | | |
| 0.6 | | | | |

What do you notice about the w1 and w3 columns? ______________________________

*This record rules out ___ and requires ___, but it cannot tell us ___.*

## On your own — Platform 2 record

Invented record: `Input(t)` = 5, `Minfo(t)` = 9, `Sim(t)` = 3, `F(t)` = 5.8 (classroom convention, not a manuscript value).

(a)

| Weights | 5·w1 | 9·w2 | 3·w3 | `F(t)` | Fits 5.8? |
|---|---|---|---|---|---|
| (0.5, 0.3, 0.2) | | | | | |
| (0.8, 0.2, 0) | | | | | |
| (0.2, 0.4, 0.4) | | | | | |
| (0.4, 0.4, 0.2) | | | | | |

(b) Derive the condition every fitting set meets.

______________________________________________________________________

______________________________________________________________________

(c) One sentence: what this record shows, and what it does not.

______________________________________________________________________

## Exit ticket

1. Record: `Input(t)` = 6, `Minfo(t)` = 2, `Sim(t)` = 8, `F(t)` = 6.0. Does (0.5, 0.2, 0.3) fit? ______ Does (0.25, 0.25, 0.5) fit? ______
2. Define *underdetermined* in one line. ______________________________________
3. True or false: "If a weight set fits a record exactly, it must be the set that produced it." ______
