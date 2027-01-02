# Seminar 6 Homework — The Dallowgill Modelling Note
**Doctoral Year 1** · Specification Audit · **Quarter 2** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Work alone. Use Card 3, Card 4, Card 6 with its check table, and the reading register from the Seminar 6 printout. Show every computation.

## The Dallowgill modelling note

*Invented for this course: a modelling group's note on a proving call, X = 'the dough has risen at the next check'.*

> 'Our base rendering is below. From the Core's mechanism we derived three predictions, and our base confirms all three. (a) A simulation contradicted twice in a row is always released. (b) Under ambiguous input, a stronger prior never makes simulations less belief-consistent. (c) Higher affective support behind a simulation that anticipates X always raises the rate of X calls. By contradicted twice in a row we mean two successive cycles with m(t) ≥ 0.5 for the loop's active simulation, whether or not its content was revised in between.'

**The Dallowgill base rendering** (every number a rendering convention; cycles numbered only)

- *Inputs:* Input(t) takes the values 0.1, 0.2, ..., 0.9.
- *Integration:* F(t) = 0.4·Input(t) + 0.4·Minfo(t) + 0.2·Sim(t).
- *The prior:* 0.4, so it leans toward not-X (the group's trainees expect the dough to be slow). It engages on cycles with a(t) of at least 0.6, where retrieval returns 0.4; on other cycles retrieval returns the record value, 0.5.
- *Forming a simulation:* only on a cycle into which no simulation was carried; on an engaged cycle the new simulation is the mean of F(t−1) and 0.4, otherwise it equals F(t−1); one decimal, with halves rounded up.
- *Affect:* E(t) is the stake the schedule attaches to the simulated outcome; nothing else fades.
- *Carry-over:* a simulation is carried into t + 1, content unchanged, exactly when E(t) ≥ 6.
- *Contradiction:* when m(t) ≥ 0.5, the content becomes Input(t) (one decimal) at the end of the cycle if E(t) ≥ 6; if E(t) < 6 the simulation is dropped.
- *Storage:* a dropped simulation is not kept.
- *Calls:* X when F(t) exceeds 0.5, not-X when it falls below, none at exactly 0.5.

## Task 1 (6 points)

For each of the note's predictions (a), (b) and (c), give a verdict (rendering-invariant or rendering-dependent, with any reading you rely on) and its demonstration: a witness in the format of Card 4, with the traces computed, or a proof sketch from named Constraint Sheet statements. For a witness you may use the base as one member; your second rendering must differ from it in one point only. Two points per prediction: one for the verdict, one for the demonstration.

## Task 2 (4 points)

(1) Name the two premises prediction (c) needs before it can hold, and say for each whether it is a mechanism setting the Core leaves free or an observational choice (2 points).

(2) Rewrite (c) as a conditional consequence that holds in every admissible rendering meeting your premises, in the directional form of Card 6 (2 points).

---

**Optional, not scored.** For one of your Q2 project points, write the Consequence List item the Exploratory's setting is most likely to change, and the check-table row you would use.
