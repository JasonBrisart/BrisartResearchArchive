# Lesson 31 — Practice Final
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Which kinds of reasoning does the final ask for, and how are marks earned? |
| **By the end** | Students mark a calculation answer with an element table (including error carried forward), complete a timed four-item practice paper on new invented cases (one item per quarter strand), and classify the errors in a marked paper as arithmetic, convention, source or reasoning errors, naming the fix for each. |
| **Source** | All sections used this year, in particular SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables, B.2 Loop Dynamics; SST 3.2 Affective Weighting of Feedback; SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 30 — Building a Model Card](Lesson_30_Building_A_Model_Card.md) |
| **After** | [Lesson 32 — Final Examination](Lesson_32_Final_Examination.md) |
| **Student material** | [Printout (practice paper)](Printouts/Lesson_31_Printout.md) · [Homework](Homework/Lesson_31_Homework.md) |
| **Materials** | Printout (marking warm-up, worked item W, practice paper P1–P4, error-analysis table); calculators; a visible timer; the practice element tables below, projected after the timed section |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The final (Lesson 32, 50 points, 50 minutes) asks for the same kinds of reasoning the year has taught, on new invented cases: calculations under declared conventions (Q1), comparing a fixed-α rule with an intensity-weighted rule and reading update ratios (Q2), unrolling, decay and persistence (Q3), estimation, coders and bounded conclusions with the manuscript's status (Q4). Today students practise each kind once under time, then learn how marks are earned and where their errors come from.

Four things this lesson makes explicit:

1. **Marks are earned by elements.** Each item has an element table. A correct final number with no working earns only the final-number element; a wrong early number followed by correct method earns the later elements (error carried forward).
2. **Four kinds of error.** *Arithmetic* (a slip in a correct method), *convention* (a convention misapplied, or used without being declared as a classroom convention), *source* (a quotation not word for word, or without its section), *reasoning* (an overclaim, a circular argument, a change mistaken for a weight). Each has a different fix.
3. **No marks for agreeing.** No element anywhere rewards saying SST is right or wrong. A well-argued disagreement can earn full marks.
4. **Calculations are not the end of an item.** On the final, nearly every item ends by asking students to decide, evaluate, justify or design something from their numbers. An answer that stops at the calculation leaves those elements behind; the practice items' (c) parts rehearse the habit.

The practice paper is unscored. Its cases (Corin and Tobin) are new and are not the final's cases.

## Opening Problem (7 minutes)

**Marking warm-up** (printout). Item: *Tavi's state is S = 5; the section's feedback is F = 9; α = 0.25; f(S) = S and the warmth scale are classroom conventions. Compute ε, ΔS and the new state. (3 marks)*

Element table: ε = 4 (1) · ΔS = 1 (1) · new S = 6 (1).

Answer A: *S = 6.* (no working)
Answer B: *ε = 4, ΔS = 0.25 × 4 = 1.5, S = 6.5.*

Ask pairs to mark both.

Expected marking: A earns 1 (the final value is correct, but ε and ΔS are not shown, so those elements cannot be awarded). B earns 2: ε correct (1); ΔS wrong (0: 0.25 × 4 is 1, an arithmetic error); new S = 5 + 1.5 = 6.5 is correct *from B's ΔS* (1, error carried forward).

Likely responses: *B should get 0 for the last step because 6.5 is wrong.* Respond: error carried forward means one slip costs one element, not every element after it. *A should get full marks.* Respond: the paper asks for ε and ΔS; an unsupported number cannot show them.

## Mini-Lesson (11 minutes)

Script: *The final has one item type per kind of reasoning. Today you meet each kind once on new cases. Before the timed part, one worked item to show what a full answer looks like, and one answer that loses marks for a reason you should recognise.*

### Worked example

**Item W** (printout; Q2 strand). Tobin's invented sailing-club record: two rounds with ε = 2 and ε = 6; recorded updates ΔS = 0.6 and 1.8. A club note says *the round with the bigger error got more weight.* Decide, with numbers. (4 practice marks)

Full answer, step by step:
1. Ratios: 0.6 ÷ 2 = 0.3; 1.8 ÷ 6 = 0.3. (1)
2. Judgement: equal ratios, so both rounds got the same weight; the second changed the state more only because its error was bigger. (1)
3. Link: this is what a fixed-α rule produces (B.2 with one α), so the record gives no support for the weighting claim in SST 3.2. (1)
4. What else could matter: a confound such as who gave the feedback, or a record too short to show a difference. (1)

Element table: ratios (1) · bigger change, not bigger weight (1) · fixed-α link (1) · a named limit or confound (1).

### Non-example

Answer: *The second round changed the state by 1.8 and the first by 0.6, three times as much, so SST 3.2 is confirmed: unexpected feedback carries greater weight.*

Why it loses marks: it compares ΔS, not ratios, so it mistakes bigger change for bigger weight (reasoning error; 0 for the judgement and link elements); "confirmed" overclaims even if the ratios had differed; no limit named. It would earn 0 of 4.

## Workshop (20 minutes)

### Guided practice

**P1** together (5 minutes), with the frame on the printout: *Declare: scale __, f __, α __, missing-round rule __. Then compute.*

**P1 (Q1 strand, 5 practice marks).** Corin, an invented astronomy-club member, expected 3 stars (1–5 scale) from the club's review; the review's warmth was recorded as 8 (0–10). Her state before the review was S = 5 (equal to the rescaled prediction). α = 0.4. (a) Rescale the prediction. (b) Compute ε, ΔS and the new state. (c) The next meeting was cancelled: what is the state after it, and why is it not computed with F = 0?

Answer: (a) (3 − 1) × 2.5 = 5 (C2, classroom convention). (b) ε = 8 − 5 = 3; ΔS = 0.4 × 3 = 1.2; S = 6.2. (c) S stays 6.2 (C5, classroom convention): no feedback was sampled; reading the blank as F = 0 would invent cold feedback (ε = −6.2, ΔS = −2.48, S = 3.72).

Element table: rescale (1) · ε (1) · ΔS and new S (1) · state after the cancelled meeting (1) · reason with convention named (1).

### Independent application

Timed: 15 minutes for P2–P4 (printout). Students work alone; the timer is visible.

**P2 (Q2 strand, 5).** Tobin: S_1 = 7; F_1 = 3 coded H; F_2 = 6 coded L. (a) Fixed α = 0.5: S_2, S_3. (b) Intensity-weighted rule α_H = 0.75, α_L = 0.25 (C7, classroom convention): S_2, S_3. (c) Quote SST 3.2 and SST Appendix B.1's description of α, and say in one sentence why the two rules are a tension.

Answer: (a) ε_1 = −4, S_2 = 5; ε_2 = 1, S_3 = 5.5. (b) ε_1 = −4, ΔS = −3, S_2 = 4; ε_2 = 2, ΔS = 0.5, S_3 = 4.5. (c) SST 3.2: "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine"; B.1: "Learning rate (affective sensitivity or emotional weighting factor)"; B.2 applies one α every round, while 3.2 says some feedback carries greater weight, so B.2 as written cannot express 3.2's claim (tension 8).
Element table: fixed path (1) · intensity path (2: one per state) · both quotations exact with sections (1) · tension sentence (1).

**P3 (Q3 strand, 5).** Corin: α = 0.5, S_1 = 8, F = 4, 2. (a) Stepwise S_2, S_3. (b) Write S_3 as weights on S_1, F_1, F_2 and check. (c) Then two meetings with no feedback. What does B.2 with C5 predict? With a decay term d = 0.2 toward baseline B = 5 (C9, classroom convention), what are the two states?

Answer: (a) S_2 = 6, S_3 = 4. (b) S_3 = 0.25·8 + 0.25·4 + 0.5·2 = 2 + 1 + 1 = 4. (c) B.2 with C5: 4, 4. Decay: 4 − 0.2 × (4 − 5) = 4.2; 4.2 − 0.2 × (4.2 − 5) = 4.36.
Element table: stepwise states (1) · weights and check (2) · B.2 prediction across the gap (1) · decay states (1).

**P4 (Q4 strand, 5).** Tobin, three rounds (ε, ΔS): (−2, −0.6), (5, 2.0), (3, 0.9). (a) SSE for α = 0.3 and α = 0.4 (C13, classroom convention). (b) Which fits better? Note anything surprising. (c) One sentence on what this estimate does not show.

Answer: (a) α 0.3: residuals 0, 0.5, 0 → SSE 0.25. α 0.4: residuals 0.2, 0, −0.3 → SSE 0.04 + 0 + 0.09 = 0.13. (b) 0.4 fits better, even though 0.3 fits two of the three rounds exactly; squaring makes the single large miss (0.5) cost more than two smaller ones. (c) It describes this invented record under the declared choices, not a property of Tobin and not anything affective or neural (SST 5.1; C.3 is a proposal with no results).
Element table: SSE 0.3 (1) · SSE 0.4 (1) · choice (1) · the surprise explained (1) · bounded sentence (1).

## Discussion (8 minutes)

Project the element tables. Students mark a partner's paper, then fill the error-analysis table on the printout (*Item · Element lost · Error type · Fix*).

1. *Which error type cost the most marks across the room, and what is its fix?*

   *Expected reasoning:* Usually reasoning errors in P2(c) and P4(c) (calling the fit evidence for SST, or reading change as weight); the fix is to reread the bounded-conclusion frame and the ratio step.

   *Common wrong answer:* *arithmetic, so I need to be more careful.*

   *Response:* Check the table; arithmetic slips usually cost one element each because of error carried forward, while a reasoning error can cost several.

2. *In P2(c), a partner wrote that 3.2 says intense feedback "has more weight". What mark, and why?*

   *Expected reasoning:* 0 for the quotation element: the words are not the manuscript's ("carries greater weight"); a paraphrase is fine only without quotation marks.

   *Common wrong answer:* *full marks, it means the same.*

   *Response:* In this course a quotation is word for word or it is not a quotation.

3. *In P4, why might someone choose 0.3?*

   *Expected reasoning:* It fits two rounds exactly, which looks like a better fit; but the declared criterion is the total squared error, and that is smaller for 0.4. If a different criterion were wanted, it would have to be declared in advance.

   *Common wrong answer:* *0.3 is right because most rounds agree.*

   *Response:* That is a different method (counting exact fits); state it and its cost, or use the declared one.

## Exit and Close (4 minutes)

**Exit ticket**
1. An invented answer to P3(c) reads: *B.2 predicts the state rises to 4.36.* Which error type is this, and what is the fix?
2. Name the one element you will check first on every calculation item in the final.

**Answers**
1. A convention error (also accept reasoning): 4.36 comes from the added decay term C9, not from B.2; B.2 with C5 predicts 4, 4. Fix: name which model each number comes from.
2. Any specific element with a reason, for example *the declared convention for f or the missing round*, or *ratios before any judgement about weight*.

Close: *The final is next lesson, in this room, for the full period. Bring a calculator. Every case will be new; every kind of reasoning will be one you have practised.*

## Support and extension

**Support.** Students who ran out of time in the timed section do P4 at home before the final with the element table beside them; give them the frame *Residual = ΔS − α × ε* at the top of the page. For students who lost source marks, a half-page list of this year's exact quotations with their sections is provided from the lesson files (3.2, B.1, B.2, 5.0, 5.1, 5.3).

**Extension.** Write a fifth practice item, with its element table, that tests the difference between a model's prediction and a delayed record (Lesson 18) on a new invented case, and trade with a partner.

## Homework notes

Homework 31: an invented answer by "Student R" to a Rafe item (chess club, S_1 = 4, F_1 = 9 coded H, F_2 = 6 coded L; fixed α 0.5 and intensity rule 0.6/0.2, C7, classroom convention). Correct values: fixed: ε_1 = 5, S_2 = 6.5; ε_2 = −0.5, S_3 = 6.25. Intensity: ΔS_1 = 3, S_2 = 7; ε_2 = −1, ΔS_2 = −0.2, S_3 = 6.8. Student R wrote: fixed 6.5, 6.25 (correct); intensity S_2 = 7, then *ε_2 = 6 − 4 = 2, S_3 = 7.4*; and *the intensity rule fits better, so SST is right.*

- **Task 1 (2 points).** 1 point: finds the error (ε_2 computed from the starting state 4 instead of S_2 = 7). 1 point: corrects it: ε_2 = −1, S_3 = 6.8.
- **Task 2 (1 point).** Error type: arithmetic (a slip inside a correct method: the right rule applied to the wrong state), with the fix *always use the state just computed*. Accept *reasoning* if the explanation says the state was not carried forward.
- **Task 3 (2 points).** 1 point: no record was compared with either path, so "fits better" has no basis. 1 point: even a better fit would not show SST is right (delta rules fit non-social systems; SST 5.1 status). No credit for agreeing or disagreeing with SST.
