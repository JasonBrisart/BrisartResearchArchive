# Lesson 6 — Why Two Runs Differ

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | When two runs of "the same" case disagree, where can the difference come from? |
| **By the end** | Students diagnose a pair of disagreeing runs by checking codes, scale, weights and arithmetic in order, name the source of the difference, and say which sources Core 4.6 lists as permitted adaptations and which are simply errors. |
| **Source** | Core 4.6 Scope of Empirical Specification (permitted adaptations: "parameter values", "coding labels"); Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 5 — Same Inputs, Same Output](Lesson_05_Same_Inputs_Same_Output.md) |
| **After** | [Lesson 7 — Objections That Miss](Lesson_07_Objections_That_Miss.md) |
| **Student material** | [Printout](Printouts/Lesson_06_Printout.md) · [Homework](Homework/Lesson_06_Homework.md) |
| **Materials** | Printout (four Harbour Town run-pair cards a–d with both groups' full working, the diagnosis checklist, four Platform 2 run pairs e–h); one set of run-pair cards a–d per group of three |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 5 showed that in the fixed-weight classroom model (classroom convention, not a manuscript value), identical runs must agree. Turn that round: **if two runs disagree, something in them was not identical.** There are only four places to look, and checking them in a fixed order makes diagnosis quick:

1. **Codes** — did both runs code the case with the same values? (Two careful coders can turn "a faint horn" into 2 or 3.)
2. **Scale** — did both runs use the same 0–10 scale (convention C1)?
3. **Weights** — did both runs use the same weight set (convention C2)?
4. **Arithmetic** — is every product and the sum correct?

The first three are choices. The fourth is a mistake. That difference matters: a choice can be stated and defended; a mistake is corrected.

Core 4.6 gives the course a vocabulary for choices. It says the account "does not fix a single observational scheme", and: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings." (Core 4.6). The Core does not define these items, so matching our choices to them is **the course's reading of Core 4.6**, not something the Core states. On that reading, different weights are different **parameter values**, and recording on 0–100 instead of 0–10 changes the **coding labels** (a student who calls a scale change "equivalent measurement channels" is offering another defensible reading). A disagreement over whether the horn is a 2 or a 3 is a difference in how a feature of the scene is mapped to a number; the closest item on the Core's list is "feature mappings", although the Core does not discuss disagreements between coders. An arithmetic slip is on no list: it is an error, not an adaptation.

Being permitted does not make a choice correct. Core 4.6 says such adaptations leave the framework intact; it does not say which weights or which scale are right.

**The misunderstanding this lesson exists to prevent:** "If two runs give different answers, the case (or the character) must have changed — or one group must be wrong." In the pairs below the case is identical every time; the differences live in the runs.

**Term defined in this lesson:**
- **run** — One calculation of the classroom model on one set of inputs, with one set of weights and conventions.

## Opening Problem (7 minutes)

Board:

> Two invented groups ran Tamsin's Pier 3 cycle at 8:04, from the same description of the scene. Group Gull got `F(t)` = 4.6. Group Tern got `F(t)` = 5.1. Tamsin's scene did not change. List every reason you can think of for the difference.

Pairs list for three minutes. Collect answers and sort them on the board into four unlabelled groups that turn out to be codes / scale / weights / arithmetic.

Likely answers:
- "One of them made a mistake." Possible; it goes in the arithmetic group.
- "They used different weights." Possible; weights group.
- "They read the fog differently." Possible; codes group.
- "Tamsin felt different the second time." Ask: *Did the scene or the person change between the runs? Both groups worked from the same written description.* The runs are calculations on that description; nothing in them can change by itself.

Reveal the answer at the end of the Mini-Lesson (pair a: Tern coded `Input(t)` as 3).

## Mini-Lesson (11 minutes)

Script:

*A run is one calculation of the classroom model on one set of inputs, with one set of weights and conventions. Lesson 5 says identical runs agree. So disagreeing runs differ in at least one of four places. Check them in order: codes, scale, weights, arithmetic. Stop when you find a difference — then check the rest anyway, because there can be two.*

Read Core 4.6's permitted list aloud. *The Core lists these items without defining them. On the course's reading, two of them name things we change in the classroom model: parameter values — our weights; coding labels — our scale. That is our reading, not the Core's wording. Arithmetic is not on the list under any reading.*

### Worked example

Pair a (printed in full on the printout):

| | Group Gull | Group Tern |
|---|---|---|
| Codes (`Input(t)`, `Minfo(t)`, `Sim(t)`) | (2, 8, 6) | (3, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 1.5 + 2.4 + 1.2 |
| `F(t)` | 4.6 | 5.1 |

Diagnosis, step by step: Codes — differ (`Input(t)` 2 vs 3). Scale — same. Weights — same. Arithmetic — both correct. **Source: input coding.** Both runs are correct calculations; they disagree about how to code the faint horn. Closest Core 4.6 item: feature mappings (with the caution above). The difference of 0.5 is exactly w1 × (3 − 2) = 0.5 × 1.

Pair d (quick second example, also printed):

| | Group Gull | Group Skua |
|---|---|---|
| Codes | (2, 8, 6) | (2, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 1.0 + 2.0 + 1.2 |
| `F(t)` | 4.6 | 4.2 |

Codes, scale and weights are the same; Skua wrote 0.3 × 8 as 2.0. **Source: arithmetic slip** — an error, not an adaptation. Skua's run is corrected to 4.6.

### Non-example

*"Gull and Tern disagree, so the classroom model is not conditionally deterministic."* It sounds like a fair test of Lesson 5. It is not: conditional determinism promises agreement only when the inputs, weights and conventions are identical, and in pair a the inputs were not identical. The disagreement is exactly what the property predicts when an input differs.

## Workshop (20 minutes)

### Guided practice

Groups of three take run-pair cards b and c. Use the diagnosis checklist on the printout: a four-row table (Codes / Scale / Weights / Arithmetic), each with "same or different?" and "evidence", then "Source" and "Core 4.6 item or 'error'".

Pair b:

| | Group Gull | Group Heron |
|---|---|---|
| Codes | (2, 8, 6) | (2, 8, 6) |
| Scale | 0–10 | 0–10 |
| Weights | (0.5, 0.3, 0.2) | (0.2, 0.3, 0.5) |
| Working | 1.0 + 2.4 + 1.2 | 0.4 + 2.4 + 3.0 |
| `F(t)` | 4.6 | 5.8 |

Expected: weights differ; arithmetic correct in both. Source: weights. Core 4.6: "parameter values". Neither group is wrong.

Pair c:

| | Group Gull | Group Puffin |
|---|---|---|
| Codes | (2, 8, 6) | (20, 80, 60) |
| Scale | 0–10 | 0–100 |
| Weights | (0.5, 0.3, 0.2) | (0.5, 0.3, 0.2) |
| Working | 1.0 + 2.4 + 1.2 | 10 + 24 + 12 |
| `F(t)` | 4.6 | 46 |

Expected: scale differs; the codes differ only because of the scale (each is ten times larger). Source: scale. Course's reading of Core 4.6: "coding labels" (accept "equivalent measurement channels" with a reason). 46 on 0–100 is the same position as 4.6 on 0–10; the runs agree once converted. Ask: *Is this pair really a disagreement at all?*

### Independent application

Each student diagnoses four run pairs on Odile's Platform 2 cycle. The reference run is `Input(t)` = 9, `Minfo(t)` = 4, `Sim(t)` = 3, scale 0–10, weights (0.3, 0.5, 0.2), `F(t)` = 2.7 + 2.0 + 0.6 = 5.3. Each pair gives the second group's full sheet on the printout.

| Pair | Second group's sheet | Expected source | Core 4.6 item or error |
|---|---|---|---|
| e | codes (9, 4, 5), same scale and weights, 2.7 + 2.0 + 1.0 = 5.7 | codes (`Sim(t)` 3 vs 5) | closest item "feature mappings" |
| f | codes (90, 40, 30), scale 0–100, same weights, 27 + 20 + 6 = 53 | scale | "coding labels" on the course's reading, or "equivalent measurement channels" with a reason (53 on 0–100 matches 5.3) |
| g | codes (9, 4, 3), same scale and weights, 2.7 + 2.0 + 1.2 = 5.9 | arithmetic (0.2 × 3 written as 1.2) | error; corrected value 5.3 |
| h | codes (9, 4, 3), same scale, weights (0.5, 0.3, 0.2), 4.5 + 1.2 + 0.6 = 6.3 | weights | "parameter values" |

## Discussion (8 minutes)

1. *In pair c, which group is right?*
   *Expected reasoning:* Strong: both; they used different coding labels for the same positions, and converting 46 to the 0–10 scale gives 4.6. Common wrong answer: "Gull, because 0–10 is the course scale." Respond: the course chose 0–10 for convenience; Core 4.6 lists coding labels as a permitted adaptation.

2. *Which of pairs a–d tells us anything about Tamsin?*
   *Expected reasoning:* Strong: none; every difference came from the groups' choices (codes, scale, weights) or a slip; the scene description was identical. Common wrong answer: "Pair a, because Tern noticed the horn more." Respond: Tern did not notice anything; Tern *coded* the written description differently. The scene is invented and fixed.

3. *Core 4.6 permits different parameter values. Does that mean every weight set is equally good?*
   *Expected reasoning:* Strong: no; "permitted" means the change does not break the framework, not that the values are supported; whether records can choose between weight sets is Lesson 8's question. Common wrong answer: "Yes, the Core says any values are fine." Respond: the Core's sentence is about what counts as an adaptation, not about which values fit any records.

## Exit and Close (4 minutes)

**Exit ticket**
1. Name the four places to check, in order.
2. Two runs: codes (4, 6, 8), weights (0.4, 0.2, 0.4), `F(t)` = 6.0; and codes (4, 6, 8), weights (0.4, 0.2, 0.4), `F(t)` = 5.6. Source of the difference?
3. Is that source on Core 4.6's permitted list?

**Answers**
1. Codes, scale, weights, arithmetic.
2. Arithmetic: codes, scale and weights match; the correct value is 1.6 + 1.2 + 3.2 = 6.0, so the 5.6 run contains a slip.
3. No: a slip is an error, not an adaptation.

Closing sentence: "Today's differences were all in our runs. Next lesson, people object to the whole idea of 'same inputs, same output'. We find out which objections actually hit something — and what they hit."

## Support and extension

**Support.** Give students the diagnosis checklist with the first column filled in and a highlighter rule: highlight any cell where the two sheets differ, row by row, before deciding anything. For students who stop after finding one difference, add a fifth row: *Did I check the remaining rows?*

**Extension.** Pair x: Group Gull (2, 8, 6), weights (0.5, 0.3, 0.2), `F(t)` = 4.6; Group Kittiwake reports only *"`F(t)` = 5.8"*, with no working. List explanations that fit, and test whether a change in a single whole-number code on the 0–10 scale could be one of them. (Answers: weights (0.2, 0.3, 0.5) give 5.8; two code changes can, e.g. (4, 8, 7) with weights A gives 2.0 + 2.4 + 1.4 = 5.8; a slip is possible. No single code change works with weights A: the gap of 1.2 would need `Input(t)` = 4.4 (not a whole number), or `Minfo(t)` = 12 or `Sim(t)` = 12 (off the scale).) Ask: *What is the minimum a group must report for a run to be checkable?* (Codes, scale, weights and working.)

## Homework notes

The homework uses a new invented case: Oskar, a lock-keeper's assistant at the Harbour Town lock gate, expects the gate to open (0 = "certainly not opening now", 10 = "certainly opening now"). Reference run: codes (6, 3, 7), scale 0–10, weights (0.4, 0.4, 0.2), `F(t)` = 2.4 + 1.2 + 1.4 = 5.0.

- **Task 1 (2 points, ½ per pair; source and the Core 4.6 item or "error" both needed for the half).** Pair i: codes (6, 5, 7), 2.4 + 2.0 + 1.4 = 5.8 → codes (`Minfo(t)` 3 vs 5); closest Core 4.6 item "feature mappings" (accept "a coding choice, not on the list as such" if the student explains). Pair ii: weights (0.2, 0.4, 0.4), 1.2 + 1.2 + 2.8 = 5.2 → weights; "parameter values". Pair iii: codes (60, 30, 70), scale 0–100, 24 + 12 + 14 = 50 → scale; "coding labels" on the course's reading (accept "equivalent measurement channels" with a reason; 50 on 0–100 matches 5.0). Pair iv: same codes, scale and weights, 3.0 + 1.2 + 1.4 = 5.6 → arithmetic (0.4 × 6 written as 3.0); error, corrected value 5.0.
- **Task 2 (1 point).** None of the differences tells us anything about Oskar: every difference is in the runs (choices or a slip), and the case description was the same.
- **Task 3 (2 points).** (a) Reference weights, new codes: 0.4·8 + 0.4·3 + 0.2·7 = 3.2 + 1.2 + 1.4 = 5.8. New weights, reference codes: 0.2·6 + 0.4·3 + 0.4·7 = 1.2 + 1.2 + 2.8 = 5.2. (Check the fifth run: 1.6 + 1.2 + 2.8 = 5.6.) (1 point for both.) (b) Changing codes first gives +0.8 then −0.2 (5.0 → 5.8 → 5.6); changing weights first gives +0.2 then +0.4 (5.0 → 5.2 → 5.6). The share credited to the codes is 0.8 one way and 0.4 the other, because the effect of a code depends on the weight it is multiplied by. So the diagnosis should report both sources (codes and weights), not a share for each (1 point; the two paths, or the weight × code reason, must be given).
