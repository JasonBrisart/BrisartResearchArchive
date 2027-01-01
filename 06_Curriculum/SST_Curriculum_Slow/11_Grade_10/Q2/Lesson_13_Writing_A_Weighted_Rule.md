# Lesson 13 — Writing a Weighted Rule
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How could B.2 be rewritten so that it says what SST 3.2 says, and what must be declared when we do it? |
| **By the end** | Students write a round-by-round α_t rule for one or both of 3.2's conditions, declare its values as classroom conventions, check that α_t stays between 0 and 1, say which reading of B.1's α parenthesis it adopts, and state that the manuscript gives no link between the Abstract's A(t) and α. |
| **Source** | SST Appendix B.1 Core Loop Variables; SST Appendix B.2 Loop Dynamics; SST 3.2 Affective Weighting of Feedback; SST Abstract |
| **Before** | [Lesson 12 — Bigger Change or Bigger Weight?](Lesson_12_Bigger_Change_Or_Bigger_Weight.md) |
| **After** | [Lesson 14 — Two Rules, One Record](Lesson_14_Two_Rules_One_Record.md) |
| **Student material** | [Printout](Printouts/Lesson_13_Printout.md) · [Homework](Homework/Lesson_13_Homework.md) |
| **Materials** | Printout (B.1 α line and the Abstract symbol list, the six-point declaration checklist, starter designs A and B, Design D table, classmate's rule E, a blank rule card); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lessons 11 and 12 used two ready-made rules. Today students write one, and the point is the declaring, not the cleverness.

**Two readings of B.1.** B.1 describes α as "Learning rate (affective sensitivity or emotional weighting factor)". The parenthesis can be read two ways:

1. *Affective sensitivity*: a setting of the whole system, the same for every round. This matches B.2, where α has no round index.
2. *Emotional weighting factor*: a weight attached to a piece of feedback, which could differ from round to round. This matches SST 3.2.

The manuscript does not say which reading is meant, or whether "or" means "also called" or "one of these two". A rule that writes α_t (with a round index) has adopted reading 2. A rule with one α has adopted reading 1. Either is allowed; neither is the manuscript's own.

**Tension 6, revisited.** The Abstract lists the symbols {S(t), R(t), E(t), F(t), A(t)} for "Simulation, Role, Environmental feedback, Feedback valence, and Affective weight" (SST Abstract). A(t) has a time index and is called a weight, so it is tempting to write α_t = A(t). B.1 never uses A(t), and the manuscript gives no crosswalk between the two symbol lists. Setting α_t = A(t) is therefore an identification we add, and a rule card must say so.

**Declaration checklist** (every rule written this quarter meets all six):

1. **Input**: what decides α_t (the intensity code, the surprise |ε_t|, or both).
2. **Values**: every number, labelled "classroom convention, not a manuscript value".
3. **Range**: 0 < α_t ≤ 1 for every round the declared scale allows (cap if necessary; Lesson 3 showed α above 1 overshoots).
4. **Reading**: which reading of B.1's parenthesis the rule adopts.
5. **Silence**: what the manuscript does not supply (no α values; no stated link between A(t) and α).
6. **Coverage**: which of 3.2's conditions the rule leaves out, if any.

**The misunderstanding this lesson prevents.** That writing a rule which "matches 3.2" means discovering SST's rule. It means adding assumptions the manuscript does not make, and the honest version lists them.

## Opening Problem (7 minutes)

Board: B.1's α line, "Learning rate (affective sensitivity or emotional weighting factor)".

Ask: "Are *affective sensitivity* and *emotional weighting factor* the same thing? Give an invented example where they would come apart." Pairs, 3 minutes.

- *"Same thing, two names."* Possible reading; ask whether a sensitivity would change from rehearsal to rehearsal.
- *"Sensitivity is about Tavi; weighting is about the feedback."* That is the distinction. Ask which one 3.2 needs (the second: intense or unexpected *feedback* carries greater weight).
- *"A sensitive person would weight everything more."* Good: that is a bigger α for every round (reading 1), which gives no extra weight to intense rounds.

Close: "Today you choose a reading and write it down."

## Mini-Lesson (11 minutes)

Script: "B.2 says S_{t+1} = S_t + α·ε_t. We are going to put a little t on α, so it can change from round to round. That one subscript is an assumption, and we will say so. Then we decide what makes α_t bigger: 3.2 gives two candidates, intensity and surprise."

Put the checklist on the board and the two starter designs (both classroom models, not manuscript rules):

- **Design A (intensity):** α_t = 0.25 on L rounds, 0.75 on H rounds (convention C7).
- **Design B (surprise):** α_t = 0.2 + 0.1·|ε_t|, capped at 1 (classroom convention).

### Worked example

One Tavi round: S_t = 3, F_t = 7, coded H (the section cheers loudly). ε_t = 4.

| | Design A | Design B |
|---|---|---|
| α_t | 0.75 (code H) | 0.2 + 0.1 × 4 = 0.6 |
| ΔS_t | 0.75 × 4 = 3 | 0.6 × 4 = 2.4 |
| S_{t+1} | 6 | 5.4 |
| Range check | 0.25 and 0.75 are both in (0, 1] | largest error on the 0–10 scale is 10: 0.2 + 1.0 = 1.2, so the cap is needed |
| Reading of B.1 | weighting factor (α_t varies) | weighting factor (α_t varies) |
| Leaves out | the unexpected condition | the intense condition |

Each design models one condition of 3.2 and is silent on the other.

### Non-example

A student submits: *α_t = 0.75 when the feedback is unfavorable (F_t < 5), 0.25 when favorable. This is my intensity-weighted rule, because criticism is emotional.*

It looks like an intensity rule (two α values, emotional reasoning). It is not one: it codes **valence**, not intensity. Lesson 10 showed a quiet unfavorable remark is L, and a loud cheer is H and favorable. 3.2 names intense or unexpected feedback, not unfavorable feedback. (SST 2.2's "especially sensitive to disconfirmatory feedback" does not rescue it either: disconfirmatory means a non-zero error of either sign, Lesson 8.)

## Workshop (20 minutes)

### Guided practice

Build **Design D** together, which answers to both conditions: α_t = b + 0.1·|ε_t|, with b = 0.1 on L rounds and b = 0.4 on H rounds, capped at 1 (all classroom conventions). Fill the table:

| ε_t | code | α_t before cap | α_t used | ΔS_t |
|---|---|---|---|---|
| 1 | L | 0.2 | 0.2 | 0.2 |
| 5 | L | 0.6 | 0.6 | 3 |
| 1 | H | 0.5 | 0.5 | 0.5 |
| 5 | H | 0.9 | 0.9 | 4.5 |
| 8 | H | 1.2 | 1 | 8 |

Read the first four rows as a 2×2: at the same surprise, H gets more weight (0.2 → 0.5; 0.6 → 0.9); at the same intensity, more surprise gets more weight (0.2 → 0.6; 0.5 → 0.9). The last row hits the cap: α_t = 1 means the state jumps all the way to the feedback (S_{t+1} = F_t), as in Lesson 3.

Then complete the checklist for Design D on the printout: input both; values b = 0.1/0.4, slope 0.1, cap 1, all classroom conventions; range needs the cap (|ε| = 10 with H gives 1.4); reading 2; silence: no values in SST and no stated A(t)–α link; coverage: both conditions, but 3.2 does not say they add, so the "plus" is our assumption too.

### Independent application

A classmate proposes **rule E**: α_t = 0.3·|ε_t|, no cap. Students, alone:

(a) Which condition of 3.2 does E model? (b) Compute α_t and S_{t+1} for the round S_t = 3, F_t = 7. (c) What goes wrong, and how would you repair it? (d) Then write your own rule on the blank rule card, meeting all six checklist points.

Expected answers: (a) unexpected only. (b) ε = 4, α_t = 1.2, ΔS = 4.8, S_{t+1} = 7.8, which is past the feedback of 7 (overshoot). (c) α_t exceeds 1 whenever |ε_t| > 3.33…; repair by capping at 1, or by a smaller slope such as 0.1 (any repair that keeps α_t ≤ 1 for |ε| up to 10 is acceptable). (d) Any rule card meeting the six points; check especially that values are labelled as conventions and the A(t) silence is stated.

## Discussion (8 minutes)

1. **Your rule uses α_t. Has SST told you that α changes from round to round?**

   *Expected reasoning:* No; B.2's α has no index. The subscript follows reading 2 of B.1 and 3.2's claim, but it is our choice.

   *Common wrong answer:* "yes, 3.2 says so."

   *Response:* 3.2 says intense or unexpected feedback carries greater weight; it does not mention α at all. Ask where α and 3.2 are ever connected in the text.

2. **A student writes α_t = A(t) 'because the Abstract defines A(t) as Affective weight'. What should the rule card say?**

   *Expected reasoning:* The card must declare it as an added identification, because the manuscript never links the Abstract's symbols to Appendix B's (tension 6).

   *Common wrong answer:* 'it's obviously the same thing.'

   *Response:* The Abstract's F(t) is "Feedback valence" while B.1's F_t is "External emotional feedback": same letter, different meaning. Same-looking symbols are not a crosswalk.

3. **Design D adds the intensity part and the surprise part. Does 3.2 say they add?**

   *Expected reasoning:* No; 3.2 joins the conditions with "or" and gives no rule for combining them. Adding, multiplying, or taking the larger are all possible conventions.

   *Common wrong answer:* "intense and unexpected must be extra strong."

   *Response:* Lesson 9's P4 showed "both … and" is not in the text; neither is a rule for combining.

## Exit and Close (4 minutes)

**Exit ticket**
1. One round: ε_t = −2, coded L. Give α_t and ΔS_t under Design A and under Design B.
2. A rule writes α with a round index t. Which reading of B.1's parenthesis has it adopted?
3. True or false: the manuscript states that A(t) is α.

**Answers**
1. Design A: α_t = 0.25, ΔS_t = −0.5. Design B: α_t = 0.2 + 0.2 = 0.4, ΔS_t = −0.8.
2. Emotional weighting factor (a weight that can differ from round to round).
3. False: the manuscript gives no crosswalk between the Abstract's A(t) and B.1's α.

Close: "Next lesson we stop designing and test: two rules against a recorded set of updates, using ratios."

## Support and extension

**Support.** Give students a partly filled rule card: input "intensity code"; values "0.3 (L) and 0.7 (H), classroom convention"; range "both between 0 and 1"; they complete reading, silence and coverage. Then they write a second card from scratch.

**Extension.** Write a rule in which intensity and surprise combine by *multiplying* rather than adding (for example α_t = k·|ε_t| with k = 0.05 on L and 0.15 on H, capped at 1). Find one round on which it and Design D give different α_t, and one on which they agree. (Example: ε = 2, H gives 0.3 under the product rule and 0.6 under D, so they differ. ε = 8, H gives 1.2 under both before the cap and 1 after it, so they agree; in fact they agree on every H round with |ε_t| ≥ 7, because both are capped. On L rounds they never agree: 0.05·|ε_t| is always below 0.1 + 0.1·|ε_t|. The lesson: a cap can hide a difference between rules, so a record of very large errors cannot tell these two rules apart.)

## Homework notes

Homework: [Lesson 13 Homework](Homework/Lesson_13_Homework.md), two rules from Rafe's chess club (invented). 5 points.

- **Task 1 (1 point).** Rule R1 (α_t = 0.5 on H, 0.5 on L) gives every round the same α: it is the fixed-α rule written in two lines, so it cannot give intense rounds greater weight.
- **Task 2 (2 points).** Rule R2: α_t = 0.15·|ε_t| + 0.3 on H rounds (+0 on L), no cap.
  Round 1 (S 2, F 6, H): ε 4, α 0.9, ΔS 3.6, S_{next} 5.6.
  Round 2 (S 8, F 2, H): ε −6, α 1.2, ΔS −7.2, S_{next} 0.8.
  Round 3 (S 5, F 7, L): ε 2, α 0.3, ΔS 0.6, S_{next} 5.6.
  2 points for all three rows; 1 point for two.
- **Task 3 (1 point).** Round 2 overshoots: α 1.2 > 1 moves the state past the feedback (0.8 is below F = 2). Repair: cap α_t at 1 (then ΔS −6, S_{next} 2) or reduce the coefficients. Point for naming the overshoot and giving a repair.
- **Task 4 (1 point).** R2 adopts the weighting-factor reading (α varies by round); the manuscript does not state that A(t) is α (no crosswalk). Point for both parts.
