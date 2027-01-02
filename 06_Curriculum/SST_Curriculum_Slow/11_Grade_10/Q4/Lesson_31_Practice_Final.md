# Lesson 31 — Practice Final
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Which kinds of reasoning does the final ask for, and how are marks earned? |
| **By the end** | Students mark a calculation answer with an element table (including error carried forward), complete a four-item practice paper on new invented cases (one item per quarter strand) at the final's pace of about a minute a point, each item ending in a decision, a source statement or a design as the final's items do, and classify the errors in a marked paper as arithmetic, convention, source or reasoning errors, naming the fix for each. |
| **Source** | All sections used this year, in particular SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables, B.2 Loop Dynamics; SST 3.2 Affective Weighting of Feedback; SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration |
| **Before** | [Lesson 30 — Building a Model Card](Lesson_30_Building_A_Model_Card.md) |
| **After** | [Lesson 32 — Final Examination](Lesson_32_Final_Examination.md) |
| **Student material** | [Printout (practice paper)](Printouts/Lesson_31_Printout.md) · [Homework](Homework/Lesson_31_Homework.md) |
| **Materials** | Printout (marking warm-up, worked item W, practice paper P1–P4, error-analysis table); calculators; a visible timer; the practice element tables below, projected after the timed section |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The final (Lesson 32, nine items, 50 points, 50 minutes) asks for the same kinds of reasoning the year has taught, on new invented cases: calculations under declared conventions (Q1), comparing a fixed-α rule with an intensity-weighted rule and reading update ratios (Q2), unrolling, decay and persistence (Q3), estimation, coders and bounded conclusions with the manuscript's status (Q4). Today students practise each kind once under time, then learn how marks are earned and where their errors come from.

Four things this lesson makes explicit:

1. **Marks are earned by elements.** Each item has an element table. A correct final number with no working earns only the final-number element; a wrong early number followed by correct method earns the later elements (error carried forward).
2. **Four kinds of error.** *Arithmetic* (a slip in a correct method), *convention* (a convention misapplied, or used without being declared as a classroom convention), *source* (a quotation not word for word, or without its section), *reasoning* (an overclaim, a circular argument, a change mistaken for a weight). Each has a different fix.
3. **No marks for agreeing.** No element anywhere rewards saying SST is right or wrong. A well-argued disagreement can earn full marks.
4. **Calculations are not the end of an item.** On the final, every item ends by asking students to decide, evaluate, justify or design something from their numbers, often with less framing than a test (no "(a) fixed, (b) intensity" steps). An answer that stops at the calculation leaves those elements behind. Each practice item ends the same way: P1 decides what a blank means, P2 quotes the two passages and states their tension, P3 says what a record would have to show to favour each model, P4 says what a change of coder does and does not alter.
5. **The pace is a minute a point.** The final asks students to read about 1,100 words and a full-mark script needs about 420 words and numbers, so short, complete answers win. The timed part today, P2–P4, is 15 points in 15 minutes with about the same reading and writing per point.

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

**P1** together (5 minutes), with the frame on the printout: *Declare: scale __, f __, α __, missing-round rule __. Then compute, then decide.*

**P1 (Q1 strand, 5 practice marks).** Corin, an invented astronomy-club member, expected 3 stars (1–5 scale) from the club's review; the review's warmth was recorded as 8 (0–10). Her state before the review was S = 5 (equal to the rescaled prediction). α = 0.4. (a) Rescale the prediction. (b) Compute ε, ΔS and the new state. (c) The next meeting was cancelled, and a clubmate's spreadsheet puts 0 in its cell. Decide whether the record supports that, and give the state after the meeting under the reading the record does support.

Answer: (a) (3 − 1) × 2.5 = 5 (C2, classroom convention). (b) ε = 8 − 5 = 3; ΔS = 0.4 × 3 = 1.2; S = 6.2. (c) Not supported: no feedback was sampled, and 0 would invent the coldest response (it would give ε = −6.2, ΔS = −2.48, S = 3.72). Under C5 (classroom convention) the state stays 6.2.

Element table: rescale (1) · ε (1) · ΔS and new S (1) · decision with reason (1) · state 6.2 under C5 (1).

### Independent application

Timed: 15 minutes for P2–P4 (printout), 15 marks: the final's pace of about a minute a point. Students work alone; the timer is visible. At 10 minutes, say quietly: *you should be on P4.* In the last two minutes of the timed section each student self-marks P2 against its element table (projected), so that the Discussion starts from one marked item per student.

**P2 (Q2 strand, 5).** Tobin, an invented sailing-club member: S_1 = 7; F_1 = 3 coded H; F_2 = 6 coded L. Work out S_2 and S_3 twice: once with one α of 0.5 for both rounds, once with 0.75 for the H round and 0.25 for the L round (C7, classroom convention). Then write from memory, word for word and with sections, what SST 3.2 says about weight and how SST Appendix B.1 describes α, and explain in one sentence why the two rules pull against each other.

Answer: Fixed: ε_1 = −4, S_2 = 5; ε_2 = 1, S_3 = 5.5. Intensity: ε_1 = −4, ΔS = −3, S_2 = 4; ε_2 = 2, ΔS = 0.5, S_3 = 4.5. SST 3.2: "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine" (the fragment "carries greater weight" is accepted); B.1: "Learning rate (affective sensitivity or emotional weighting factor)". B.2 applies one α every round, while 3.2 says some feedback carries greater weight, so B.2 as written cannot express 3.2's claim (tension 8).
Element table: fixed path (1) · intensity S_2 (1) · intensity S_3 from its own S_2 (1) · both quotations exact with sections (1) · tension sentence (1).

**P3 (Q3 strand, 5).** Corin: α = 0.5, S_1 = 8, F = 4, 2. (a) Compute S_2 and S_3, and write S_3 as weights on S_1, F_1 and F_2. (b) Then two meetings with no feedback. Give the two states B.2 predicts, and the two states under a decay term d = 0.2 toward baseline B = 5 (C9, classroom convention). Which recorded states at those meetings would favour B.2, and which would favour the decay model?

Answer: (a) S_2 = 6, S_3 = 4; S_3 = 0.25·8 + 0.25·4 + 0.5·2 = 4. (b) B.2 with C5: 4, 4. Decay: 4 − 0.2 × (4 − 5) = 4.2; 4.2 − 0.2 × (4.2 − 5) = 4.36. A record that stays at 4 favours B.2 with C5; one that rises toward 5 (about 4.2, then 4.36) favours the decay model.
Element table: stepwise states (1) · weights (1) · B.2 prediction across the gap (1) · decay states (1) · what a record would have to show for each model (1).

**P4 (Q4 strand, 5).** Tobin, three rounds (ε, ΔS): (−3, −0.75), (7, 2.8), (2, 0.5). (a) Find the SSE of α = 0.25 and of α = 0.4 (C13, classroom convention); which is the better fit? (b) Coders M and N coded intensity blind to ΔS: M coded the rounds L, H, L and N coded them H, L, L. For each coder, find the mean ratio of the rounds coded H and of those coded L, and find the share of rounds on which the coders agree. (c) Which of your answers would a change of coder leave alone, and which does it change?

Answer: (a) α = 0.25: residuals 0, 1.05, 0 → SSE 1.1025. α = 0.4: residuals 0.45, 0, −0.3 → SSE 0.2025 + 0.09 = 0.2925. 0.4 fits better, even though 0.25 fits two of the three rounds exactly: squaring makes the one large miss (1.05) cost more than two smaller ones. (b) Ratios 0.25, 0.4, 0.25. M: α_H = 0.4, α_L = 0.25. N: α_H = 0.25, α_L = (0.4 + 0.25) ÷ 2 = 0.325. Agreement 1 of 3 (round 3). (c) No: the single-α grid uses no codes. The coder decides the H–L contrast, which reverses (+0.15 under M, −0.075 under N), so any conclusion about intensity weighting from this record depends on who coded it.
Element table: both SSEs (1) · choice of 0.4 (1) · both coders' α_H and α_L (1) · agreement (1) · grid unchanged, contrast reverses (1).

Budget (counted by script): P2–P4 ask students to read about 250 words (about 17 a point), and lean full-mark answers need about 125 words and numbers (about 8 a point), the same writing pace as the final (about 8 a point, with about 22 words a point to read).

## Discussion (8 minutes)

Project the element tables. Students check their own marking of P2, mark a partner's P3 and P4, then fill the error-analysis table on the printout (*Item · Element lost · Error type · Fix*).

1. *Which error type cost the most marks across the room, and what is its fix?*

   *Expected reasoning:* Usually reasoning and source errors at the ends of items: P2's quotations or tension sentence, P3's record criterion, P4(c). Calculations mostly survive because of error carried forward, while an item's last element is lost whenever the answer stops at the numbers.

   *Common wrong answer:* *arithmetic, so I need to be more careful.*

   *Response:* Check the table; arithmetic slips usually cost one element each because of error carried forward, while stopping at the calculation costs the element the final always puts last.

2. *In P2, a partner wrote that 3.2 says intense feedback "has more weight". What mark, and why?*

   *Expected reasoning:* 0 for the quotation element: the words are not the manuscript's ("carries greater weight"); a paraphrase is fine only without quotation marks.

   *Common wrong answer:* *full marks, it means the same.*

   *Response:* In this course a quotation is word for word or it is not a quotation.

3. *In P4, why might someone choose 0.25?*

   *Expected reasoning:* It fits two rounds exactly, which looks like a better fit; but the declared criterion is the total squared error, and that is smaller for 0.4. If a different criterion were wanted, it would have to be declared in advance.

   *Common wrong answer:* *0.25 is right because most rounds agree.*

   *Response:* That is a different method (counting exact fits); state it and its cost, or use the declared one.

## Exit and Close (4 minutes)

**Exit ticket**
1. An invented answer to P3(b) reads: *B.2 predicts the state rises to 4.36.* Which error type is this, and what is the fix?
2. Another answer to P3 gives every number correctly and then stops. Which element does it lose, and what one sentence would earn it?

**Answers**
1. A convention error (also accept reasoning): 4.36 comes from the added decay term C9, not from B.2; B.2 with C5 predicts 4, 4. Fix: name which model each number comes from.
2. The last element (what a record would have to show to favour each model). For example: *a record that stays at 4 favours B.2 with C5; one that rises toward 5 favours the decay model.*

Final setup (last minute): show the Lesson 32 time checks (item 1 by 7 minutes, items 2–3 by 18, items 4–7 by 38, item 9 begun by 44, pens down at 50), the seating plan, and what to bring (a calculator and pens; no phone, no notes).

Close: *The final is next lesson, in this room, for the full period: nine items, 50 points, about a minute a point. Every case will be new; every kind of reasoning, and every kind of item ending, is one you have practised today.*

## Support and extension

**Support.** Students who ran out of time in the timed section do P4 at home before the final with the element table beside them; give them the frame *Residual = ΔS − α × ε* at the top of the page (the final prints it in its conventions line). For students who lost source marks, a half-page list of this year's exact quotations with their sections is provided from the lesson files (3.2, B.1, B.2, 5.0, 5.1, 5.3).

**Extension.** Write a fifth practice item, with its element table, that tests the difference between a model's prediction and a delayed record (Lesson 18) on a new invented case, and trade with a partner.

## Homework notes

Homework 31: an invented answer by "Student R" to a Rafe item (chess club, S_1 = 4, F_1 = 9 coded H, F_2 = 6 coded L; fixed α 0.5 and intensity rule 0.6/0.2, C7, classroom convention). Correct values: fixed: ε_1 = 5, S_2 = 6.5; ε_2 = −0.5, S_3 = 6.25. Intensity: ΔS_1 = 3, S_2 = 7; ε_2 = −1, ΔS_2 = −0.2, S_3 = 6.8. Student R wrote: fixed 6.5, 6.25 (correct); intensity S_2 = 7, then *ε_2 = 6 − 4 = 2, S_3 = 7.4*; and *the intensity rule fits better, so SST is right.*

- **Task 1 (2 points).** 1 point: finds the error (ε_2 computed from the starting state 4 instead of S_2 = 7). 1 point: corrects it: ε_2 = −1, S_3 = 6.8.
- **Task 2 (1 point).** Error type: arithmetic (a slip inside a correct method: the right rule applied to the wrong state), with the fix *always use the state just computed*. Accept *reasoning* if the explanation says the state was not carried forward.
- **Task 3 (2 points).** 1 point: no record was compared with either path, so "fits better" has no basis. 1 point: even a better fit would not show SST is right (delta rules fit non-social systems; SST 5.1 status). No credit for agreeing or disagreeing with SST.
