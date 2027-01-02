# Lesson 28 — Answering a Challenge
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | What makes a reply to a challenge actually answer it? |
| **By the end** | Students classify replies to a challenge as engaging, restating, or conceding and bounding, with a one-line reason; and write their own reply to a challenge that either engages the specific point or concedes it and narrows the conclusion. |
| **Source** | Core 2.5 Core Integration and Persistence Structure; Core 4.6 Scope of Empirical Specification |
| **Before** | [Lesson 27 — Judging with Conclusions Hidden](Lesson_27_Judging_With_Conclusions_Hidden.md) |
| **After** | [Lesson 29 — The Whole Structure on One Page](Lesson_29_The_Whole_Structure_On_One_Page.md) |
| **Student material** | [Printout](Printouts/Lesson_28_Printout.md) · [Homework](Homework/Lesson_28_Homework.md) |
| **Materials** | Printout 28 (the ferry-notice opener, Cass's worked example, Ola's five-part argument, Tegan's swing-bridge trace run from two starts, five challenge cards C1–C5, six replies R1–R6, the reply frame); the five challenge cards cut out for the group step |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

An argument is tested when someone challenges it. An **engaging response** is a reply to a challenge that answers the specific point raised. Two other kinds of reply are contrasted with it:

- **Restating:** repeating the original claim, perhaps in new words, without touching the point raised. It never answers a challenge.
- **Conceding and bounding:** accepting that the point is correct and narrowing the conclusion so it no longer claims what the challenge showed to be wrong.

An engaging response defends the argument against the point; a conceding-and-bounding reply gives ground honestly and keeps what survives. Both are good replies. Restating is the one to train out. A reply that is long and sourced but answers a *different* point than the one raised is not engaging either.

The material is a new argument from Ola, of the Harbour Town Model Club, about a convention the course has never questioned: where a trace starts. Every trace so far has begun from a `Sim(1)` coded from the case description. Ola proposes fixing it instead.

> **Ola's argument.** (1) Start every trace at `Sim(1)` = 5, the middle of the 0–10 scale, instead of coding `Sim(1)` from the case; the weights, θ and rules T1–T3 are unchanged. (2) The Core gives no starting value: no passage says how the first simulation of a run is coded, and Core 4.6 says the account "does not fix a single observational scheme". (3) Permitted: a starting code fixed before the run sits at the level of "coding labels" (Core 4.6); no Core 3.4 defining condition is removed. (4) No cost to testability: a coder can no longer pick a start that suits the record, and the start washes out at the first release anyway. (5) Under the course conventions, a fixed start of 5 is a permitted adaptation that costs no testability.

One challenge has real force, and students compute it. Tegan, an invented skipper, waits below the Harbour Town swing bridge for it to open (0 = "the bridge is certainly not opening now", 10 = "the bridge is certainly opening now"). The case description says she expects it to open within a minute, which the coder put at `Sim(1)` = 8. Weights (0.5, 0.3, 0.2), θ = 5 (classroom conventions, not manuscript values). Run the trace from both starts:

| Cycle | `Input(t)` | `Minfo(t)` | `E(t)` | F, coded start 8 | `Sim(t+1)` | F, fixed start 5 | `Sim(t+1)` |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 5 | 7 | 1.5 + 1.5 + 1.6 = 4.6 | 8 (persist) | 1.5 + 1.5 + 1.0 = 4.0 | 5 (persist) |
| 2 | 5 | 6 | 3 | 2.5 + 1.8 + 1.6 = 5.9 | 6 (release) | 2.5 + 1.8 + 1.0 = 5.3 | 5 (release) |
| 3 | 7 | 6 | 6 | 3.5 + 1.8 + 1.2 = 6.5 | 6 (persist) | 3.5 + 1.8 + 1.0 = 6.3 | 5 (persist) |
| 4 | 8 | 7 | 2 | 4.0 + 2.1 + 1.2 = 7.3 | — | 4.0 + 2.1 + 1.0 = 7.1 | — |

The gap is 0.6 in cycles 1 and 2 (0.2 × 3), and the release does not erase it: 5.9 rounds to 6 but 5.3 rounds to 5, so the next simulation still differs by 1 and the gap settles at 0.2. So Ola's "washes out at the first release" is false for this trace. Whether a start washes out depends on whether the two runs' F values round to the same whole number at the first release.

**The misunderstanding this lesson prevents:** "A strong reply is one that doesn't give anything up." Conceding a correct point and bounding the conclusion is often the strongest reply available — and repeating the claim more firmly is never a reply at all.

## Opening Problem (7 minutes)

On the board, an invented Harbour Town notice and a challenge:

> **Notice.** The 8:05 ferry always leaves on time.
> **Challenge.** It left late on two mornings last month.

Three replies:
- (i) ‘The 8:05 always leaves on time.’
- (ii) ‘Both late mornings had harbour fog warnings; on every morning without a warning it left on time.’
- (iii) ‘True. The notice should say it leaves on time on mornings without a fog warning.’

Students label each reply: *answers the point* or *doesn't*.

Likely answers and what to do:
- Most mark (i) as not answering. Ask why: it says the same thing again. Name it: **restating**.
- Some mark (ii) as "making excuses". Ask: does it deal with the two late mornings? Yes — it explains them and checks the other mornings. Name it: **engaging**.
- Some think (iii) "loses". Ask: is the new notice true? Is it still useful? Name it: **conceding and bounding**.

## Mini-Lesson (11 minutes)

Script: "Before you reply to a challenge, underline the exact point it makes — one phrase. Then ask: does my reply mention that point? If not, I'm restating, or answering something else. If it does: can I show the point is wrong, or does it hold? If it holds, concede it and cut my conclusion down to what survives."

Write the three definitions and the two-step check on the board: *underline the point → reply to that point (defend, or concede and bound)*.

### Worked example

Invented student Cass argues: ‘Code `E(t)` only in steps of 2 (0, 2, 4, 6, 8 or 10), because two coders agree more often when there are fewer steps. This changes only a coding label, so it is permitted (Core 4.6), and it costs no testability.’ Challenge: ‘With steps of 2 no moment can be coded 5, so for a moment on the edge the coder, not the record, decides which side of θ = 5 it falls.’ Point underlined: *the coder decides which side of θ an edge moment falls*.

| Reply | Type | Why |
|---|---|---|
| ‘Coding in steps is a coding label, and Core 4.6 permits coding labels.’ | Restating | The challenge did not dispute that steps are a coding label; it said the coder now decides edge moments. The reply does not touch that. |
| ‘My proposal comes with an edge rule fixed before any run: a moment between two steps takes the higher one, as halves do on release. So a written rule, not the coder, places it, and θ = 5 still sits between 4 and 6.’ | Engaging | It answers exactly the edge point, with a rule fixed in advance. |
| ‘Agreed: a moment a coder would have put at 5 must now go to 4 or 6, and that decides persist or release. My conclusion holds only with an edge rule written before the run; without one, I withdraw "no cost".’ | Conceding and bounding | It accepts the point and narrows the claim to coding with a stated edge rule. |

### Non-example

Challenge C1 to Ola (below): ‘Core 4.6 does not permit eliminating "content-identifiable simulation". A start of 5 for every case no longer says what anyone expects.’ Reply: ‘In Tegan's trace the gap shrinks from 0.6 to 0.2 after the release, so the start hardly matters.’ The reply is correct, computed and relevant to Ola's argument — but it answers C2, not C1. The point about content is untouched. Not engaging.

## Workshop (20 minutes)

### Guided practice

Read Ola's argument, Tegan's trace and the five challenge cards together:

- **C1.** ‘Core 4.6 does not permit eliminating "content-identifiable simulation". A start of 5 for every case no longer says what anyone expects.’
- **C2.** ‘The start does not wash out. In Tegan's trace, the coded start 8 ends at F = 7.3 and the fixed start 5 at 7.1.’
- **C3.** ‘`Sim(t)` is a declared variable. Core 4.6 lists "coding labels" and "parameter values", not setting a variable's first value.’
- **C4.** ‘A start of 5 is just as much a choice as a coded start; you have only moved the choice from the coder to whoever wrote the rule.’
- **C5.** ‘If every trace starts at 5, the first cycle no longer tells two cases apart.’

Classify six replies together. Students underline each challenge's point first, then label, then write a one-line reason. Expected:

| Reply | To | Text | Type | Reason |
|---|---|---|---|---|
| R1 | C1 | ‘What the simulation is about stays identified: on Tegan's scale, 5 means "the bridge is as likely to open now as not". The rule fixes how strong the expectation starts, not what it is an expectation of.’ | Engaging | Answers the content point by separating what is expected from how strongly. |
| R2 | C1 | ‘Fixing the start is a coding label, which Core 4.6 permits.’ | Restating | Repeats part 3; says nothing about content. |
| R3 | C2 | ‘Agreed: here the start still changes the final F by 0.2. I withdraw "washes out" from part 4; part 4 now says only that a fixed start removes a value a coder could choose after seeing the record.’ | Conceding and bounding | Accepts the computed difference and narrows part 4 to what survives. |
| R4 | C2 | ‘The gap shrinks from 0.6 to 0.2 after the release and comes from 5.9 rounding up to 6. Both runs are fixed before any record is seen, so a record can contradict either; a difference between two runs is not a cost to testability.’ | Engaging | Takes the computed point and shows where it lands: on the run, not on testability. |
| R5 | C3 | ‘Core 4.6 permits coding labels, and fixing a start is coding.’ | Restating | Asserts the very thing C3 disputes, with no reason. |
| R6 | C3 | ‘The course's 0–10 values are codes it chose (C1); fixing the first one is a coding choice made before the run. Even on a narrow reading of "coding labels", the change removes nothing on Core 4.6's not-permitted list, and silence is not prohibition.’ | Engaging | Answers the "variable, not label" point with a reason, and adds a fallback. |

Point out that R3 and R4 both answer C2 well, in different ways: one concedes and narrows part 4, the other defends it.

### Independent application

Students write their own replies to **C4** and **C5** on the reply frame (underline the point · type of reply chosen · reply · one-line check: "does my reply mention the underlined point?").

Expected answers for the teacher:
- **C4** (point: *the choice has only moved*). Engaging: ‘The difference is when the choice is made. The rule fixes 5 once, before any record, for every case, so it cannot be tuned to a record; a coded start is chosen case by case, and could be chosen after the record is known.’ A conceding-and-bounding reply is also acceptable: ‘Agreed that 5 is a choice. My claim is only that it is made once and in advance, which is what a testable claim needs (Lesson 11).’
- **C5** (point: *the first cycle no longer tells cases apart*). Best as conceding and bounding: ‘Agreed: the `Sim(t)` contribution in cycle 1 is 0.2 × 5 = 1.0 in every case, so until a release, cases differ only through `Input(t)` and `Minfo(t)`. My conclusion claims only that the change is permitted and costs no testability; it does not claim the change keeps everything a coded start shows.’ An engaging reply is also acceptable: ‘Cycle 1 still tells cases apart through `Input(t)` and `Minfo(t)`, and after the first release `Sim(t)` comes from each case's own F.’ A reply that only says ‘5 is in the middle of the scale’ does not mention the point.

## Discussion (8 minutes)

1. "Is conceding a point a way of losing the argument?"
   *Expected reasoning:* Strong answer: no — R3 ends with a true, narrower part 4 that C2 cannot knock over; the argument that remains still reaches its verdict. Common wrong answer: "Yes, never concede." Respond: an argument that refuses a correct point is now wrong; the bounded one is right.
2. R5 and R6 both reply to C3. What exactly does R6 do that R5 doesn't?
   *Expected reasoning:* R6 gives a reason — the course's numbers are codes it chose, and the first one is fixed before the run — and adds a fallback using the not-permitted list; R5 asserts the disputed claim. Common wrong answer: "R6 is longer." Respond: length is not the test; mentioning the point with a reason is.
3. Which of the five challenges is strongest, and how can you tell?
   *Expected reasoning:* C2 — it is the only one backed by a computed difference that forces a change to Ola's argument (part 4's "washes out" has to go). C1 is serious too, because it points at Core 4.6's not-permitted list, but R1 answers it by separating what is expected from how strongly. Common wrong answer: C3, because it "sounds technical". Respond: R6 answers C3 with one fact about where the codes come from.

## Exit and Close (4 minutes)

**Exit ticket**
1. Challenge: ‘Your trace used θ = 5, but the Core gives no threshold value.’ Reply: ‘Correct — θ = 5 is a classroom convention; my conclusion is stated for θ = 5 only.’ Which type?
2. Challenge: same as item 1. Reply: ‘The Core names a persistence threshold in 2.5, so my trace follows the Core.’ Which type, and why?
3. Define engaging response.

**Answers**
1. Conceding and bounding.
2. Restating, or at best answering a different point: the challenge was about the *value* 5; the Core names a threshold but gives no value, and the reply does not mention the value.
3. A reply to a challenge that answers the specific point raised.

Close: "Every argument this quarter is now argued, steelmanned, judged and defended. Next lesson we step back and put the whole formal system on one page — with every source and every convention in its place."

## Support and extension

**Support.** Give students the five challenges with the point already underlined for C1 and C2, so they practise the second step first. Offer the reply frame with three tick-boxes (defend / concede and bound / I am repeating myself — rewrite).

**Extension.** Write the strongest challenge to Ola's argument that none of C1–C5 raises, then Ola's best reply. (One route: on Tegan's scale, is 5 really a neutral start, or does "as likely to open now as not" carry an expectation of its own?)

## Homework notes

[Homework 28](Homework/Lesson_28_Homework.md), invented **Quayside fish market**; invented student Bex argues that adding a fading rule with d = 1 (classroom convention) to every trace is a permitted adaptation, citing Core 2.5 "Conditions of fading".

- **Task 1 (3 points, 1 each).** Challenge: ‘Core 2.5 gives no fading rate, so d = 1 is made up.’ Reply A ‘Core 2.5 names conditions of fading, so the rule is in the Core.’ → restating (it does not address the *value*). Reply B ‘Yes, d = 1 is a classroom convention; my claim is only that adding a fading condition is permitted, and every conclusion I draw is stated for d = 1.’ → conceding and bounding. Reply C ‘The value is a parameter value, which Core 4.6 permits; any value of d, fixed before the run, keeps the rule permitted, so the point about the value being invented does not affect the permitted verdict.’ → engaging. Award 1 point per correct type with a reason that mentions the point.
- **Task 2 (2 points).** Challenge: ‘Adding fading changes when simulations are released, so your traces will no longer match the old ones.’ 1 point: underlines/identifies the point (traces change). 1 point: an engaging reply (e.g. ‘Yes, and that is the intended effect: Core 2.5 names conditions of fading as a dimension of the model; a changed trace is a different run, not an error’) or a conceding-and-bounding one (e.g. ‘Agreed; conclusions from fading runs must not be compared with non-fading runs as if they were the same model’). A reply that only repeats ‘it is permitted’ earns 0 for the second point.
