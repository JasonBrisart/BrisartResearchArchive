# Lesson 5 — Same Inputs, Same Output

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | What does the fixed-weight classroom model guarantee about repeat runs, and is that a TFL claim? |
| **By the end** | Students state conditional determinism as a property of the fixed-weight classroom model, and sort statements into three columns — what the Core says, what the classroom model adds, what neither says — giving a reason for each. |
| **Source** | Core 2.5 Core Integration and Persistence Structure ("commits the framework to nothing beyond what has already been described"); Core 4.6 Scope of Empirical Specification ("one illustrative expression of the framework") |
| **Before** | [Lesson 4 — Which Term Dominates](Lesson_04_Which_Term_Dominates.md) |
| **After** | [Lesson 6 — Why Two Runs Differ](Lesson_06_Why_Two_Runs_Differ.md) |
| **Student material** | [Printout](Printouts/Lesson_05_Printout.md) · [Homework](Homework/Lesson_05_Homework.md) |
| **Materials** | Printout (North and South run sheets, the eight statement strips S1–S8, the three-column sort board, Odile statements I1–I4); scissors or pre-cut strips S1–S8 in an envelope per pair |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The classroom model (classroom convention, not a manuscript value) is a fixed calculation: weights are chosen once and kept, the formula is a weighted sum, the scale is 0–10. A fixed calculation has an obvious property: **put in the same numbers and you get the same answer, every time.** The course calls this *conditional determinism*. "Conditional" because it holds only when everything is the same: the coded inputs, the weights and every other convention. Change any one of them and the guarantee says nothing.

The year's central habit starts here: keep three things apart.

| Column | Test | Example |
|---|---|---|
| **The Core says** | A Core passage states it (give the section). | `E(t)` is not an argument of integration (Core 2.5). |
| **The classroom model adds** | It is true of our model because the course built it that way. | The weights are (0.5, 0.3, 0.2). |
| **Neither says** | No Core passage states it and the model does not build it in. | A cycle lasts a fixed number of milliseconds. |

Conditional determinism belongs in the middle column. The Core gives no formula, so it cannot promise that a formula repeats. Core 2.5 says its compact form "commits the framework to nothing beyond what has already been described", and nothing described there says that the same situation gives the same state. Core 4.6 adds that any public rendering "should therefore be read only as one illustrative expression of the framework rather than as the framework itself". The classroom model is exactly such a rendering. Its properties are its own.

**The misunderstanding this lesson exists to prevent:** "Conditional determinism is a manuscript guarantee." The name sounds like a law of the theory; it is a property of a calculation the course chose. (The other half of this misconception, "so people have no free will", is the subject of Lesson 7.)

**Terms defined in this lesson:**
- **conditional determinism** — The property of the fixed-weight classroom model that the same inputs with the same weights and conventions always give the same `F(t)`; neither edition makes this claim.
- **model-added assumption** — Something true of the classroom model only because the course built it that way.

## Opening Problem (7 minutes)

Hand out the run sheets (printout). Two invented groups of students ran Tamsin's Pier 3 cycle, `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 6 (classroom convention, not a manuscript value).

| Run | Group | Weights | `F(t)` |
|---|---|---|---|
| 1 | North | (0.5, 0.3, 0.2) | 4.6 |
| 2 | North, again next day | (0.5, 0.3, 0.2) | 4.6 |
| 3 | South | (0.2, 0.3, 0.5) | 5.8 |
| 4 | South, after switching to North's weights | (0.5, 0.3, 0.2) | 4.6 |

Question: *North plans a third run tomorrow with the same numbers. Could they get a different answer without making a mistake? Why or why not?*

Likely answers:
- "No — same numbers in, same number out." Correct; ask what exactly must be the same (codes, weights, formula, scale, rounding).
- "Yes, if they recode the horn as 3." Good: then the inputs are not the same; the guarantee does not apply. Keep this for Lesson 6.
- "Yes, because people change." Ask: *Is North running a person or running a calculation?* The run is arithmetic on chosen numbers.

## Mini-Lesson (11 minutes)

Script:

*Runs 1, 2 and 4 used identical numbers and got identical answers. Run 3 used different weights and got a different answer. In our model, that is guaranteed: the same inputs with the same weights and conventions always give the same `F(t)`. We call this conditional determinism.*

*Now the important question: whose property is this? Did TFL promise it?* Read Core 2.5's last two sentences. *The Core gives no formula. A text that gives no formula cannot promise that its formula repeats. The property comes from the way we built the classroom model: fixed weights, a sum, fixed scale. So it is a model-added assumption.*

Draw the three columns on the board with the tests from the table above.

### Worked example

Sort three statements, saying the test aloud each time.

| Statement | Column | Reason |
|---|---|---|
| S1. `F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)`. | The Core says | Core 2.5 states the integration relation with exactly these arguments. |
| S2. Running the same inputs with the same weights always gives the same `F(t)`. | The classroom model adds | True because the course fixed the weights and the formula (conditional determinism); no Core passage says it. |
| S3. A window lasts a fixed number of milliseconds. | Neither says | The Core speaks of "bounded cycles of updating" (Core 2.1) but gives no length; the classroom model has no window length either (source tension 2: no numbers). |

### Non-example

*"Because the classroom model always gives 4.6, TFL predicts that Tamsin will be in the same state every time she waits for the 8:05."* This looks like a careful use of today's idea. It makes two errors: it moves a property of the classroom model into TFL (wrong column), and it turns a calculation on chosen numbers into a prediction about a person, which neither the Core nor the course makes. Accurate version: *"In the classroom model, with the same codes and weights, the calculation gives 4.6 every time."*

## Workshop (20 minutes)

### Guided practice

Pairs sort strips S4–S8 onto the three-column board. Support printed on the board's header: the three tests, and the starter *"I put this in ___ because ___ (section or convention code)."*

| Statement | Column | Expected reason |
|---|---|---|
| S4. `E(t)` is not an argument of integration. | The Core says | Core 2.5: "It is not an argument of integration". |
| S5. The weights are 0.5, 0.3 and 0.2. | The classroom model adds | Convention C2 values; Core 2.5 gives no values. |
| S6. Relative integration weights are one of the controllable dimensions. | The Core says | Core 2.5 lists relative integration weights among "the controllable dimensions of the model". |
| S7. Every variable is coded on a 0–10 scale. | The classroom model adds | Convention C1. |
| S8. Tamsin will be in the same state every time she waits for the 8:05. | Neither says | The Core makes no repeatability claim; the model is a calculation on chosen numbers, not a prediction about a person. |

The pair most likely to split the class is S6 versus S5. The Core names the dimension (S6) but not its values (S5). Ask: *Does the Core say weights exist, or does it say what they are?*

### Independent application

Each student sorts four new statements about Odile's Platform 2 case into the three columns with a one-line reason.

| Statement | Expected column and reason |
|---|---|
| I1. The weights stay fixed from one cycle to the next. | The classroom model adds — fixed for a run by convention C2; Core 2.5 names relative integration weights but says nothing about whether they stay fixed. |
| I2. The belief prior operates across cycles rather than within one. | The Core says — Core 2.1, "operating across cycles rather than within any single one". |
| I3. If two groups use the same codes and weights and get different `F(t)`, at least one has made an error. | The classroom model adds — it follows from conditional determinism, a property of the fixed-weight model. |
| I4. Odile's expectation is more accurate when `F(t)` is higher. | Neither says — no Core passage links `F(t)` to accuracy, and `F(t)` on our scale measures leaning towards "departing now", not correctness. |

## Discussion (8 minutes)

1. *Why is the word "conditional" in the name?*
   *Expected reasoning:* Strong: the guarantee holds only on condition that inputs, weights and all conventions are identical; it says nothing when any of them differ. Common wrong answer: "Because it only works sometimes." Respond: it works every time its conditions hold; it is silent otherwise.

2. *If a real system did not behave this way — the same situation gave different states — would TFL be refuted?*
   *Expected reasoning:* Strong: not by that fact alone, because TFL makes no repeatability claim; it would count against the fixed-weight classroom model as a description of that system. Common wrong answer: "Yes, because TFL is deterministic." Respond: ask for the Core section that says so. There is none.

3. *Is it a problem that our model adds an assumption the Core does not make?*
   *Expected reasoning:* Strong: no, provided it is labelled; it is what makes the model checkable (identical runs must agree, so a disagreement reveals an error or a difference in inputs). It becomes a problem only if someone reports it as TFL's claim. Common wrong answer: "Yes, we should only use what the Core says." Respond: then we could calculate nothing (Lesson 3); the honest route is to add and label.

## Exit and Close (4 minutes)

**Exit ticket**
1. Define conditional determinism in one sentence and say whose property it is.
2. Column for: *Relative integration weights determine how strongly the three inputs contribute.*
3. Column for: *The weight on `Sim(t)` is 0.2.*

**Answers**
1. The same inputs with the same weights and conventions always give the same `F(t)`; it is a property of the fixed-weight classroom model, and neither edition makes this claim.
2. The Core says (Core 2.5).
3. The classroom model adds (convention C2).

Closing sentence: "If identical runs must agree, then two runs that disagree must differ somewhere. Next lesson we hunt for where."

## Support and extension

**Support.** Give students who struggle with the sort a two-question flowchart: (1) *Can I point to a Core sentence that says this?* If yes → The Core says. (2) *Is it one of our conventions C1–C2, or a consequence of them?* If yes → The classroom model adds. Otherwise → Neither says. For S6/S5, give the Core 2.5 sentence on a card and ask the student to underline any number in it (there is none).

**Extension.** Design a classroom model that is *not* conditionally deterministic: for example, each run draws `w1` by rolling a die (1–2 → 0.4, 3–4 → 0.5, 5–6 → 0.6) and sets `w2` = `w3` = (1 − `w1`)/2. Compute the three possible `F(t)` values for Tamsin's (2, 8, 6). (Answers: `w1` = 0.4 → 0.8 + 2.4 + 1.8 = 5.0; `w1` = 0.5 → 1.0 + 2.0 + 1.5 = 4.5; `w1` = 0.6 → 1.2 + 1.6 + 1.2 = 4.0.) Then write two sentences: Does this model contradict any Core passage? What does it make harder to check?

## Homework notes

The homework sorts six new statements and evaluates a claim that two identical results confirm TFL.

- **Task 1 (3 points, ½ each).** H1 "Persistence of `Sim(t)` into the next cycle depends on `E(t)`" → The Core says (Core 2.5). H2 "Integration is a weighted sum" → The classroom model adds (C2). H3 "w1 + w2 + w3 = 1" → The classroom model adds (C2). H4 "`F(t)` serves as the prior for what follows" → The Core says (Core 2.1; Core 2.2). H5 "A cycle lasts 200 ms" → Neither says (no length in the Core; not part of the classroom model). H6 "The same harbour scene always produces the same state in anyone who sees it" → Neither says.
- **Task 2 (2 points).** The claim "East and West both got 3.5 for Pim, which shows TFL is correct" fails: identical answers follow from conditional determinism, a property of the classroom model built in by the course (1 point); the agreement shows the arithmetic was done consistently, not that TFL describes anything correctly, and the Core makes no such repeatability claim (1 point).
