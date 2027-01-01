# Lesson 3 — A Classroom Model with Weights

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | How can we calculate with a relation that gives no numbers — and how do we say honestly what we added? |
| **By the end** | Students compute `F(t)` in the weighted-sum classroom model for two weight sets, reject an invalid weight set with a reason, and write a label sentence that separates what Core 2.5 says from the conventions the calculation used. |
| **Source** | Core 2.5 Core Integration and Persistence Structure ("Relative integration weights…"; "only as a notational summary") |
| **Before** | [Lesson 2 — The Missing Argument](Lesson_02_The_Missing_Argument.md) |
| **After** | [Lesson 4 — Which Term Dominates](Lesson_04_Which_Term_Dominates.md) |
| **Student material** | [Printout](Printouts/Lesson_03_Printout.md) · [Homework](Homework/Lesson_03_Homework.md) |
| **Materials** | Printout (the 0–10 scale strip for Pier 3, the calculation grid, the conventions box, the faulty worksheet line); calculators allowed but not needed |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The Core says how the current state is formed only in words and in an unspecified `Integration[…]`. It does name a dimension that would control the operation: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window." (Core 2.5). But it gives no values for these weights, no scale for the variables, no window length and no formula. The compact form is "offered only as a notational summary" (Core 2.5).

This is source tension 2: **the manuscripts give no numbers.** To calculate anything, the course must add numbers and a formula of its own. That is legitimate as long as every addition is labelled, every time it is used, as a **classroom convention, not a manuscript value**. This lesson introduces the first two conventions, used all year:

- **Convention C1 (scale).** Each of `Input(t)`, `Minfo(t)`, `Sim(t)` and `F(t)` is coded from 0 to 10, and the meaning of the scale is stated for each case. At Pier 3: 0 = "the ferry is certainly not leaving now", 10 = "the ferry is certainly leaving now". (`E(t)` gets its own 0–10 scale later in the year; it is not used in this calculation.)
- **Convention C2 (weighted sum).** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, with every weight at least 0, `w1 + w2 + w3 = 1`, and the weights fixed for the whole calculation.

Why must the weights add to 1? So that `F(t)` stays on the same 0–10 scale: if all three inputs were 10, `F(t)` would be 10, not 12. Why at least 0? A negative weight would make more evidence of departure push the state towards "not leaving", which nothing in the Core suggests. Both are design choices of the classroom model, and students should be able to say so.

**What the classroom model keeps from the Core:** exactly three arguments, and `E(t)` absent (Lesson 2). Weights are a way of writing down the Core's "relative integration weights". **What it adds:** the scale, the sum, the particular weight values, and fixed weights.

**The misunderstanding this lesson exists to prevent:** "The weighted sum (and 0.5, 0.3, 0.2) is TFL's formula." It is the only formula students will calculate with, so it is easily mistaken for the manuscript's. The label sentence at the end of every calculation is the protection.

**Terms defined in this lesson:**
- **classroom convention** — A number or rule the course adds so that calculation is possible, which the manuscripts do not give; it is always labelled.
- **classroom model** — The weighted-sum version `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` on a 0–10 scale, with weights that are at least 0 and add to 1 (classroom conventions).
- **integration weight** — In the classroom model, the number w1, w2 or w3 that multiplies one integration input; the Core names "relative integration weights" but gives no values (Core 2.5).

## Opening Problem (7 minutes)

Put this on the board:

> Pier 3, 8:04. On a scale where 0 means "the ferry is certainly not leaving now" and 10 means "the ferry is certainly leaving now", Tamsin's cycle is coded: `Input(t)` = 2 (a faint horn, little evidence), `Minfo(t)` = 8 (the 8:05 left on time last week), `Sim(t)` = 6 (expecting departure fairly soon).
>
> Using only Core 2.5, calculate `F(t)`.

Give pairs three minutes. Likely answers:
- "It can't be done — there's no formula." Correct. Ask: *What exactly is missing?* (A rule for combining, and numbers for the weights. Also: who chose the scale and the codes 2, 8, 6? We did.)
- "5.3, the average." Ask: *Where does averaging come from?* It is a rule we added: every input counts equally (weights of one third each). It may be a reasonable choice, but it is a choice, and Core 2.5 does not make it.
- "16, the total." Ask: *What does 16 mean on a 0–10 scale?* A plain sum leaves the scale; this motivates weights that add to 1.
- "8, because memory is strongest." Ask: *Is that a calculation or a judgement? Which Core sentence would decide it?* None does.

Close: "Every answer on the board added something the Core does not give. Today we add something on purpose and label it."

## Mini-Lesson (11 minutes)

Script:

*The Core says relative integration weights determine how strongly each of the three inputs contributes. It does not say what they are. So we build a classroom model: multiply each input by a weight and add. The weights are at least 0 and add to 1, so the answer stays on our 0–10 scale.*

Write C2 on the board, then the conventions box from the printout. *Every time we calculate, we finish with one label sentence. It names what came from the Core and what we added.*

### Worked example

Tamsin's cycle: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6 (C1, classroom convention, not a manuscript value).

Weights A = (0.5, 0.3, 0.2) (classroom convention, not a manuscript value). Check: 0.5 + 0.3 + 0.2 = 1, all at least 0.

`F(t)` = 0.5·2 + 0.3·8 + 0.2·6 = 1.0 + 2.4 + 1.2 = **4.6**

Weights B = (0.2, 0.3, 0.5). Check: sum 1.

`F(t)` = 0.2·2 + 0.3·8 + 0.5·6 = 0.4 + 2.4 + 3.0 = **5.8**

Label sentence: *`F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)` only (Core 2.5); the 0–10 coding, the weighted sum and the weights (0.5, 0.3, 0.2) or (0.2, 0.3, 0.5) are classroom conventions, not manuscript values.*

What the numbers mean: under A the combined state is 4.6, a little below the middle of the scale (leaning towards "not leaving now"); under B it is 5.8. The same inputs gave different results only because we chose different weights. Nothing here says which weights are right; the Core does not say either.

### Non-example

A worksheet line: *"Core 2.5: w1 = 0.5, w2 = 0.3, w3 = 0.2, so Tamsin's state is 4.6."* The arithmetic is right. The attribution is false: Core 2.5 names relative integration weights but gives no values. The fix keeps the calculation and changes the label: *"With classroom weights (0.5, 0.3, 0.2), not manuscript values, the classroom model gives 4.6."*

## Workshop (20 minutes)

### Guided practice

Same pier, two minutes later: the horn sounds again, louder. Coded (C1): `Input(t)` = 5, `Minfo(t)` = 8, `Sim(t)` = 7.

Use the calculation grid on the printout (columns: input, value, weight, weight × value).

1. Weights A = (0.5, 0.3, 0.2): 0.5·5 + 0.3·8 + 0.2·7 = 2.5 + 2.4 + 1.4 = **6.3**.
2. Dev proposes weights (0.5, 0.4, 0.3). Check before calculating: 0.5 + 0.4 + 0.3 = 1.2, so this is not a valid weight set in the classroom model. If used, it would give 2.5 + 3.2 + 2.1 = 7.8, and with all three inputs at 10 it would give 12, off the scale.
3. Write the label sentence together.

Support written on the printout: *Step 1: check the weights (each at least 0, sum 1). Step 2: multiply each input by its weight. Step 3: add. Step 4: label.*

### Independent application

Platform 2, Harbour Town station: Odile, an invented commuter, expects the 7:40 train. Scale (C1): 0 = "the train is certainly not departing now", 10 = "certainly departing now". Coded: `Input(t)` = 9, `Minfo(t)` = 4, `Sim(t)` = 3. Weights (0.3, 0.5, 0.2).

Tasks: (a) check the weights; (b) compute `F(t)`; (c) write the label sentence; (d) underline the one part of the label that comes from the Core.

Expected answers: (a) 0.3 + 0.5 + 0.2 = 1, all at least 0, valid. (b) 0.3·9 + 0.5·4 + 0.2·3 = 2.7 + 2.0 + 0.6 = **5.3**. (c) *`F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)` (Core 2.5); the scale, the weighted sum and the weights (0.3, 0.5, 0.2) are classroom conventions, not manuscript values.* (d) That `F(t)` is formed from exactly these three (and that relative weights are a named dimension) comes from Core 2.5; everything numerical is convention.

## Discussion (8 minutes)

1. *Weights A gave 4.6 and weights B gave 5.8. Which is the correct value of Tamsin's state?*
   *Expected reasoning:* Strong: neither is "correct" in a TFL sense; each is correct arithmetic for a chosen convention. The Core gives no weights, so it cannot decide between them. Common wrong answer: "4.6, because A is the course's usual set." Respond: being the usual set makes it convenient, not true; Lesson 8 asks whether any records could decide.

2. *If the course invents the weights, why bother calculating at all?*
   *Expected reasoning:* Strong: calculation forces precision — it shows what a choice of weights does, lets us compare choices, and reveals questions the words hide (Lesson 4 shows the largest weight need not dominate). Common wrong answer: "The calculation proves TFL." Respond: it proves nothing about TFL; it shows what follows from the classroom model.

3. *Is the 0–10 coding of Tamsin's horn (2) a fact about the scene?*
   *Expected reasoning:* Strong: no; it is a coding decision under C1. Another coder might write 3 (Lesson 6 returns to this). Common wrong answer: "Yes, the horn was faint, so it is 2." Respond: "faint" is in the scene; "2" is our translation of it.

## Exit and Close (4 minutes)

**Exit ticket**
1. Compute `F(t)` for `Input(t)` = 4, `Minfo(t)` = 6, `Sim(t)` = 10 with weights (0.5, 0.3, 0.2).
2. Is (0.6, 0.6, −0.2) a valid classroom weight set? Why?
3. Finish: "The weights in question 1 come from ___."

**Answers**
1. 0.5·4 + 0.3·6 + 0.2·10 = 2.0 + 1.8 + 2.0 = 5.8.
2. No. It sums to 1, but one weight is negative; classroom weights must be at least 0.
3. A classroom convention, not a manuscript value (Core 2.5 names relative integration weights but gives no values).

Closing sentence: "Weights look like they decide everything. Next lesson tests that: does the biggest weight always win?"

## Support and extension

**Support.** Students who lose track of which weight goes with which input use the calculation grid with the input names pre-printed in a fixed order (Input, Minfo, Sim) and the weights written in the same order across the top. For the label sentence, give the frame: *"Formed from ___ (Core 2.5); ___, ___ and ___ are classroom conventions, not manuscript values."*

**Extension.** Show that if all three inputs equal the same value v, then `F(t)` = v for every valid weight set. (Answer: w1·v + w2·v + w3·v = (w1 + w2 + w3)·v = 1·v = v.) Then ask: *What does this mean for anyone trying to discover the weights from a cycle where the three inputs are equal?* (Such a cycle cannot distinguish any weight sets; it tells you nothing about the weights. Students will meet this again in the Q1 Project.)

## Homework notes

The homework uses a new invented case: Halvard at the Rook Lane tram stop in snow, scale 0 = "the tram is certainly not arriving now", 10 = "the tram is certainly arriving now"; `Input(t)` = 3, `Minfo(t)` = 7, `Sim(t)` = 9.

- **Task 1 (2 points).** Weights P (0.5, 0.3, 0.2): 1.5 + 2.1 + 1.8 = **5.4** (1 point). Weights Q (0.2, 0.4, 0.4): 0.6 + 2.8 + 3.6 = **7.0** (1 point). Award ½ if the working is shown and one product is wrong.
- **Task 2 (1 point).** Conventions: the 0–10 scale and the codes 3, 7, 9; the weighted-sum form; the weight values. From the Core: that `F(t)` is formed from these three inputs, and that relative integration weights exist as a dimension (Core 2.5). The point needs at least the weight values and the sum form named as conventions and the three-argument structure credited to the Core.
- **Task 3 (2 points).** (a) A faithful rewrite: *"With classroom weights (0.5, 0.3, 0.2), not manuscript values, the classroom model gives Halvard's state as 5.4."* (1 point; 0 if the rewrite still attributes the weights or the formula to Core 2.5.) (b) (0.6, 0.3, 0.3) sums to 1.2, not 1, so it is not a valid classroom weight set; with all inputs at 10 it would give 12, off the scale (1 point for the sum; the "off the scale" reason is welcome but not required).
