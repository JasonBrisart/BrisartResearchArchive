# Lesson 27 — Quiet or Gone?
**Grade 10** · The Gate and the Commitments · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Can any finite record show that a simulation has resolved rather than gone dormant? |
| **By the end** | Students explain why a record with no reentry cannot show that a simulation resolved; they pick out which probe results discriminate between "dormant" and "resolved" in the extended Gate Box and compute how likely a run of missed cues is if the simulation were dormant; they say which certainty is built into the model by construction and would not carry over to minds. |
| **Source** | Exploratory 5.0 Limitations and Future Development; Exploratory 2.3 Affective Salience as Gain Control on Persistence; Core 3.2 Time-Displaced Reentry; Core 4.3 Delayed Reentry |
| **Before** | [Lesson 26 — Two Factors, One Table](Lesson_26_Two_Factors_One_Table.md) |
| **After** | [Lesson 28 — Designing a Reentry Investigation](Lesson_28_Designing_A_Reentry_Investigation.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout (extended Gate Box card, per-cue chance table, Records R1 and R2, probe results P1–P4); one six-sided die per pair for the card demonstration |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

A simulation that has gone quiet might be waiting to return or might be finished. The Exploratory Edition names this as unsolved: "distinguishing a dormant, latent loop from one that has permanently resolved remains an open methodological problem" (Exploratory 5.0). It also describes high-salience content that "can remain latent for extended periods before reactivating under conditions of contextual overlap, fatigue, or attentional drift" (Exploratory 2.3). The Core's own wording points the same way: Core 4.3 says the model shows itself most clearly when earlier content remains traceable "rather than disappearing without remainder", and Core 3.2's definition of reentry already allows an "interval in which it was not active".

Term: a **dormant simulation** is a simulation not currently active that may still re-enter; the Exploratory Edition calls such a loop "latent" (Exploratory 5.0).

The reasoning students need is about absence of evidence. A dormant simulation and a resolved one look identical in a record until something could bring the dormant one back. So:

- A quiet record with **no cue** cannot tell them apart, however long it is. Both predict silence.
- A **reentry** after a cue is a discriminating observation (Lesson 5's term: one account predicts or allows it, the other forbids it): a resolved simulation cannot come back, so reentry shows the simulation was dormant.
- A **missed cue** does not discriminate unless a dormant simulation would certainly have come back. Each miss only makes "dormant" less likely by some amount.

To make this concrete we extend the Gate Box. **Extended Gate Box card (classroom convention, not a manuscript value — every number below is ours):**

1. Active phase: the Q3 Gate Box. Start E (5–9). Each roll: 1–3, E falls by 1; 4–5, E falls by 2; 6, E rises by 1 (never above 10). The simulation is active while E ≥ 4. It is **released** on the roll where E first falls below 4.
2. **Stored E** = the start E: the intensity attached to the simulation when it was formed (our stand-in for Core 3.2's "affective intensity attached to the earlier simulation").
3. Quiet phase: after release, count **quiet steps** with a tally. Nothing happens on a quiet step unless a cue is given.
4. A **cue** is given only on steps the design chooses. Its overlap is **low = 2 points** or **high = 5 points**. At a cue, roll one die: **reentry if stored E + overlap + die ≥ 13**.
5. Resolution (this lesson only): the teacher may mark a run *resolved* on a hidden card. A resolved simulation never re-enters, whatever the cue.

Chance of reentry at one cue if the simulation is dormant (computed from rule 4: the die must reach 13 − stored E − overlap):

| Stored E | Low cue (2) | High cue (5) |
|---|---|---|
| 5 | 1/6 | 4/6 = 2/3 |
| 6 | 2/6 = 1/3 | 5/6 |
| 7 | 3/6 = 1/2 | 1 |
| 8 | 4/6 = 2/3 | 1 |
| 9 | 5/6 | 1 |

The surprise in this table is the 1s. In the model, a dormant simulation with stored E ≥ 7 *always* re-enters at a high cue, so one missed high cue proves the run was resolved. That certainty is **built in by construction** (Lesson 23's term): we wrote rule 4. Neither edition says any cue guarantees reentry, so this shortcut does not transfer to minds; the open problem in Exploratory 5.0 is open precisely because no such guarantee is available.

**The misunderstanding this lesson prevents:** ‘If it hasn't come back, it's gone.’

## Opening Problem (7 minutes)

Show Record R1 only up to step 13.

> R1. Stored E 6. Active rolls: roll 1 (die 4): E 6 → 4; roll 2 (die 5): E 4 → 2, released. Quiet steps 3 to 13: no cue given, no reentry.

Ask: *Has this simulation resolved?*

- *Yes, eleven steps with nothing.* Ask: was anything given that could have brought it back? (No cue at all.)
- *Can't tell.* Ask why, precisely. Aim for: a resolved and a dormant simulation both predict silence when no cue is given.

Reveal step 14: high cue (5), die 4: 6 + 5 + 4 = 15 ≥ 13 → **reentry**. A reader who had stopped at step 13 and written "resolved" would have been wrong.

## Mini-Lesson (11 minutes)

Script: *Read the Exploratory 5.0 sentence on the board: telling a dormant loop from a resolved one is an open methodological problem. Today you will see why, in a model small enough to hold in your hand.* Walk through the card rules 1–5 with one die, using R1's numbers.

*Two accounts of a quiet run: dormant or resolved. When no cue is given, both say 'nothing happens'. So silence, however long, cannot pick between them. Only something that one account allows and the other forbids can: a reentry after a cue is forbidden if resolved.*

*Now the awkward part. What if we cue and nothing happens? If the simulation is dormant, it still might not come back: that depends on the chance in the table. Each miss makes 'dormant' less likely, but unless the chance was 1, it never makes it impossible.*

### Worked example

Record R2: stored E 7; released on roll 3; quiet steps 4 to 33 (30 steps); no cue ever given.

| Question | Answer |
|---|---|
| What does a dormant simulation predict for these 30 steps? | No reentry (nothing can trigger it) |
| What does a resolved simulation predict? | No reentry |
| Does the record discriminate? | No: both predict exactly what was seen |
| What probe would discriminate in this model? | One high cue: stored 7 + 5 = 12, so any die (≥ 1) gives ≥ 13; reentry is certain if dormant. Reentry → dormant; no reentry → resolved |
| What carries over to minds? | Only the first three rows. The certainty in row 4 comes from rule 4, which we wrote |

### Non-example

*R2 ran for 30 quiet steps, three times longer than R1's quiet spell before it came back, so R2 has surely resolved.* This looks like reasoning from evidence, but the length of a silence with no cue tells us nothing in this model: rule 3 says nothing happens on a quiet step, whatever the hidden card says. Length of silence is not a test.

## Workshop (20 minutes)

### Guided practice

Probe results (printout). In these probe logs the cue dice were rolled behind a screen and not written down: the log shows only which cues were given and whether the simulation came back. That is deliberate. With a mind there is nothing like the die to read, and if the die *were* recorded, a miss with a low face would tell us nothing at all (a dormant run rolling that face would have missed too). For each probe: did reentry happen? Does the result discriminate? If dormant, how likely was this result?

| Probe | Stored E | Cues given | Reentry? |
|---|---|---|---|
| P1 | 5 | three low cues (steps 5, 10, 15) | no |
| P2 | 5 | three high cues (steps 5, 10, 15) | no |
| P3 | 8 | one high cue (step 5) | no |
| P4 | 6 | one low cue (step 5) | yes |

Teacher move for P3: let students notice that stored 8 + high 5 = 13 before the die is even added, so every face reaches 13 and a dormant run would have had to re-enter under rule 4. Since it did not, the hidden card must say resolved. Spend the most time here; it is where the model's built-in certainty shows.

Expected answers:
- P1: no discrimination. If dormant, chance of missing a low cue at stored 5 is 5/6; three misses: (5/6)³ = 125/216 ≈ 0.58. Missing was more likely than not even if dormant.
- P2: does not prove resolved. If dormant, chance of missing one high cue at stored 5 is 1/3; three misses: (1/3)³ = 1/27 ≈ 0.04. *Dormant* is now unlikely in this model, not impossible.
- P3: discriminates, but only in the model: a dormant stored-8 simulation always re-enters at a high cue (rule 4), so no reentry means resolved. Built in by construction.
- P4: discriminates: reentry happened, which a resolved simulation forbids. Dormant.

### Independent application

A run with stored E 5 has gone quiet for 20 steps with no cue. You may give at most three cues. Write a probe plan (which steps, which overlap) that makes reentry as likely as possible if the simulation is dormant, give the chance that all three cues miss if it is dormant, and write two sentences: what a reentry would show, and what three misses would and would not show.

Expected answer: three high cues (any steps after release, written exactly, e.g. quiet steps 21, 22, 23). Chance all miss if dormant: (1/3)³ = 1/27 ≈ 0.037. A reentry would show the simulation was dormant (resolved forbids it). Three misses would make *dormant* unlikely in this model (about 1 chance in 27) but would not show *resolved*; and the 1/27 itself comes from our rule 4, so it says nothing about how often real dormant content returns. Low cues are a weaker plan: (5/6)³ ≈ 0.58.

## Discussion (8 minutes)

1. *Could we just run the quiet phase for 1,000 steps to be sure?*

   *Expected reasoning:* No. With no cue, dormant and resolved predict the same silence at every step; more silence adds nothing.

   *Common wrong answer:* ‘Yes, eventually it would come back.’

   *Response:* In this model nothing brings it back except a cue; and in the Exploratory description, reactivation needs conditions such as "contextual overlap" (Exploratory 2.3), not just time.

2. *Why is "resolved" never proven in the real problem, while P3 proved it in the model?*

   *Expected reasoning:* Because we wrote a rule that makes reentry certain at a high cue for stored E ≥ 7. Neither edition gives any such rule; Core 3.2 says only that reentry is "expected to depend on" the two factors. Without a certainty, a miss can only lower the chance of "dormant".

   *Common wrong answer:* ‘Because the model is more accurate than a mind.’

   *Response:* The model is simpler, not more accurate; its certainty is ours.

3. *Is the dormant-versus-resolved problem a Core claim, an Exploratory claim, or ours?*

   *Expected reasoning:* The sentence naming it as an open methodological problem is from Exploratory 5.0. The Core does not discuss it in those words, though its definition of reentry (Core 3.2) and its phrase "disappearing without remainder" (Core 4.3) raise the same question.

   *Common wrong answer:* ‘The Core says loops can stay dormant forever.’

   *Response:* Find that sentence in the Core. It is not there.

## Exit and Close (4 minutes)

**Exit ticket**
1. A record shows 40 quiet steps and no cue. Can it show the simulation resolved? One reason.
2. Stored E 6, one high cue, die 1. Total? Reentry? Does a miss here prove resolved?
3. Which kind of result discriminates between dormant and resolved in every case: a reentry or a miss?

**Answers**
1. No: with no cue, dormant and resolved both predict silence.
2. 6 + 5 + 1 = 12 < 13 → no reentry. It does not prove resolved: with a 1 on the die a dormant run would have missed too, and before the roll a dormant run at stored 6 misses a high cue with chance 1/6.
3. A reentry (resolved forbids it). A miss discriminates only where the model makes reentry certain.

Close: *Next lesson you design a full reentry investigation in this model, varying stored E and cue overlap the way Fernhill varied them, and you write down what it can never show.*

## Support and extension

- **Support:** a two-row prediction strip for each probe: *if dormant, I expect … (chance …)* / *if resolved, I expect …*. If both rows say the same thing, the probe does not discriminate.
- **Extension:** for stored E 5, find the smallest number of high cues that makes the chance of all-miss-if-dormant below 1 in 100. ((1/3)⁴ = 1/81 ≈ 0.012; (1/3)⁵ = 1/243 ≈ 0.004 → five cues.) Then write why no number of cues reaches zero, and why this is the model's version of the Exploratory 5.0 open problem.

## Homework notes

New invented records in the extended Gate Box.

- Task 1 (2 points): a 25-step silent record with no cue cannot show resolved (1) because a dormant and a resolved simulation both predict no reentry when no cue is given (1).
- Task 2 (2 points): of H1 (stored 9, one low cue, die 2, total 13 → reentry), H2 (stored 6, two low cues, dice 2 and 4, totals 10 and 12 → no reentry), H3 (stored 7, no cue, 15 steps): H1 discriminates (1): reentry is forbidden if resolved, so H1 was dormant (1). H2 and H3 do not.
- Task 3 (1 point): for H2, chance of two misses if dormant at stored 6, low cue: (2/3)² = 4/9 ≈ 0.44 (1). Accept 0.44 or 44%.
