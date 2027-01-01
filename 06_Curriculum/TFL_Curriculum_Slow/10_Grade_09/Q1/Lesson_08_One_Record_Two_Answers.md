# Lesson 8 — One Record, Two Answers

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Can one record tell us the weights? |
| **By the end** | Students test weight sets against a single invented record, show that more than one set fits, write the condition every fitting set must meet, and state in one sentence what one record shows and what it does not. |
| **Source** | Core 2.5 Core Integration and Persistence Structure (relative integration weights, no values); Core 4.6 Scope of Empirical Specification ("does not fix a single observational scheme") |
| **Before** | [Lesson 7 — Objections That Miss](Lesson_07_Objections_That_Miss.md) |
| **After** | [Lesson 9 — Variable Closure](../Q2/Lesson_09_Variable_Closure.md) |
| **Student material** | [Printout](Printouts/Lesson_08_Printout.md) · [Homework](Homework/Lesson_08_Homework.md) |
| **Materials** | Printout (the Pier 3 record card, the weight-testing table, the substitution steps with gaps, the fitting-sets table, the Platform 2 record); calculators allowed |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

So far the course has chosen weights and calculated `F(t)`. Today the direction is reversed: given a record that includes `F(t)`, can we work out the weights? With one record the answer is no — not uniquely. One equation with three unknowns (two, once the weights must add to 1) leaves many solutions. The weights are **underdetermined** by the record.

Two things are worth seeing exactly:
- **One record still does something.** It rules out weight sets that do not fit, and it ties the remaining weights together by a condition. In the Pier 3 record below, every fitting set has `w2 + 2·w3 = 1` (and, as it turns out, `w1 = w3`). The course's familiar set (0.5, 0.3, 0.2) does not fit.
- **The record itself is invented and coded.** The Core describes no way of recording `F(t)`; it "does not fix a single observational scheme" (Core 4.6), and Core 2.5 names relative integration weights without values. Everything in today's record — the codes, the scale, the weighted-sum form it is tested against — is classroom convention, not a manuscript value. The lesson is about what a record *could* show under the classroom model, not about anyone's real weights.

A word clash to head off: Core 2.4 uses "underdetermined" for *input* ("when input remains underdetermined" — the evidence does not settle what is happening). The course's term applies to *parameter values* and *records*. Same word, different object; say which one you mean.

**The misunderstanding this lesson exists to prevent:** "One record is enough to know the weights." One equation feels like an answer, especially when the first set tried fits.

**Term defined in this lesson:**
- **underdetermined** — Said of parameter values when the available records fit more than one set of values.

## Opening Problem (7 minutes)

Board (also the record card on the printout):

> **Invented record, Pier 3.** Coded on the 0–10 scale (classroom convention, not a manuscript value): `Input(t)` = 4, `Minfo(t)` = 6, `Sim(t)` = 8, and the record gives `F(t)` = 6.0.
>
> Which weights produced this? Find a valid weight set (each at least 0, sum 1) that gives exactly 6.0.

Pairs try for four minutes. Collect every set that works on the board.

Likely answers:
- (0.4, 0.2, 0.4): 1.6 + 1.2 + 3.2 = 6.0. Fits.
- (0.2, 0.6, 0.2): 0.8 + 3.6 + 1.6 = 6.0. Fits.
- (0.5, 0.3, 0.2): 2.0 + 1.8 + 1.6 = 5.4. Does not fit — useful to have on the board.
- (1/3, 1/3, 1/3): 6.0 exactly (the average of 4, 6, 8). Fits — welcome it; it is a third answer.
- "We found one, so that's the answer." Point to the board: *Which of the fitting sets is the answer?*

## Mini-Lesson (11 minutes)

Script:

*The board has at least two — probably three — different weight sets that all give 6.0. The record cannot tell them apart. When the records fit more than one set of values, we say the values are underdetermined.*

*But the record is not useless. It ruled out (0.5, 0.3, 0.2). Let's find exactly which sets it allows.*

### Worked example

Test two sets in a table, then derive the condition.

| Weights (w1, w2, w3) | `Input(t)` 4 | `Minfo(t)` 6 | `Sim(t)` 8 | `F(t)` | Fits 6.0? |
|---|---|---|---|---|---|
| (0.4, 0.2, 0.4) | 1.6 | 1.2 | 3.2 | 6.0 | yes |
| (0.2, 0.6, 0.2) | 0.8 | 3.6 | 1.6 | 6.0 | yes |
| (0.5, 0.3, 0.2) | 2.0 | 1.8 | 1.6 | 5.4 | no |

Derivation (on the board, one line at a time):

1. `F(t)` = 4·w1 + 6·w2 + 8·w3.
2. The weights add to 1, so w1 = 1 − w2 − w3.
3. Substitute: `F(t)` = 4·(1 − w2 − w3) + 6·w2 + 8·w3 = 4 + 2·w2 + 4·w3.
4. The record says `F(t)` = 6.0, so 4 + 2·w2 + 4·w3 = 6, which gives 2·w2 + 4·w3 = 2, that is **w2 + 2·w3 = 1**.

Check both fitting sets: 0.2 + 2·0.4 = 1 ✓; 0.6 + 2·0.2 = 1 ✓. The non-fitting set: 0.3 + 2·0.2 = 0.7 ✗.

Answer to the lesson's question for this record: no; any valid set with w2 + 2·w3 = 1 fits, so the weights are underdetermined.

### Non-example

*"We tried (0.4, 0.2, 0.4) and it gave exactly 6.0, so those are the weights that produced the record."* It looks like a successful test. The flaw: a fit shows the set is *consistent with* the record, not that it is *the* set; (0.2, 0.6, 0.2) fits equally well. To claim a unique answer, you would need to show that no other valid set fits — and here many do.

## Workshop (20 minutes)

### Guided practice

Using the condition w2 + 2·w3 = 1, fill the fitting-sets table together. Supports on the printout: the steps *choose w3 → w2 = 1 − 2·w3 → w1 = 1 − w2 − w3 → check every weight is at least 0 → check `F(t)`*.

| w3 | w2 = 1 − 2·w3 | w1 = 1 − w2 − w3 | Valid? | `F(t)` check |
|---|---|---|---|---|
| 0 | 1 | 0 | yes | 0 + 6.0 + 0 = 6.0 |
| 0.2 | 0.6 | 0.2 | yes | 0.8 + 3.6 + 1.6 = 6.0 |
| 0.25 | 0.5 | 0.25 | yes | 1.0 + 3.0 + 2.0 = 6.0 |
| 0.4 | 0.2 | 0.4 | yes | 1.6 + 1.2 + 3.2 = 6.0 |
| 0.5 | 0 | 0.5 | yes | 2.0 + 0 + 4.0 = 6.0 |
| 0.6 | −0.2 | 0.6 | no (w2 below 0) | — |

Ask the class to look down the w1 and w3 columns. *What do you notice?* (w1 = w3 in every row. The record pins down that `Input(t)` and `Sim(t)` carry equal weight, and leaves open how much goes to `Minfo(t)`: anything from 0 to 1, with w3 from 0.5 down to 0.)

Sentence frame: *This record rules out ___ and requires ___, but it cannot tell us ___.* Expected: *This record rules out (0.5, 0.3, 0.2) and requires w2 + 2·w3 = 1 (so w1 = w3), but it cannot tell us which of the fitting sets — for example (0.4, 0.2, 0.4) or (0.2, 0.6, 0.2) — is right.*

### Independent application

New invented record, Platform 2: `Input(t)` = 5, `Minfo(t)` = 9, `Sim(t)` = 3, `F(t)` = 5.8 (classroom convention, not a manuscript value).

Tasks: (a) test four sets: (0.5, 0.3, 0.2), (0.8, 0.2, 0), (0.2, 0.4, 0.4), (0.4, 0.4, 0.2); (b) derive the condition every fitting set meets; (c) one sentence stating what the record shows and what it does not.

Expected answers:
- (a) (0.5, 0.3, 0.2): 2.5 + 2.7 + 0.6 = 5.8, fits. (0.8, 0.2, 0): 4.0 + 1.8 + 0 = 5.8, fits. (0.2, 0.4, 0.4): 1.0 + 3.6 + 1.2 = 5.8, fits. (0.4, 0.4, 0.2): 2.0 + 3.6 + 0.6 = 6.2, does not fit.
- (b) `F(t)` = 5·(1 − w2 − w3) + 9·w2 + 3·w3 = 5 + 4·w2 − 2·w3 = 5.8, so 4·w2 − 2·w3 = 0.8, that is **2·w2 − w3 = 0.4**.
- (c) Example: *Under the classroom model, this one record rules out (0.4, 0.4, 0.2) and requires 2·w2 − w3 = 0.4, but three different weight sets fit it, so it does not tell us which weights are right.* Note for the teacher: the course's familiar set fits this record. Students who say "so (0.5, 0.3, 0.2) is confirmed" have repeated the non-example.

## Discussion (8 minutes)

1. *Would a second record help? What kind?*
   *Expected reasoning:* Strong: yes, if it gives a different condition; two different conditions plus "the weights add to 1" can pin down one set (Quarter 3 does exactly this). A second record with the same pattern of codes would add nothing new. Common wrong answer: "Any second record would settle it." Respond: a second Pier 3 record with codes (4, 6, 8) and `F(t)` = 6.0 gives the same condition again.

2. *The record's `F(t)` = 6.0 was itself coded. What if the coder had written 6.2?*
   *Expected reasoning:* Strong: the condition would change (4 + 2·w2 + 4·w3 = 6.2, so w2 + 2·w3 = 1.1) and a different family of sets would fit; conclusions about weights inherit every coding choice in the record. Common wrong answer: "A small difference doesn't matter." Respond: (0.4, 0.2, 0.4) fits 6.0 and fails 6.2 — the small difference changes which sets survive.

3. *Does the Core tell us how to get records of `F(t)` at all?*
   *Expected reasoning:* Strong: no; Core 4.6 says the account "does not fix a single observational scheme", and Core 2.5 gives no weight values; the records here are invented to show what one record could and could not do under the classroom model. Common wrong answer: "Yes, you ask the person what their state is." Respond: that would be a report, and how far reports can carry the model is a Quarter 3 question (Core 5.2).

## Exit and Close (4 minutes)

**Exit ticket**
1. Record: `Input(t)` = 6, `Minfo(t)` = 2, `Sim(t)` = 8, `F(t)` = 6.0. Does (0.5, 0.2, 0.3) fit? Does (0.25, 0.25, 0.5) fit?
2. Define *underdetermined* in one line.
3. True or false: "If a weight set fits a record exactly, it must be the set that produced it."

**Answers**
1. (0.5, 0.2, 0.3): 3.0 + 0.4 + 2.4 = 5.8, does not fit. (0.25, 0.25, 0.5): 1.5 + 0.5 + 4.0 = 6.0, fits.
2. Said of parameter values when the available records fit more than one set of values.
3. False: other sets may fit the same record equally well.

Closing sentence: "Next period is the Q1 Test (50 minutes) on Lessons 1–8, and the Q1 Project is due. In Quarter 2 we ask a different question about the model's limits: what TFL is allowed to include at all."

## Support and extension

**Support.** Students who are not yet comfortable with substitution use the "choose w3" table only: pick w3, compute w2 and w1 from the printed formulas, and check `F(t)` by multiplication. They can still show underdetermination by finding two fitting sets. Students who find the record-testing slow use a pre-printed grid with the products laid out (4 × w1, 6 × w2, 8 × w3).

**Extension.** Show that a record with all three inputs equal (for example 5, 5, 5) and `F(t)` = 5.0 fits *every* valid weight set, and that a record (5, 5, 5) with `F(t)` = 6.0 fits *none*. (Every valid set gives w1·5 + w2·5 + w3·5 = 5·(w1 + w2 + w3) = 5.) Then answer: *What would a record that fits no weights tell us about the classroom model or about the coding?* (That the weighted-sum form, the coding, or the record itself must be wrong; no choice of weights can rescue it.)

## Homework notes

The homework uses a new invented record at the Harbour Town lock gate: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 5, `F(t)` = 5.0 (scale 0 = "certainly not opening now", 10 = "certainly opening now").

- **Task 1 (2 points).** 1 point for the three sets of products and sums, 1 point for the three verdicts. (0.4, 0.4, 0.2): 0.8 + 3.2 + 1.0 = 5.0, fits. (0.25, 0.25, 0.5): 0.5 + 2.0 + 2.5 = 5.0, fits. (0.5, 0.3, 0.2): 1.0 + 2.4 + 1.0 = 4.4, does not fit. A correct verdict from a carried arithmetic error earns the verdict point. The underlying condition (not required) is `F(t)` = 2 + 6·w2 + 3·w3 = 5, so 2·w2 + w3 = 1.
- **Task 2 (1 point).** A sentence that says both what the record shows and what it does not, e.g. *Under the classroom model, this record rules out (0.5, 0.3, 0.2) but fits several weight sets, so it does not tell us which weights are right.* A sentence claiming the weights are found earns 0.
- **Task 3 (2 points).** (a) (0.4, 0.4, 0.2): 2.4 + 0.8 + 1.6 = 4.8, fits. (0.25, 0.25, 0.5): 1.5 + 0.5 + 4.0 = 6.0, does not fit (1 point for both, with products). (b) Under the classroom model's assumption that the weights are fixed and add to 1, the second record rules out (0.25, 0.25, 0.5); in fact the two records together allow only (0.4, 0.4, 0.2) (from 2·w2 + w3 = 1 and 2·w2 − w3 = 0.6, so w2 = 0.4, w3 = 0.2; the algebra is not required). They do not show that TFL has these weights (the Core gives none), that the weights stay fixed, or anything about a real person; the codes and the fixed-weight assumption are our conventions (1 point: something the records show and something they do not).
