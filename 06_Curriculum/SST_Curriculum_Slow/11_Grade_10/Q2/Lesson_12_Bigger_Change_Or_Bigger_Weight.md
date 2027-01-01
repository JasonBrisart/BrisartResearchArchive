# Lesson 12 — Bigger Change or Bigger Weight?
**Grade 10** · Affective Weight and Persistence · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | When a surprising round changes the state more, has it received more weight? |
| **By the end** | Students compute the update ratio ΔS_t ÷ ε_t for each round of a record, use it to decide whether surprising rounds received more weight or only a bigger change, and handle rounds with a negative or zero error correctly. |
| **Source** | SST 3.2 Affective Weighting of Feedback; SST Appendix B.2 Loop Dynamics |
| **Before** | [Lesson 11 — One Alpha or Many](Lesson_11_One_Alpha_Or_Many.md) |
| **After** | [Lesson 13 — Writing a Weighted Rule](Lesson_13_Writing_A_Weighted_Rule.md) |
| **Student material** | [Printout](Printouts/Lesson_12_Printout.md) · [Homework](Homework/Lesson_12_Homework.md) |
| **Materials** | Printout (opening record, ratio tables for the worked example, the guided record G and the independent record I, exit ticket); calculators |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

SST 3.2 says unexpected feedback "carries greater weight". Lesson 10 turned *unexpected* into surprise, |ε_t|. So the question is: does a round with a bigger surprise get a bigger weight?

The trap: under B.2 with one fixed α, the update is ΔS_t = α·ε_t. A round with four times the error gets four times the change, with no extra weight at all. A bigger change is what the fixed-α rule produces automatically; it cannot count as evidence that surprise *adds* weight.

To see the weight a round actually received, divide the change by the error:

**update ratio** = ΔS_t ÷ ε_t for one round: the weight the round actually received (classroom convention C8, not a manuscript value).

- Under the fixed-α rule every round's ratio equals α.
- If surprise adds weight, the ratio rises with |ε_t|.
- Use the signed values: ΔS_t and ε_t have the same sign under any rule with a positive α, so the ratio is positive. A ratio computed as −1.2 ÷ 3 instead of −1.2 ÷ −3 is an arithmetic slip, not a negative weight.
- When ε_t = 0 the ratio is 0 ÷ 0, which is undefined: such a round tells us nothing about weight.

This also sharpens Lesson 9's parse. 3.2 names two effects: "carries greater weight" and "leads to stronger recalibration". For unexpected feedback, the second effect (a bigger change) is already built into B.2 with a fixed α; the first (a bigger ratio) is not. So a record can show unexpected rounds producing stronger recalibration without showing that they carried greater weight.

**The misunderstanding this lesson prevents (M4).** *Unexpected feedback weighs more is shown whenever a big error produces a big change.* It is not; the ratio is the discriminating observation.

## Opening Problem (7 minutes)

Board, two rounds from an invented Tavi record:

| Round | What happened | ε_t | ΔS_t |
|---|---|---|---|
| A | The conductor says 'a bit warmer than I expected' | 1 | 0.3 |
| B | The whole section thanks Tavi for the new seating plan; Tavi expected grumbling | 4 | 1.2 |

A player comments: *Round B was unexpected and moved Tavi four times as far. That is SST 3.2's greater weight in action.*

Pairs, 3 minutes: Is the comment right? What would you check?

- *"Yes, 1.2 is four times 0.3."* Agree with the arithmetic, then ask: how big was the error in B compared with A? (Also four times.)
- *"Both moved 0.3 of the error."* That is the key observation; ask them to say how they found it (divide).
- *"We need to know α."* Good instinct: the ratio *is* the α each round effectively used.

## Mini-Lesson (11 minutes)

Script: "A bigger push from a bigger error is not a heavier weight. Weight is how much of the error gets used. So we divide: change over error. We'll call that the update ratio, convention C8. If every ratio is the same, one α would do the job, whatever 3.2 says."

### Worked example

Two rules on the same two errors, ε = 1 and ε = 4.

Fixed-α rule, α = 0.3 (classroom convention):

| ε_t | ΔS_t = 0.3·ε_t | update ratio ΔS_t ÷ ε_t |
|---|---|---|
| 1 | 0.3 | 0.3 |
| 4 | 1.2 | 0.3 |

Invented surprise-weighted rule, α_t = 0.1·|ε_t| (a classroom model of the unexpected condition, not a manuscript rule):

| ε_t | α_t | ΔS_t | update ratio |
|---|---|---|---|
| 1 | 0.1 | 0.1 | 0.1 |
| 4 | 0.4 | 1.6 | 0.4 |

Conclusion: in both rules round B changes Tavi more. Only under the second rule does round B receive more *weight*: the ratio rises from 0.1 to 0.4. The opening record (0.3 and 0.3) matches the fixed-α rule, so the player's comment is not supported.

### Non-example

Round C of the same record: ε = −3, ΔS = −0.9. A student writes the ratio as 0.9 ÷ (−3) = −0.3 and concludes *the unfavorable surprise got a negative weight, so the section's criticism was ignored and reversed.*

It looks like careful work because the ratio was computed. It is wrong because the student dropped the sign of ΔS. The signed ratio is −0.9 ÷ −3 = 0.3, the same weight as rounds A and B. A negative ratio would mean the state moved *away* from the feedback, which no positive α can produce.

## Workshop (20 minutes)

### Guided practice

Record G, five Tavi rounds. Fill the ratio column together, with the line: *ratio = ΔS ÷ ε = __ ÷ __ = __.*

| Round | ε_t | ΔS_t | update ratio |
|---|---|---|---|
| 1 | 2 | 0.8 | 0.4 |
| 2 | −1 | −0.4 | 0.4 |
| 3 | 5 | 2.0 | 0.4 |
| 4 | −3 | −1.2 | 0.4 |
| 5 | 0 | 0 | undefined (0 ÷ 0) |

Then ask: (a) Which round changed Tavi most? (Round 3.) (b) Which round received most weight? (None; every defined ratio is 0.4.) (c) What does round 5 tell us about weight? (Nothing: no error, no change, no ratio.) (d) Which rule fits? (A fixed α of 0.4; the surprise-weighted idea is not supported by this record.)

### Independent application

Record I, four Tavi rounds. Compute each ratio; then write two sentences: does surprise appear to add weight in this record, and what is the pattern?

| Round | ε_t | ΔS_t | update ratio |
|---|---|---|---|
| 1 | 1 | 0.15 | 0.15 |
| 2 | −2 | −0.6 | 0.3 |
| 3 | 4 | 2.4 | 0.6 |
| 4 | −5 | −3.75 | 0.75 |

Expected answer: yes, in this record the ratio rises with surprise (|ε| 1, 2, 4, 5 → ratios 0.15, 0.3, 0.6, 0.75); one fixed α cannot produce it. A strong student notices the ratio is exactly 0.15 × |ε_t| in every round. Students should also say this is one invented record; it shows what a pattern consistent with "unexpected feedback carries greater weight" looks like, not that SST is right.

## Discussion (8 minutes)

1. **3.2 names two effects. Which one does record G show for unexpected feedback?**

   *Expected reasoning:* "leads to stronger recalibration" (round 3, the biggest surprise, made the biggest change) but not "carries greater weight" (all ratios 0.4). Under a fixed α the first is automatic.

   *Common wrong answer:* "both, because it changed most."

   *Response:* Ask what the ratio of round 3 is.

2. **Why is the ratio, not the change, the observation that discriminates between the rules?**

   *Expected reasoning:* Both rules predict bigger changes for bigger errors; only the surprise-weighted rule predicts bigger ratios. An observation that both rules predict cannot choose between them.

   *Common wrong answer:* "the ratio is more precise."

   *Response:* Precision is not the point; ask what each rule predicts for the ratio.

3. **Could a record show ratios that rise with surprise for a reason other than surprise?**

   *Expected reasoning:* Yes; if the surprising rounds were also the intense ones, or came from a different person, the ratio would rise for that reason.

   *Common wrong answer:* "no, the ratio proves it."

   *Response:* That is exactly the question for Lessons 14 and 15.

## Exit and Close (4 minutes)

**Exit ticket**
1. Rounds (ε, ΔS) = (2, 1.0) and (−6, −3.0). Compute both ratios. Bigger weight, or only bigger change?
2. Rounds (3, 0.6) and (3, 1.8). Compute both ratios. What does the pair show?

**Answers**
1. 0.5 and 0.5 (−3.0 ÷ −6). Only a bigger change; the same weight.
2. 0.2 and 0.6. Same surprise, different weight: something other than surprise (for example intensity) differs between the rounds.

Close: "Next lesson you write your own rule that gives weight the way 3.2 says, and declare every choice in it."

## Support and extension

**Support.** For sign errors, have students circle the signs of ε_t and ΔS_t before dividing and write "same sign → positive ratio". For the zero round, keep a card on the desk: *ε = 0 → ratio undefined → round says nothing about weight.*

**Extension.** Under the surprise-weighted rule α_t = 0.1·|ε_t|, what is the largest error for which α_t stays at or below 1? (|ε| = 10.) On the 0–10 warmth scale (classroom convention), can that limit ever be exceeded? (No: the largest possible error is 10.) What would happen on a scale from 0 to 20?

## Homework notes

Homework: [Lesson 12 Homework](Homework/Lesson_12_Homework.md), Juno's debate club (invented). 5 points.

- **Task 1 (2 points).** Record A ratios: 0.5 ÷ 2 = 0.25; −1.0 ÷ −4 = 0.25; 1.5 ÷ 6 = 0.25; round 4 undefined (ε = 0). 2 points for all four (including "undefined"); 1 point if the three numeric ratios are right but round 4 is given as 0.
- **Task 2 (1 point).** Supported: in this invented record every defined ratio is 0.25, so a single fixed α of 0.25 reproduces it and surprise added no weight (0.5). Wrong: "Juno's α is 0.25" turns a value that fits one invented record into a fact about a person; and "3.2 is false" overreaches, because the record does not code intensity at all (3.2's intense condition is untested here) and one invented record cannot show a general claim false (0.5). Either reason earns the second half-point.
- **Task 3 (2 points).** Record B ratios 0.2, 0.3, 0.5 (−2.5 ÷ −5); they rise with surprise (|ε| 1, 3, 5), so one fixed α cannot fit; this record is consistent with surprise adding weight (1 point for ratios, 1 for the conclusion, which must not claim that SST is shown to be true).
