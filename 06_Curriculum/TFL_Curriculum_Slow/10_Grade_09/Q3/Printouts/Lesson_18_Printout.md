# Lesson 18 Printout — Adding Fading
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

Name: ______________________  Date: ______________

## 1. Opening problem

The invented lighthouse keeper **Corin** expects the supply boat (0 = the boat is certainly not arriving now, 10 = certainly arriving now). E(1) = 8. Nothing new happens for several cycles: no boat, no radio call. In Quarter 2 we were handed E(2), E(3)… Now we are not.

What would we need to decide in order to fill them in?

______________________________________________________________________

## 2. Key idea

Core 2.5: "Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced". Core 3.3 calls this "the pace at which unsupported continuity diminishes across windows". **No rate is given.**

**Rules card** (every number and rule is a classroom convention, not a manuscript value)

| Code | Rule |
|---|---|
| C2 | F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t) |
| C3 | θ = 5: if E(t) ≥ 5, Sim(t+1) = Sim(t) |
| C4 | If E(t) < 5, Sim(t+1) = F(t) rounded (halves round up) |
| **C5** | **With no reinforcement, E(t+1) = E(t) − d** |
| T1 | E(t) never appears in F(t) |

**fading rate** — In the classroom model, the amount E(t) falls in each cycle without reinforcement (classroom convention modelling Core 2.5 "conditions of fading").

Fading acts on **E(t)**. It never lowers Sim(t) or F(t) directly.

## 3. Worked example — Corin, E(1) = 8, θ = 5

**d = 1**

| Cycle t | E(t) | E(t) ≥ 5? | Decision |
|---|---|---|---|
| 1 | 8 | yes | persist |
| 2 | 7 | yes | persist |
| 3 | 6 | yes | persist |
| 4 | 5 | yes | persist |
| 5 | 4 | no | released after cycle 5 |

**d = 2:** E = 8, 6, 4 → released after cycle 3.

**What happens to F(t).** Input(t) = 3, Minfo(t) = 6, Sim(1) = 8, weights (0.5, 0.3, 0.2).

| | Calculation | F |
|---|---|---|
| Any cycle while Sim = 8 persists | 0.5·3 + 0.3·6 + 0.2·8 = 1.5 + 1.8 + 1.6 | 4.9 |
| First cycle after release (Sim = 4.9 rounded = 5) | 1.5 + 1.8 + 0.2·5 = 1.5 + 1.8 + 1.0 | 4.3 |

d = 1: F becomes 4.3 in cycle 6. d = 2: F becomes 4.3 in cycle 4. The fading rate changed **when**, not **how**.

## 4. Practice — Corin with θ = 6, d = 1

| Cycle t | E(t) | E(t) ≥ 6? | Decision |
|---|---|---|---|
| 1 | 8 | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |

| Setting | Released after cycle |
|---|---|
| d = 1, θ = 5 | |
| d = 2, θ = 5 | |
| d = 1, θ = 6 | |

Frame: ‘With d = 1, E passes through every whole number, so θ = 6 is reached ___ cycle sooner. With d = 2, E skips from 6 to ___.’

## 5. On your own — Corin, E(1) = 7, no reinforcement

(a) d = 2, θ = 5. E(t) values: ______________ Released after cycle: ____

(b) d = 2, θ = 6. Released after cycle: ____

(c) With θ = 5, the smallest whole-number d that makes the release happen after cycle 2: ____ Reason:

______________________________________________________________________

## 6. Exit ticket

1. E(1) = 9, d = 2, θ = 5, no reinforcement. After which cycle is the simulation released? ____
2. True or false: with a bigger fading rate, F(t) is smaller in each cycle. One reason.

______________________________________________________________________
