# Quarter 3 Project — Estimating and Bounding
**Grade 9** · The Formal System · **Quarter 3** · **Set in Lesson 17, due after Lesson 24 (before the Q3 Test)** · **25 points**

Name: ______________________  Date: ______________

## The task in plain words

An invented study at the Mill Steps water-bus stop, Harbour Town, has produced a small set of coded records. Your job is to estimate the classroom model's parameters from them, check the estimates, and then say exactly what the estimates show — and what they do not. Everything you need is on this sheet. You do not collect any data and nothing about you or anyone you know goes in the project.

You will use the rules from Lessons 17–24. Every number below is invented, and every rule is a classroom convention, not a manuscript value:
- **C2** F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t), weights at least 0 and adding to 1, fixed for a run.
- **C3** Persistence threshold θ = 5: the simulation persists while E(t) ≥ 5.
- **C5** With no reinforcement, E(t+1) = E(t) − d.
- Scale: 0 = ‘the water-bus is certainly not leaving now’, 10 = ‘the water-bus is certainly leaving now’.

## The material (invented)

**Table 1 — Mill Steps records (coded)**

| Record | Input | Minfo | Sim | Coded F |
|---|---|---|---|---|
| P | 6 | 2 | 4 | 3.6 |
| Q | 2 | 8 | 4 | 5.4 |
| R | 4 | 8 | 6 | 6.4 |
| S | 4 | 8 | 6 | 5.0 |

**Table 2 — An unreinforced stretch (coded E values, one per cycle)**

| Cycle | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| E(t) | 9 | 7.5 | 6 | 4.5 |

**Three questions the study team was asked**
1. Does the E(t) value recorded in a cycle change that cycle's F(t)?
2. What decides whether the expectation in Table 2 is carried into the next cycle?
3. What is the true fading rate for people waiting for water-buses?

## Steps

The parts are listed in the order you can do them.

**Part A — Estimate fading (after Lesson 18).** From Table 2, estimate the fading rate d and check it holds across all four cycles. With θ = 5, say after which cycle the simulation is released.

**Part B — Route and name what is left open (after Lessons 21–22).** Route each of the three questions to the integration relation, the persistence rule, the belief prior, the Core 3.1 regimes, or ‘silent’, citing the passage. Then list at least two things this project needed that the Core leaves open, and say how the project filled each one.

**Part C — Estimate the weights (after Lesson 24).** Use records P and Q. Write one equation for each, in the form F − Sim = w1·(Input − Sim) + w2·(Minfo − Sim). Solve for w1, w2 and w3, and show both records fit.

**Part D — Check R and S (after Lesson 24).** Test record R against your estimate. Then look at record S: it has the same inputs as R but a different F. Can any fixed set of weights fit both R and S? Explain, using what you learned in Lesson 5 about the fixed-weight classroom model.

**Part E — What these estimates show and do not show (after Lesson 24).** Write about half a page. Say what the estimates show, under which conventions, and what they do not show. Use Core 4.6 at least once. Do not describe any person, real or invented, by their weights or fading rate.

## What to hand in

1. Part A estimate, check and release cycle.
2. Part B routing table and list.
3. Part C working and answers.
4. Part D check of R and explanation for S.
5. Part E half page.

Handwritten or typed; one to two pages plus the half page.

## What is never scored

- Whether you think TFL is right or wrong.
- Whether the invented study ‘worked’.
- Neatness beyond being readable.
- Anything about you: your own expectations, feelings or experiences are not part of this project.
