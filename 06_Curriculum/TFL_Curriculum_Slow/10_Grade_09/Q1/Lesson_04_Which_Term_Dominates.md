# Lesson 4 — Which Term Dominates

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Does the biggest weight decide what the current state mostly reflects? |
| **By the end** | Students build a contribution table, name the dominant contribution in a cycle, and explain with numbers why the input with the largest weight need not dominate. |
| **Source** | Core 2.5 Core Integration and Persistence Structure (relative integration weights); Core 2.1 Core Variables (the three integration inputs) |
| **Before** | [Lesson 3 — A Classroom Model with Weights](Lesson_03_A_Classroom_Model_With_Weights.md) |
| **After** | [Lesson 5 — Same Inputs, Same Output](Lesson_05_Same_Inputs_Same_Output.md) |
| **Student material** | [Printout](Printouts/Lesson_04_Printout.md) · [Homework](Homework/Lesson_04_Homework.md) |
| **Materials** | Printout (the four-weight-set contribution table, the guided and independent contribution tables, the extreme-weights box); coloured pencil to shade the dominant cell in each row |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In the classroom model (classroom convention, not a manuscript value), `F(t)` is a sum of three products. Each product is one input's share of the result. A weight is only half of a share: an input with a large weight but a small value can add less than an input with a small weight and a large value. To say what the current state "mostly reflects", compare the products, not the weights.

Core 2.5 says relative integration weights "determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window." In the classroom model that sentence becomes a weight; but how much an input actually adds in a given cycle also depends on its coded value in that cycle. The Core gives neither weights nor values, so everything numerical today is convention; the reasoning about products is what students take away.

**The misunderstanding this lesson exists to prevent:** "The biggest weight always has the most influence." Students compare weights because weights are what they choose; the values change from cycle to cycle.

A second, smaller error to stop early: reading a weight set as a description of a character ("weights B describe a dreamy kind of person"). Weights are classroom numbers in a calculation. The course never explains a case by a character's personality. Even the Core's own sentence on differences between people (Core 5.3) speaks of how readily simulations persist, how quickly they fade and how strongly contradiction redirects them, not of weights.

**Terms defined in this lesson:**
- **contribution** — In the classroom model, weight × value for one integration input in one cycle.
- **dominant contribution** — The largest contribution in a cycle.

If two contributions tie for largest, say so ("tied"); do not pick one.

## Opening Problem (7 minutes)

Board, first half only:

> Weights (0.6, 0.2, 0.2) (classroom convention, not a manuscript value). Which input will `F(t)` mostly reflect: `Input(t)`, `Minfo(t)` or `Sim(t)`?

Take a show of hands. Most will say `Input(t)`. Then reveal the second half:

> Tamsin's cycle: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6.

Pairs compute each product: 0.6·2 = 1.2, 0.2·8 = 1.6, 0.2·6 = 1.2; `F(t)` = 4.0. The largest product belongs to `Minfo(t)`.

Likely reactions and responses:
- "That's a trick — the input value was low." Yes, and that is the point: the question could not be answered from the weights alone.
- "Input still matters most because its weight is biggest." Ask: *Matters most for what? Which part of the 4.0 came from which input?*
- "So weights don't matter." Ask them to recompute with (0.2, 0.6, 0.2): products 0.4, 4.8, 1.2 and `F(t)` = 6.4. Weights clearly matter; they just are not the whole story.

## Mini-Lesson (11 minutes)

Script:

*A contribution is weight times value, for one input in one cycle. The dominant contribution is the largest of the three. Weights are set once for a run; values change every cycle. So the dominant contribution can change from cycle to cycle even with the weights fixed.*

### Worked example

Same inputs (2, 8, 6), four weight sets (all classroom conventions, not manuscript values). Fill the table row by row on the board.

| Set | Weights (w1, w2, w3) | `Input(t)` contribution | `Minfo(t)` contribution | `Sim(t)` contribution | `F(t)` | Largest weight | Dominant contribution |
|---|---|---|---|---|---|---|---|
| A | (0.5, 0.3, 0.2) | 1.0 | 2.4 | 1.2 | 4.6 | w1 | `Minfo(t)` |
| B | (0.2, 0.3, 0.5) | 0.4 | 2.4 | 3.0 | 5.8 | w3 | `Sim(t)` |
| C | (0.2, 0.6, 0.2) | 0.4 | 4.8 | 1.2 | 6.4 | w2 | `Minfo(t)` |
| D | (0.6, 0.2, 0.2) | 1.2 | 1.6 | 1.2 | 4.0 | w1 | `Minfo(t)` |

Read it aloud: *In A and D the largest weight is w1, yet `Minfo(t)` dominates, because the input value is only 2 while memory is coded 8. In B the largest weight and the dominant contribution agree. Agreement is possible; it is not guaranteed.*

**Extreme weights (thought experiments).** If w1 = 1 (and w2 = w3 = 0), `F(t)` = `Input(t)` = 2: the current state ignores memory and expectation entirely. If w3 = 1, `F(t)` = `Sim(t)` = 6: the current state is the expectation, and the evidence changes nothing. Ask: *Core 2.1 lists all three as integration inputs. Is a model in which one of them can never change `F(t)` still using it as an input?* (Discussion prompt 2 returns to this.)

### Non-example

A student writes: *"Under weights B, Tamsin is a dreamy kind of person who trusts her imagination."* It reads like an interpretation of the table, but it is not one. Weights B are a classroom convention chosen for a calculation; nothing in the calculation is about Tamsin's character, and no Core passage links weights to personality. The accurate statement: *"Under the classroom weights B, the `Sim(t)` contribution (3.0) is the dominant contribution in this cycle."*

## Workshop (20 minutes)

### Guided practice

Harbour Town ticket office, a new invented cycle for Tamsin. Coded (C1, classroom convention): `Input(t)` = 8 (the departures board shows "BOARDING"), `Minfo(t)` = 6, `Sim(t)` = 2. Weights (0.3, 0.3, 0.4) (classroom convention, not a manuscript value).

Do it together using the printout table (columns: input, value, weight, contribution, shade the largest):

| Input | Value | Weight | Contribution |
|---|---|---|---|
| `Input(t)` | 8 | 0.3 | 2.4 |
| `Minfo(t)` | 6 | 0.3 | 1.8 |
| `Sim(t)` | 2 | 0.4 | 0.8 |
| `F(t)` | | | 5.0 |

Sentence frame on the printout: *The largest weight is ___ (on ___), but the dominant contribution is ___ (___), because ___.* Expected: *The largest weight is 0.4 (on `Sim(t)`), but the dominant contribution is `Input(t)` (2.4), because `Sim(t)` is coded only 2 while `Input(t)` is coded 8.*

### Independent application

Platform 2: Odile (invented) hears an announcement too muffled to make out. Coded: `Input(t)` = 1, `Minfo(t)` = 3, `Sim(t)` = 9. Weights (0.5, 0.3, 0.2).

Tasks: (a) contribution table and `F(t)`; (b) dominant contribution; (c) one sentence explaining why "w1 is biggest, so the announcement dominates" is wrong; (d) which weight would you have to change, and roughly how, for `Input(t)` to dominate? (open; any valid answer with a check)

Expected: (a) 0.5, 0.9, 1.8; `F(t)` = 3.2. (b) `Sim(t)` (1.8), although w3 is the smallest weight. (c) The announcement is coded 1, so even half the weight gives only 0.5; the `Sim(t)` value of 9 more than makes up for its small weight. (d) Example: weights (0.9, 0.05, 0.05) give 0.9, 0.15, 0.45 → `Input(t)` dominates. Any valid set (each at least 0, sum 1) where w1·1 is larger than both w2·3 and w3·9 earns credit; students must show the check.

## Discussion (8 minutes)

1. *Can you ever tell the dominant contribution from the weights alone?*
   *Expected reasoning:* Strong: only in special cases — for example when all three values are equal, the largest weight gives the largest product; in general you need the values. Common wrong answer: "Yes, if one weight is more than half." Respond: try (0.6, 0.2, 0.2) with values (1, 8, 4): contributions 0.6, 1.6, 0.8 — `Minfo(t)` dominates.

2. *Is a weight of exactly 0 allowed in the classroom model? What does it do to the Core's list of integration inputs?*
   *Expected reasoning:* Strong: the convention allows it (weights at least 0), but then that input never changes `F(t)`, so the model in effect drops one of the three integration inputs that Core 2.1 lists. A careful modeller would note this as a cost of that choice. Common wrong answer: "It's fine, it's just a number." Respond: compare with Lesson 2 — leaving `Minfo(t)` out of the bracket was an error; a zero weight does the same work quietly.

3. *A newspaper headline says "Study shows memory rules the mind." Our table had `Minfo(t)` dominant in three of four rows. Does the table support the headline?*
   *Expected reasoning:* Strong: no; the table shows what happens under chosen weights for one coded cycle of an invented case; change the values or the weights and the dominant term changes; the table is about the classroom model, not about minds. Common wrong answer: "Partly, because three out of four is a majority." Respond: all four rows used the same inputs, chosen by us; counting rows of our own choices is not evidence.

## Exit and Close (4 minutes)

**Exit ticket**
1. Weights (0.2, 0.2, 0.6), values `Input(t)` = 9, `Minfo(t)` = 5, `Sim(t)` = 2. Give the three contributions and `F(t)`.
2. Which is the dominant contribution? Is it on the largest weight?
3. Define *contribution* in one line.

**Answers**
1. 1.8, 1.0, 1.2; `F(t)` = 4.0.
2. `Input(t)` (1.8). No: the largest weight is w3 (on `Sim(t)`).
3. In the classroom model, weight × value for one integration input in one cycle.

Closing sentence: "Next period is the Q1 Quiz (15 minutes) on Lessons 1–4. After it, Lesson 5 asks what the classroom model guarantees when we run the same numbers twice — and whether that guarantee belongs to TFL."

## Support and extension

**Support.** Give students the contribution table with the multiplication already set up in each cell (e.g. "0.6 × 2 = ___") and a shading rule: shade the largest number in the contribution column, never in the weight column. For students who still pick by weight, ask them to read the contribution column aloud before naming the dominant term.

**Extension.** For weights (0.5, 0.3, 0.2) and `Minfo(t)` = 8, `Sim(t)` = 6, find the smallest whole-number `Input(t)` on the 0–10 scale for which `Input(t)` is the dominant contribution. (Answer: `Input(t)` contribution must exceed 2.4, the `Minfo(t)` contribution; 0.5·5 = 2.5 > 2.4, while 0.5·4 = 2.0, so the answer is 5.) Then ask what this shows about stating "which input dominates" without stating the values.

## Homework notes

The homework uses a new invented case: Pim, a deckhand at the Harbour Town drawbridge, listening for the lift warning. Scale: 0 = "the bridge is certainly not lifting now", 10 = "certainly lifting now". Coded: `Input(t)` = 1, `Minfo(t)` = 4, `Sim(t)` = 9.

- **Task 1 (3 points).** Weights (0.5, 0.3, 0.2): contributions 0.5, 1.2, 1.8 (1 point); `F(t)` = 3.5 (1 point); dominant contribution `Sim(t)` (1 point). Error carried forward: a student who miscalculates one product but names the dominant term correctly from their own numbers keeps the third point.
- **Task 2 (1 point).** "w1 is biggest, so `Input(t)` dominates" is wrong because the contribution is weight × value; `Input(t)` is coded 1, so its contribution (0.5) is the smallest.
- **Task 3 (1 point).** Weights (0.8, 0.1, 0.1): contributions 0.8, 0.4, 0.9; `Sim(t)` still dominates (0.9 > 0.8), even with w1 = 0.8. `F(t)` = 2.1 (not required for the point). The point needs the three contributions and the correct dominant term.
