# Lesson 5 Printout — Same Inputs, Same Output

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Two invented groups ran Tamsin's Pier 3 cycle: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6 (classroom convention, not a manuscript value).

| Run | Group | Weights | `F(t)` |
|---|---|---|---|
| 1 | North | (0.5, 0.3, 0.2) | 4.6 |
| 2 | North, again next day | (0.5, 0.3, 0.2) | 4.6 |
| 3 | South | (0.2, 0.3, 0.5) | 5.8 |
| 4 | South, after switching to North's weights | (0.5, 0.3, 0.2) | 4.6 |

North plans a third run tomorrow with the same numbers. Could they get a different answer without making a mistake? Why or why not?

______________________________________________________________________

## Key idea

- **conditional determinism**: the property of the fixed-weight classroom model that the same inputs with the same weights and conventions always give the same `F(t)`; neither edition makes this claim.
- **model-added assumption**: something true of the classroom model only because the course built it that way.

| Column | Test |
|---|---|
| **The Core says** | A Core passage states it (give the section). |
| **The classroom model adds** | True of our model because the course built it that way (conventions C1, C2 or what follows from them). |
| **Neither says** | No Core passage states it and the model does not build it in. |

Core 2.5 says its compact form "commits the framework to nothing beyond what has already been described". Core 4.6 says any public rendering is "one illustrative expression of the framework rather than as the framework itself".

## Worked example

| Statement | Column | Reason |
|---|---|---|
| S1. `F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)`. | The Core says | Core 2.5 integration relation |
| S2. Running the same inputs with the same weights always gives the same `F(t)`. | The classroom model adds | conditional determinism; fixed weights and formula are conventions |
| S3. A window lasts a fixed number of milliseconds. | Neither says | the Core gives no length; the model has none either |

**Non-example:** *"Because the classroom model always gives 4.6, TFL predicts that Tamsin will be in the same state every time she waits for the 8:05."* Wrong column (a model property moved into TFL) and it turns a calculation into a prediction about a person.

## Practice — strips S4 to S8 (with a partner)

Starter: *"I put this in ___ because ___ (section or convention code)."*

| Statement | The Core says | The classroom model adds | Neither says | Reason |
|---|---|---|---|---|
| S4. `E(t)` is not an argument of integration. | | | | |
| S5. The weights are 0.5, 0.3 and 0.2. | | | | |
| S6. Relative integration weights are one of the controllable dimensions. | | | | |
| S7. Every variable is coded on a 0–10 scale. | | | | |
| S8. Tamsin will be in the same state every time she waits for the 8:05. | | | | |

## On your own — Odile at Platform 2

| Statement | Column | One-line reason |
|---|---|---|
| I1. The weights stay fixed from one cycle to the next. | | |
| I2. The belief prior operates across cycles rather than within one. | | |
| I3. If two groups use the same codes and weights and get different `F(t)`, at least one has made an error. | | |
| I4. Odile's expectation is more accurate when `F(t)` is higher. | | |

## Exit ticket

1. Define conditional determinism in one sentence and say whose property it is.

   ______________________________________________________________________

2. Column for: *Relative integration weights determine how strongly the three inputs contribute.* ______________
3. Column for: *The weight on `Sim(t)` is 0.2.* ______________
