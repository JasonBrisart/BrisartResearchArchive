# Lesson 13 — Tracing Five Cycles
**Grade 9** · The Formal System · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How does the classroom model carry a state and a simulation across cycles? |
| **By the end** | Students complete a five-cycle trace with rules T1–T3: compute F(t) from the three integration inputs, decide with the persistence threshold whether the simulation persists or is released, and set Sim(t+1) correctly (including the case E(t) = 5 exactly); they label the threshold value, the release rule and the rounding rule as classroom conventions, and say what the Core names but does not number. |
| **Source** | Core 2.2 Loop Structure; Core 2.5 Core Integration and Persistence Structure; Core 3.1 Stability, Recurrence, and Escalation |
| **Before** | [Lesson 12 — Principled or Convenient?](Lesson_12_Principled_Or_Convenient.md) |
| **After** | [Lesson 14 — Find the Broken Rule](Lesson_14_Find_The_Broken_Rule.md) |
| **Student material** | [Printout](Printouts/Lesson_13_Printout.md) · [Homework](Homework/Lesson_13_Homework.md) |
| **Materials** | Printout (tracing rules card, Tamsin's five-cycle record, blank trace table, the second-morning record); calculators; the rules card enlarged for the board |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In Quarter 1 every calculation was a single cycle. TFL, though, is a loop: the Core summarises it as "encode, retrieve, simulate, integrate, propagate, update, and reloop" (Core 2.2), and says "The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating." (Core 2.2). To follow the loop over time the classroom model needs one more rule: what happens to `Sim(t)` between cycles.

The Core gives the shape of that rule but no numbers. Core 2.5: "A persistence threshold determines whether a simulation remains active into the next cycle." and "Persistence of Sim(t) into the next cycle depends on E(t)". It names a threshold; it gives no value. This is source tension 2 again (no numbers; the compact form "is offered only as a notational summary", Core 2.5). So the course adds conventions, and labels them every time.

**Tracing rules card** (printed on every tracing printout this year):

- **T1 — Integration.** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` (the classroom model; classroom convention). `E(t)` never appears in this line (Core 2.5: "Affective state is deliberately absent from this relation.").
- **T2 — Persistence and release.** If `E(t)` ≥ 5, the simulation persists: `Sim(t+1)` = `Sim(t)`. If `E(t)` < 5, the simulation is released and replaced: `Sim(t+1)` = `F(t)` rounded to the nearest whole number, halves rounding up. (Threshold 5, the release rule and the rounding rule are classroom conventions, not manuscript values.)
- **T3 — Closure.** No other term may be added to any line (Core 3.4; variable closure).

F is shown to one decimal place. The 0–10 coding scale and its meaning are stated for each case (classroom convention).

Three terms are introduced today.

**Trace:** A cycle-by-cycle table that computes F(t) and decides what Sim(t+1) is, using rules T1–T3.

**Propagation:** Carrying the cycle's integrated state forward as the prior for the next cycle (Core 2.2).

**Persistence threshold:** The level of E(t) at or above which a simulation is carried into the next cycle; the Core names it (Core 2.5); the value 5 is a classroom convention.

**Where propagation shows in the classroom model.** When a simulation is released, the new `Sim(t+1)` is formed from `F(t)`: the cycle's integrated state is carried forward and shapes the next expectation. When the simulation persists, the classroom model simply keeps `Sim(t)`. The Core says the integrated state is always carried forward as a prior; our model shows that only through the release rule. That is a simplification of the classroom model, and students should be able to say so.

**What the trace makes visible.** Core 3.1 says the loop's regimes "are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input." A trace puts exactly those changes in columns: whether `Sim` stays the same, what `E(t)` does, and how far `Input(t)` is from `Sim(t)`. This lesson does not classify regimes; it builds the table that makes such talk possible.

**The misunderstanding this lesson prevents:** "Each cycle, the new simulation is just the last F(t)." That ignores the persistence rule: while E(t) is at or above the threshold, the old simulation is kept.

## Opening Problem (7 minutes)

On the board (also on the printout):

> Pier 3, cycle 1. Tamsin's coded values: `Input(1)` = 2, `Minfo(1)` = 8, `Sim(1)` = 6, `E(1)` = 7. Weights (0.5, 0.3, 0.2), classroom convention. So F(1) = 4.6, as in Quarter 1.
> What should `Sim(2)`, the simulation in cycle 2, be? Choose one and give a reason: 4.6 · 5 · 6 · "we can't know".

Students choose alone (1 minute), then argue in pairs.

- *"4.6 or 5, because the new state becomes the new expectation."* That is propagation through release. Ask: what does the Core say decides whether the old simulation is carried forward? (`E(t)`, Core 2.5.) `E(1)` is 7: high.
- *"6, because E is high so the expectation stays."* This is what the classroom rule will say. Ask: high compared to what? The Core gives no number. We need a convention.
- *"We can't know."* Correct about the manuscript! The Core says persistence depends on `E(t)` but gives no threshold value. We can only calculate once we add one, and label it.

Close: "All three answers taught us something. Today we fix a threshold, label it, and run five cycles."

## Mini-Lesson (11 minutes)

Script:

> Here is the rules card. T1 you know from Quarter 1: integration with the three inputs, never `E(t)`. T3 you know from the last four lessons: nothing added. T2 is new.

> T2: compare `E(t)` with 5. At or above 5, the simulation persists: next cycle's `Sim` is the same as this cycle's. Below 5, it is released, and the new `Sim` is this cycle's F rounded to a whole number. Five, the rounding and the release rule are our conventions. The Core names a persistence threshold and gives no value.

> Watch the order inside a cycle. Compute F with T1 first. Then use `E(t)` with T2 to decide the next `Sim`. `E(t)` never touches F.

> Vocabulary: a trace is the table. Propagation is carrying the cycle's integrated state forward as the prior; in our model you see it when the release rule turns F into the next `Sim`. The persistence threshold is the level of `E(t)` at or above which the simulation carries forward.

### Worked example

Tamsin's record (invented; scale 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now"). Weights (0.5, 0.3, 0.2), threshold 5, `Sim(1)` = 6; all classroom conventions.

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 2 | 8 | 7 |
| 2 | 3 | 8 | 6 |
| 3 | 9 | 7 | 3 |
| 4 | 9 | 7 | 2 |
| 5 | 10 | 7 | 2 |

Cycles 1 and 2 worked in full:

- **Cycle 1.** T1: F(1) = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = 4.6. T2: `E(1)` = 7 ≥ 5, persist: `Sim(2)` = 6.
- **Cycle 2.** T1: F(2) = 0.5·3 + 0.3·8 + 0.2·6 = 1.5 + 2.4 + 1.2 = 5.1. T2: `E(2)` = 6 ≥ 5, persist: `Sim(3)` = 6.

Notice: F rose (4.6 to 5.1) because `Input(t)` rose, while `Sim` stayed at 6.

### Non-example

A trace that sets `Sim(t+1)` = F(t) rounded in every cycle, ignoring `E(t)`:

| Cycle | Sim(t) used | F(t) | Sim(t+1) written |
|---|---|---|---|
| 1 | 6 | 4.6 | 5 |
| 2 | 5 | 4.9 | 5 |
| 3 | 5 | 7.6 | 8 |
| 4 | 8 | 8.2 | 8 |
| 5 | 8 | 8.7 | — |

This looks reasonable, and by coincidence it even ends at 8.7. But it breaks T2 in cycles 1 and 2 (`E(t)` was 7 and 6, so the simulation should persist at 6), and its cycle 2 and 3 values (4.9, 7.6) are wrong. A correct final number does not make a trace correct; every row must follow the rules.

## Workshop (20 minutes)

### Guided practice

The class completes cycles 3–5 of Tamsin's trace together, using the trace table on the printout (columns: *Cycle · Input(t) · Minfo(t) · Sim(t) · 0.5·Input · 0.3·Minfo · 0.2·Sim · F(t) · E(t) · E(t) ≥ 5? · Sim(t+1)*).

Support: for each row, students say aloud "T1 gives F = …; `E(t)` is …, which is (at least / below) 5, so T2 says …".

| Cycle | Input | Minfo | Sim | 0.5·Input | 0.3·Minfo | 0.2·Sim | F(t) | E(t) | ≥ 5? | Sim(t+1) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2 | 8 | 6 | 1.0 | 2.4 | 1.2 | 4.6 | 7 | yes | 6 (persist) |
| 2 | 3 | 8 | 6 | 1.5 | 2.4 | 1.2 | 5.1 | 6 | yes | 6 (persist) |
| 3 | 9 | 7 | 6 | 4.5 | 2.1 | 1.2 | 7.8 | 3 | no | 8 (release: 7.8 rounds to 8) |
| 4 | 9 | 7 | 8 | 4.5 | 2.1 | 1.6 | 8.2 | 2 | no | 8 (release: 8.2 rounds to 8) |
| 5 | 10 | 7 | 8 | 5.0 | 2.1 | 1.6 | 8.7 | 2 | no | — |

Points to draw out: in cycle 3, `Sim(3)` is still 6 (it persisted from cycle 2), so F(3) uses 6, not 8. The release at the end of cycle 3 only affects cycle 4 onward. Most of the rise from F(2) = 5.1 to F(3) = 7.8 came from the Input contribution (1.5 to 4.5), not from the release.

### Independent application

Tamsin, a second foggy morning (invented). Weights (0.3, 0.4, 0.3), threshold 5, `Sim(1)` = 4 (classroom conventions).

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 5 | 6 | 6 |
| 2 | 6 | 6 | 4 |
| 3 | 8 | 7 | 5 |
| 4 | 8 | 7 | 1 |

Expected trace:

| Cycle | Sim(t) | Contributions | F(t) | E(t) ≥ 5? | Sim(t+1) |
|---|---|---|---|---|---|
| 1 | 4 | 1.5 + 2.4 + 1.2 | 5.1 | yes (6) | 4 |
| 2 | 4 | 1.8 + 2.4 + 1.2 | 5.4 | no (4) | 5 |
| 3 | 5 | 2.4 + 2.8 + 1.5 | 6.7 | yes (5, at the threshold) | 5 |
| 4 | 5 | 2.4 + 2.8 + 1.5 | 6.7 | no (1) | 7 |

Watch cycle 3: `E(3)` = 5 is *at* the threshold, so the simulation persists (T2 says "at or above"). Students who release here have read "above" instead of "at or above".

## Discussion (8 minutes)

1. *Where does the number 5 come from?*
   *Expected reasoning:* From us. Core 2.5 names "A persistence threshold" and gives no value. 5 is a classroom convention, chosen as the middle of the scale. Common wrong answer: *Core 2.5 says the threshold is 5.* Respond: find the number in Core 2.5. It is not there; that is tension 2.

2. *In cycle 3, `E(3)` dropped to 3 and F jumped to 7.8. Did the drop in `E(t)` cause the jump?*
   *Expected reasoning:* No. `E(t)` never enters F (T1). The jump came from `Input(t)` rising to 9 (contribution 1.5 to 4.5). The drop in `E(3)` caused the release, which changed `Sim(4)` and so added 0.2·(8 − 6) = 0.4 to F(4) compared with keeping 6. Common wrong answer: "E went down, so F went up." Respond: find `E(t)` on the rules card; which line is it allowed in? Saying it raised F puts affect into integration, the Lesson 2 error.

3. *Our model only uses F(t) for the next cycle when the simulation is released. Does that match Core 2.2?*
   *Expected reasoning:* Only partly. Core 2.2 says the resulting state "is then propagated forward as a prior" every cycle. Our classroom model shows propagation only through the release rule. That is a simplification of the model, not something the Core says. Strong answers name it as a model limitation, not a manuscript claim. Common wrong answer: "Yes, the Core says the simulation is only updated on release." Respond: read Core 2.2's sentence again; where does it say "only on release"? The release rule is our convention.

## Exit and Close (4 minutes)

**Exit ticket**

1. `Sim(t)` = 6, F(t) = 7.3, `E(t)` = 4. What is `Sim(t+1)`?
2. Same, but `E(t)` = 5. What is `Sim(t+1)`?
3. Which parts of rule T2 are classroom conventions?

**Answers**

1. 7 (released; 7.3 rounds to 7).
2. 6 (persists; 5 is at the threshold).
3. The threshold value 5, the release rule (new `Sim` = rounded F) and the rounding rule. The Core names a persistence threshold but gives no value.

Close: "You can now run the loop. Next lesson someone else has run it, and broken the rules in three places. Your job is to find each break and name the rule."

## Support and extension

**Support.** Give students a "row strip" with five boxes in order: *contributions → F → compare E with 5 → persist or release → next Sim*. They move a counter along the strip for each row and say the box aloud before writing. Pre-fill the contribution columns for cycle 3 of the guided practice for students who are still unsure about multiplying decimals.

**Extension.** Re-run Tamsin's first trace with threshold 3 instead of 5 (still a classroom convention). Which cycles change? (None of the persist/release decisions in cycles 1–2 change; cycle 3 has `E(3)` = 3, which now persists, so `Sim(4)` = 6 and F(4) = 4.5 + 2.1 + 1.2 = 7.8; cycle 4 has `E(4)` = 2, released to 8; F(5) = 5.0 + 2.1 + 1.6 = 8.7.) Explain why the threshold changed a middle value but not the final one here.

## Homework notes

The homework ([Homework](Homework/Lesson_13_Homework.md)) uses a new invented case: Sefa, a harbour pilot, expecting the tide-signal flag at the harbour mouth. Weights (0.4, 0.3, 0.3), threshold 5, `Sim(1)` = 3.

- **Task 1 (3 points).** Trace: half a point for each of the four F values (2 points); 1 point for all three `Sim(t+1)` values correct, half a point for two. Carry forward errors: a wrong `Sim(t+1)` followed correctly loses marks only once.

| Cycle | Input | Minfo | Sim | F | E | Sim(t+1) |
|---|---|---|---|---|---|---|
| 1 | 2 | 4 | 3 | 0.8 + 1.2 + 0.9 = 2.9 | 6 | 3 (persist) |
| 2 | 5 | 4 | 3 | 2.0 + 1.2 + 0.9 = 4.1 | 6 | 3 (persist) |
| 3 | 7 | 5 | 3 | 2.8 + 1.5 + 0.9 = 5.2 | 2 | 5 (release) |
| 4 | 8 | 7 | 5 | 3.2 + 2.1 + 1.5 = 6.8 | 3 | — |

- **Task 2 (1 point).** The simulation is first released at the end of cycle 3, because `E(3)` = 2 is below 5 (cycles 1 and 2 had `E(t)` = 6).
- **Task 3 (1 point).** Conventions: the weights, the threshold 5, the release and rounding rules, the 0–10 coding (any three named earn the point); the Core names "relative integration weights" and "A persistence threshold" but gives no values (Core 2.5).
