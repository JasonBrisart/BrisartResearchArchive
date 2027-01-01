# Lesson 3 Printout — A Classroom Model with Weights

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Pier 3, 8:04. Scale: 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now".

Tamsin's cycle is coded `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6.

Using only Core 2.5, calculate `F(t)`.

______________________________________________________________________

What did you have to add that Core 2.5 does not give? ______________________________

## Key idea

Core 2.5 names "relative integration weights" but gives no values, no scale and no formula. To calculate, we add **classroom conventions** and label them every time.

**Conventions box (classroom conventions, not manuscript values)**

| Code | Convention |
|---|---|
| C1 | `Input(t)`, `Minfo(t)`, `Sim(t)` and `F(t)` are coded 0–10; the meaning of 0 and 10 is stated for each case. |
| C2 | `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`; each weight at least 0; `w1 + w2 + w3 = 1`; weights fixed for the calculation. |

- **classroom convention**: a number or rule the course adds so that calculation is possible, which the manuscripts do not give; it is always labelled.
- **classroom model**: the weighted-sum version `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` on a 0–10 scale, with weights that are at least 0 and add to 1 (classroom conventions).
- **integration weight**: in the classroom model, the number w1, w2 or w3 that multiplies one integration input; the Core names "relative integration weights" but gives no values (Core 2.5).

Four steps: **1** check the weights (each at least 0, sum 1) · **2** multiply · **3** add · **4** label.

## Worked example

Tamsin: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6.

| Input | Value | Weights A | A: weight × value | Weights B | B: weight × value |
|---|---|---|---|---|---|
| `Input(t)` | 2 | 0.5 | 1.0 | 0.2 | 0.4 |
| `Minfo(t)` | 8 | 0.3 | 2.4 | 0.3 | 2.4 |
| `Sim(t)` | 6 | 0.2 | 1.2 | 0.5 | 3.0 |
| **F(t)** | | sum 1 | **4.6** | sum 1 | **5.8** |

Label: *`F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)` only (Core 2.5); the 0–10 coding, the weighted sum and the weights are classroom conventions, not manuscript values.*

**Non-example:** *"Core 2.5: w1 = 0.5, w2 = 0.3, w3 = 0.2, so Tamsin's state is 4.6."* The arithmetic is right; the attribution is false. Core 2.5 gives no weight values.

## Practice (with the class)

Two minutes later the horn sounds again, louder. `Input(t)` = 5, `Minfo(t)` = 8, `Sim(t)` = 7.

| Input | Value | Weights A (0.5, 0.3, 0.2) | weight × value | Dev's weights (0.5, 0.4, 0.3) | weight × value |
|---|---|---|---|---|---|
| `Input(t)` | 5 | 0.5 | | 0.5 | |
| `Minfo(t)` | 8 | 0.3 | | 0.4 | |
| `Sim(t)` | 7 | 0.2 | | 0.3 | |
| **F(t)** | | sum = | | sum = | |

Is Dev's weight set valid? Why? ______________________________________________

Label sentence: *Formed from ___ (Core 2.5); ___, ___ and ___ are classroom conventions, not manuscript values.*

## On your own

Platform 2, Harbour Town station. Odile (invented) expects the 7:40 train. Scale: 0 = "the train is certainly not departing now", 10 = "certainly departing now". `Input(t)` = 9, `Minfo(t)` = 4, `Sim(t)` = 3. Weights (0.3, 0.5, 0.2).

(a) Check the weights: ______________________

(b) Compute `F(t)`:

| Input | Value | Weight | weight × value |
|---|---|---|---|
| `Input(t)` | 9 | 0.3 | |
| `Minfo(t)` | 4 | 0.5 | |
| `Sim(t)` | 3 | 0.2 | |
| **F(t)** | | | |

(c) Label sentence: ____________________________________________________________

(d) Underline the one part of your label that comes from the Core.

## Exit ticket

1. Compute `F(t)` for `Input(t)` = 4, `Minfo(t)` = 6, `Sim(t)` = 10 with weights (0.5, 0.3, 0.2). ________
2. Is (0.6, 0.6, −0.2) a valid classroom weight set? Why? ______________________
3. Finish: "The weights in question 1 come from ____________________________."
