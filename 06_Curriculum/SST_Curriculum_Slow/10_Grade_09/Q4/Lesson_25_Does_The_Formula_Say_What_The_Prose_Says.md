# Lesson 25 — Does the Formula Say What the Prose Says?
**Grade 9** · The SST Proposal · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Does the update rule in Appendix B.2, by itself, contain SST 2.2's special sensitivity to disconfirming feedback and SST 3.5's resistance to change? |
| **By the end** | Students compute paired updates that test a prose claim against B.2, state whether the claim has a formal counterpart, list prose features with no symbol, and explain what B.5 leaves unspecified. |
| **Source** | SST 2.2 Real-Time Feedback Sampling · SST 2.3 Prediction Error Detection · SST 2.4 Role Recalibration · SST 3.5 Role Compression and Identity Fixation · SST Appendix A: Defined Terms and Concepts · SST Appendix B.1 Core Loop Variables · SST Appendix B.2 Loop Dynamics · SST Appendix B.5 Compression Function |
| **Before** | [Lesson 24 — What Would Count Against?](../Q3/Lesson_24_What_Would_Count_Against.md) |
| **After** | [Lesson 26 — Congruence in a Finite Record](Lesson_26_Congruence_In_A_Finite_Record.md) |
| **Student material** | [Printout](Printouts/Lesson_25_Printout.md) · [Homework](Homework/Lesson_25_Homework.md) · [Q4 Project](Project/Q4_Project.md) (set today) |
| **Materials** | Printout (2.2 and 3.5 quotations, B.1–B.2 symbol–word table, worked-example table, counterpart table with seven prose rows, Teodor's seven-tournament table, B.5 illustration record); Q4 Project sheet; calculators allowed but not needed |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Appendix B says its purpose is "to formalize how internal simulations and emotional feedback interact to stabilize identity through recursive synchronization" (SST Appendix B). Students have computed the B.2 rule all year. This lesson asks a different question: when the prose sections make a claim, does the formula, as written, do what the claim says?

**Formal counterpart** (term taught today): the symbol or rule in Appendix B that expresses a claim made in the prose sections.

Two checks carry the lesson.

1. **SST 2.2:** "The system is especially sensitive to disconfirmatory feedback, which may suggest that the internal model of self-presentation or social role is inaccurate." In B.2 the update is S_{t+1} = S_t + α·ε_t. The change ΔS_t = α·ε_t is the same size for an error of +1 as for an error of −1, and nothing in B.1 or B.2 gives some errors extra weight. If "disconfirmatory" means feedback less approving than predicted (a negative ε on our feedback scale), B.2 by itself has no counterpart for "especially sensitive". If it means any mismatch at all, B.2 does respond only when ε ≠ 0, but it still gives every mismatch the same proportional treatment; there is nothing "especially" about it. The manuscript does not say which reading it intends, so students state the reading they test.
2. **SST 3.5:** "Once repeated simulations yield consistent, low-error outcomes across multiple contexts, the system compresses this pattern into a stabilized identity unit. This unit becomes resistant to further change." Note the condition "across multiple contexts": a one-context record does not meet it, so the check below is about what the formula does, not a test of the claim. B.2 uses only the current S_t and the current F_t. After six steps with ε = 0 a disapproving code moves S exactly as far as the same code would have moved it on the first step. B.2 is history-blind: it has no counterpart for resistance to change.

**B.5** writes a compression function C(S_{t-n}, …, S_t) → S*, where S* is "a compressed, trait-like identity construct representing stable simulation convergence across time" (SST Appendix B.5). It names compression but gives no rule for C and no line saying how S* changes the B.2 update. Appendix A's entry is headed "Identity Compression", while section 3.5 is headed "Role Compression and Identity Fixation".

**Identity compression** (term taught today): "The consolidation of repeated successful simulations into a fixed identity construct" (SST Appendix A).

This is also where tension 6 returns. In Lesson 7 the class found three five-part lists with no crosswalk. Today they find prose features that have no symbol at all: the Abstract's R(t) (Role); the Abstract's A(t) (Affective weight), which may or may not be α; SST 2.3's claim that the error "is encoded in physiological and emotional responses"; SST 2.4's "emotional valence associated with specific roles".

Conventions in use today: the feedback scale −3 to +3, f(S) = S so that F̂_t = S_t, and α = 0.5 (each a classroom convention, not a manuscript value). The two compression rules in the B.5 illustration, ‘last value’ and ‘mean of the last four values’, are also classroom conventions; the manuscript gives neither.

**The misunderstanding this lesson prevents:** ‘Appendix B formalizes SST, so every prose claim is already in the formula.’ The opposite overreach also needs stopping: showing that B.2 has no counterpart for a claim does not show the claim is false. It shows only what the formal model, as written, does and does not express.

## Opening Problem (7 minutes)

Project the two lines from the printout:

> SST 2.2: "The system is especially sensitive to disconfirmatory feedback"
> SST Appendix B.2: S_{t+1} = S_t + α·ε_t

Put this to the class: *A what-if, not one of Pell's records: Pell's simulation stands at 0. One week the archivist codes the callers +1; another week, starting again from 0, the archivist codes them −1. Using only the B.2 rule with α = 0.5 (classroom convention), which week changes Pell's simulation more?* Students write a one-word guess (the +1 week, the −1 week, or the same) and one reason. Do not compute yet.

- **‘The −1 week, because 2.2 says the system is especially sensitive to disconfirming feedback.’** This is the most common answer. Write it on the board as a claim about the prose, and say the Mini-Lesson will check whether the formula agrees.
- **‘The same, because α is the same both times.’** Ask the student to hold this until the numbers are on the board.
- **‘The +1 week, because approval feels stronger.’** Point out that this reasons from how feedback might feel, not from the rule. The question asks what B.2 computes.

## Mini-Lesson (11 minutes)

Teacher script, in short:

- ‘All year we have used B.2 as a tool. Today we use it as a test. The prose makes a claim; we ask whether the formula does what the claim says.’
- ‘When it does, we call that rule the claim's *formal counterpart*. When it does not, we write 'none in B.1–B.2' and say why.’
- ‘We are checking the formula, not the world. A missing counterpart does not make a prose claim false.’
- ‘First decide what the claim means. 'Disconfirmatory' could mean feedback less approving than predicted, or any mismatch. We test the first reading now and come back to the second in Discussion.’

### Worked example

Pell, what-if (not one of his records), α = 0.5 (classroom convention), f(S) = S (classroom convention), feedback scale −3 to +3 (classroom convention). Two separate single steps, each starting from S_t = 0.

| Case | t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|---|
| Approving week | 1 | 0 | 0 | 1 | 1 | 0.5 | 0.5 |
| Disapproving week | 1 | 0 | 0 | −1 | −1 | −0.5 | −0.5 |

Steps, read aloud: F̂_1 = f(S_1) = 0. ε_1 = F_1 − F̂_1, giving 1 − 0 = 1 in the first case and −1 − 0 = −1 in the second. ΔS_1 = α·ε_1 = 0.5 × 1 = 0.5 and 0.5 × (−1) = −0.5. S_2 = 0 + 0.5 = 0.5 and 0 + (−0.5) = −0.5.

**Answer:** the two updates are the same size (0.5) in opposite directions. Read as ‘extra weight for feedback less approving than predicted’, SST 2.2's claim has no formal counterpart in B.1–B.2: one α multiplies every error.

### Non-example

*‘B.2 does express 2.2, because B.1 calls α the 'emotional weighting factor'.’* This looks right because B.1 glosses α as "Learning rate (affective sensitivity or emotional weighting factor)". It is wrong because α is a single number applied to every error. A weighting factor that weights every error identically cannot make disconfirming feedback count more. A second non-example to name briefly: *‘So 2.2 is false.’* The calculation shows only what B.2 contains; it says nothing about whether any system is especially sensitive to disconfirming feedback.

## Workshop (20 minutes)

### Guided practice

Counterpart table (printout, Part C). Work it with the class row by row. For each prose claim students write the B.1–B.5 counterpart, or "none", or ‘named only’, and one reason. Support: the column headings, the B.1–B.2 symbol–word table, and the starter *‘The counterpart is … because …’* or *‘There is no counterpart because nothing in B.1–B.5 …’*.

| # | Prose claim (exact words, section) | Expected answer |
|---|---|---|
| 1 | SST 2.3: "When the observed emotional feedback deviates from the predicted simulation, an affective prediction error is generated." | Counterpart: ε_t = F_t − F̂_t (B.1, B.2 step 2). |
| 2 | SST 2.3: the error "is encoded in physiological and emotional responses" | None: no B symbol stands for a physiological or emotional response. |
| 3 | SST 2.4: "The simulation engine adapts by updating the internal model of self-in-context." | Counterpart: S_{t+1} = S_t + α·ε_t (B.2 step 3). |
| 4 | SST 2.4: "emotional valence associated with specific roles" | None: B has no symbol for a role or for a valence attached to one. |
| 5 | Abstract: R(t), "Role" | None: no B symbol for role. |
| 6 | Abstract: A(t), "Affective weight" | Possible match only: α is glossed "emotional weighting factor" (B.1), but the manuscript never says A(t) is α. |
| 7 | SST 3.5: "the system compresses this pattern into a stabilized identity unit" | Named only: B.5 writes C(S_{t-n}, …, S_t) → S* but gives no rule for C and no link from S* back to B.2. |

At row 7 show the one-line illustration on the board (printout, Part D). Record of S values: 2, 1, 0.5, 0.75, 1, 1. Rule ‘last value’ (classroom convention): S* = 1. Rule ‘mean of the last four values’ (classroom convention): S* = (0.5 + 0.75 + 1 + 1) ÷ 4 = 3.25 ÷ 4 = 0.8125. Two analysts reading the same B.5 line can report different S* values from the same record. Neither rule is SST's.

### Independent application

Teodor, the Fenwick Chess Club's tournament announcer, in his second season (its tournaments are numbered from 1 again). The club secretary codes the players' response to his announcements on the feedback scale. α = 0.5, f(S) = S (both classroom conventions). S_1 = 1. Second-season tournaments 1–6: F = 1 each time. Tournament 7: F = −1. Students complete the seven-row table, then answer: (a) how far does S move at tournament 7? (b) how far would it have moved if the −1 had come at tournament 1? (c) what does SST 3.5 claim that this shows B.2 does not do?

Expected answer:

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1–6 (each row) | 1 | 1 | 1 | 0 | 0 | 1 |
| 7 | 1 | 1 | −1 | −2 | −1 | 0 |

(a) ΔS_7 = −1, so S_8 = 0. (b) At tournament 1, S_1 = 1, F_1 = −1 gives ε_1 = −2 and ΔS_1 = −1, the identical change. (c) SST 3.5 says the stabilized unit "becomes resistant to further change"; B.2 uses only the current S_t and F_t, so six congruent tournaments make no difference to the size of the next update. B.2 by itself has no counterpart for resistance to change. Full answers also say the 3.5 condition is "consistent, low-error outcomes across multiple contexts", and Teodor's record has only one context, so even the prose claim's condition is not fully met here.

## Discussion (8 minutes)

1. *‘Teodor's table shows that 3.5 is wrong.’* Agree or disagree?
   *Expected reasoning:* Strong answer: disagree; the table shows what B.2 computes, not what any system does. A missing formal counterpart is a gap between the prose and the formula, which a later version of the model could fill (for example by letting α shrink after long congruent runs, an added assumption).
   *Common wrong answer:* Agreeing, because ‘the maths shows no resistance’.
   *Response:* Ask what data from the world appears in the table. None does; the codes are invented and the rule is fixed by us.
2. Go back to the other reading of 2.2: "disconfirmatory" means any mismatch. Does B.2 express 2.2 under that reading?
   *Expected reasoning:* Strong answer: partly. B.2 updates only when ε ≠ 0, so confirming feedback (ε = 0) changes nothing and mismatches do, but every mismatch is treated in proportion to its size, so the word "especially" still has no counterpart.
   *Common wrong answer:* ‘yes, fully, because errors drive updates’.
   *Response:* Ask what in B.2 would be different if the sentence said "sensitive" without "especially". Nothing would.
3. Someone proposes using α = 1 for negative errors and α = 0.5 for positive errors. Is that SST's model?
   *Expected reasoning:* Strong answer: no; it is an added assumption that gives 2.2 a counterpart. The manuscript gives one α (B.1, B.2) and never two. It may be a useful model; it must be labelled as ours. Grade 10 studies weighting in depth.
   *Common wrong answer:* ‘yes, because 2.2 implies it’.
   *Response:* Implying a need for something is not writing it down; ask for the B line that contains two α values.

## Exit and Close (4 minutes)

**Exit ticket**

1. α = 0.5 (classroom convention), f(S) = S. S_t = −1. Compute ΔS_t when F_t = 1 and when F_t = −3.
2. Name one prose feature with no formal counterpart in Appendix B, with its section.
3. What does B.5 leave unspecified?

**Answers**

1. F_t = 1: ε_t = 2, ΔS_t = 1. F_t = −3: ε_t = −2, ΔS_t = −1. Same size, opposite sign.
2. Any one of: 2.3 "encoded in physiological and emotional responses"; 2.4 "emotional valence associated with specific roles"; the Abstract's R(t) (Role). A(t) is acceptable only if the student says it possibly matches α but is not stated.
3. The rule for the compression function C (and how S* would change later updates). Accept either.

Close: ‘The formula does some of what the prose says and not all of it. Tomorrow we look at the next prose word that has a formula attached, 'synchronized', and ask what a finite record can show.’

Hand out the [Q4 Project](Project/Q4_Project.md) sheet. Read the task aloud, show the four claims to choose from, and say that it is due after Lesson 30, before the Q4 test.

## Support and extension

- **Support:** for the Opening Problem and the exit ticket, give students the two-row worked-example table with the S_t and F̂_t columns already filled, so the work is ε and ΔS only. For the counterpart table, let students first sort the seven rows into two piles (a symbol exists / no symbol) before writing reasons.
- **Support for history-blindness:** have students cover rows 1–6 of Teodor's table with a strip of paper and compute row 7 again. The answer does not change, which is the point.
- **Extension:** write a formal counterpart for 2.2's sensitivity yourself: use α₋ = 1 when ε_t < 0 and α₊ = 0.5 when ε_t ≥ 0 (both classroom conventions). Starting at S_1 = 0, run F = −1 then F = 1 and compare with the single-α run. (Answer: with two rates, ε_1 = −1, ΔS_1 = −1, S_2 = −1; ε_2 = 2, ΔS_2 = 1, S_3 = 0. With α = 0.5 throughout: S_2 = −0.5, ε_2 = 1.5, ΔS_2 = 0.75, S_3 = 0.25.) Then write one sentence saying plainly that this is an added assumption, not SST's rule.

## Homework notes

The homework uses a new invented case: Marisol, the new tannoy announcer at Eastmoor Cricket Club, with the club scorer coding the crowd's response. α = 0.5, f(S) = S, feedback scale (all classroom conventions).

- **Task 1 (2 points).** S_t = 1. F_t = 3: ε_t = 2, ΔS_t = 1 (1 point for both). F_t = −1: ε_t = −2, ΔS_t = −1; the updates are equal in size, so under the ‘less approving than predicted’ reading B.2 has no counterpart for 2.2's "especially sensitive" (1 point).
- **Task 2 (2 points).** Matches 1–5: F = 1, S stays 1, ε = 0. Match 6: F = −2, ε = −3, ΔS = −1.5, S_7 = −0.5 (1 point). If F = −2 had come at match 1 (S_1 = 1): ε = −3, ΔS = −1.5, the same change; so B.2 has no counterpart for 3.5's "resistant to further change" (1 point).
- **Task 3 (1 point).** S record 0, 0.5, 1, 1.5, 1.5: ‘last value’ gives 1.5; ‘mean of the last four’ gives (0.5 + 1 + 1.5 + 1.5) ÷ 4 = 1.125. Both values plus the reason ‘B.5 gives no rule for C’ earn the point.
