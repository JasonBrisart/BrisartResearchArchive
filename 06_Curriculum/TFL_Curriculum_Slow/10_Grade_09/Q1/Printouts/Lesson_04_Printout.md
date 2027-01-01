# Lesson 4 Printout — Which Term Dominates

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Weights (0.6, 0.2, 0.2) (classroom convention, not a manuscript value). Which input will `F(t)` mostly reflect? My guess: ____________

Now the values: Tamsin's cycle `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6.

0.6 × 2 = ______   0.2 × 8 = ______   0.2 × 6 = ______   `F(t)` = ______

Which product is largest? ______________

## Key idea

- **contribution**: in the classroom model, weight × value for one integration input in one cycle.
- **dominant contribution**: the largest contribution in a cycle. (If two tie for largest, write "tied".)

Compare the **contributions**, not the weights. Weights are fixed for a run; values change every cycle.

Weights are classroom numbers in a calculation. They do not describe anyone's character.

## Worked example

Same inputs (2, 8, 6); four weight sets (classroom conventions, not manuscript values).

| Set | Weights (w1, w2, w3) | `Input(t)` contribution | `Minfo(t)` contribution | `Sim(t)` contribution | `F(t)` | Largest weight | Dominant contribution |
|---|---|---|---|---|---|---|---|
| A | (0.5, 0.3, 0.2) | 1.0 | 2.4 | 1.2 | 4.6 | w1 | `Minfo(t)` |
| B | (0.2, 0.3, 0.5) | 0.4 | 2.4 | 3.0 | 5.8 | w3 | `Sim(t)` |
| C | (0.2, 0.6, 0.2) | 0.4 | 4.8 | 1.2 | 6.4 | w2 | `Minfo(t)` |
| D | (0.6, 0.2, 0.2) | 1.2 | 1.6 | 1.2 | 4.0 | w1 | `Minfo(t)` |

**Extreme weights (thought experiments)**

| Weights | `F(t)` for (2, 8, 6) | What the current state ignores |
|---|---|---|
| (1, 0, 0) | 2 | memory and expectation |
| (0, 0, 1) | 6 | evidence and memory |

**Non-example:** *"Under weights B, Tamsin is a dreamy kind of person."* Weights B are a chosen convention. Accurate version: *"Under classroom weights B, the `Sim(t)` contribution (3.0) is the dominant contribution in this cycle."*

## Practice (with the class)

Harbour Town ticket office. `Input(t)` = 8 (the board shows "BOARDING"), `Minfo(t)` = 6, `Sim(t)` = 2. Weights (0.3, 0.3, 0.4). Shade the largest number in the **contribution** column.

| Input | Value | Weight | Contribution |
|---|---|---|---|
| `Input(t)` | 8 | 0.3 | |
| `Minfo(t)` | 6 | 0.3 | |
| `Sim(t)` | 2 | 0.4 | |
| `F(t)` | | | |

*The largest weight is ___ (on ___), but the dominant contribution is ___ (___), because ___________________.*

## On your own

Platform 2. Odile (invented) hears an announcement too muffled to make out. `Input(t)` = 1, `Minfo(t)` = 3, `Sim(t)` = 9. Weights (0.5, 0.3, 0.2).

(a)

| Input | Value | Weight | Contribution |
|---|---|---|---|
| `Input(t)` | 1 | 0.5 | |
| `Minfo(t)` | 3 | 0.3 | |
| `Sim(t)` | 9 | 0.2 | |
| `F(t)` | | | |

(b) Dominant contribution: ______________

(c) Why is "w1 is biggest, so the announcement dominates" wrong? ____________________________________

(d) Give a valid weight set (each at least 0, sum 1) for which `Input(t)` would dominate in this cycle. Show the check.

______________________________________________________________________

## Exit ticket

1. Weights (0.2, 0.2, 0.6), values `Input(t)` = 9, `Minfo(t)` = 5, `Sim(t)` = 2. Contributions: ______ ______ ______  `F(t)` = ______
2. Dominant contribution: ________ Is it on the largest weight? ________
3. Define *contribution* in one line. ________________________________________
