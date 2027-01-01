# Lesson 6 — The Unstated Prediction Function
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Does the same state always produce the same error? |
| **By the end** | Students compute the error and update from one state and one feedback under two or three declared prediction functions, show that the error (and even whether a round "confirms") depends on the choice, and write a one-line declaration of f for a record. |
| **Source** | SST Appendix B.2 Loop Dynamics (step 1, Simulation Prediction); SST Appendix B.1 Core Loop Variables |
| **Before** | [Lesson 5 — Small Alpha, Large Alpha](Lesson_05_Small_Alpha_Large_Alpha.md) |
| **After** | [Lesson 7 — Missing Feedback Is Not Zero](Lesson_07_Missing_Feedback_Is_Not_Zero.md) |
| **Student material** | [Printout](Printouts/Lesson_06_Printout.md) · [Homework](Homework/Lesson_06_Homework.md) |
| **Materials** | Printout (two worked answers for Bram, three-rule comparison table, two-round table under f(S) = S − 1, declaration frame, exit ticket); board with three columns headed f(S) = S, f(S) = S − 1, f(S) = 0.5·S + 2.5 |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Step 1 of SST Appendix B.2 is F̂_t = f(S_t), "where f is a predictive function mapping the current simulation to expected emotional feedback". That is all the manuscript says about f. It does not say what f is, whether it is the same for everyone, or whether S and F̂ are on the same scale. Since Lesson 3 we have used C3, f(S) = S (classroom convention, not a manuscript value), because it is the simplest choice. Today students see that it is a choice.

Definition:
- **predictive function (f)**: the rule that turns the state S_t into predicted feedback F̂_t; B.2 names it but does not specify it.

Two other rules, both invented for the classroom:
- f(S) = S − 1: the simulation always expects a little less warmth than its state.
- f(S) = 0.5·S + 2.5: the prediction is pulled halfway toward the neutral midpoint 5.

Under different f, the same S_t and F_t give different F̂_t, different ε_t, different ΔS_t. A round can even count as a perfect match under one f (ε = 0) and as a mismatch under another. And over many rounds, what the number S "means" changes: under f(S) = S − 1, a state of 9 is the state that predicts 8.

The misunderstanding this lesson prevents: **that the error is a fact about the record alone.** The error is computed from the record and a declared f; change f and the error changes, with the record untouched. Any report of ε must state f.

## Opening Problem (7 minutes)

Printout: two answers to the same question, both by invented students, both with correct arithmetic.

> *Bram, on an invented school canoe club, has state 5. The club's response is warmth 6. α = 0.5.*
> Answer A: F̂ = 5, ε = 1, ΔS = 0.5, new state 5.5.
> Answer B: F̂ = 4, ε = 2, ΔS = 1.0, new state 6.

Task (3 minutes, pairs): Both did the arithmetic correctly. How can they disagree? What did B assume?

Likely answers:
- *B made a mistake.* Ask them to find it. There is none in the arithmetic; B's prediction differs.
- *B thinks Bram is pessimistic.* Close: B used a different f, f(S) = S − 1. Whether that describes anyone is not the point; it is a different rule.
- *Can't both be right.* Ask: right according to what? Look for f in B.2.

## Mini-Lesson (11 minutes)

Script:

"Read B.2 step 1 with me." Read the quotation. "It names f. It tells us what f does: maps the simulation to expected feedback. It never tells us what f is. Every number we have computed since Lesson 3 depended on our choice, f(S) = S."

"So the honest way to report an error is: under f equal to this, the error is that."

### Worked example

Bram: S = 5, F = 6, α = 0.5.

| | f(S) = S (C3) | f(S) = S − 1 |
|---|---|---|
| F̂ | 5 | 4 |
| ε = F − F̂ | 1 | 2 |
| ΔS = 0.5·ε | 0.5 | 1.0 |
| New state | 5.5 | 6 |

Stated answer: same state, same feedback, same α; error 1 versus 2, update 0.5 versus 1.0. The choice of f doubled the update.

### Non-example

*Under f(S) = S − 1 Bram's error was 2, so Bram was more surprised than under f(S) = S.*

Why it is wrong: Bram did not change; the rule did. The error measures a mismatch between the record and the model's prediction, so "more surprised" here describes our model choice, not Bram. A claim about Bram would need a reason to prefer one f, and B.2 supplies none.

## Workshop (20 minutes)

### Guided practice

Together, 8 minutes. *Tavi: state 6, the section's response is warmth 6, α = 0.5.* Fill the three-rule table on the printout.

| | f(S) = S | f(S) = S − 1 | f(S) = 0.5·S + 2.5 |
|---|---|---|---|
| F̂ | 6 | 5 | 5.5 |
| ε | 0 | 1 | 0.5 |
| ΔS | 0 | 0.5 | 0.25 |
| New state | 6 | 6.5 | 6.25 |
| Does the round "match"? | Yes (ε = 0) | No | No |

Support starter: "Under ___ the round is a perfect match; under ___ the same round produces an error of ___." Draw out the point: whether feedback "confirmed" the simulation depends on f.

### Independent application

Alone, 10 minutes. *Tavi, under f(S) = S − 1, starts at state 8; the section gives warmth 8 at two rehearsals in a row; α = 0.5.* (a) Complete two rounds. (b) Toward which number is the state heading, and toward which number is the prediction heading? (c) Under this f, what does "S = 9" mean?

**Expected:**

| Round | S_t | F̂_t = S_t − 1 | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|
| 1 | 8 | 7 | 1 | 0.5 | 8.5 |
| 2 | 8.5 | 7.5 | 0.5 | 0.25 | 8.75 |

(b) The prediction heads toward 8 (the feedback); the state heads toward 9. (c) Under f(S) = S − 1, S = 9 is the state that predicts warmth 8. The number S has no meaning on its own; its meaning comes from f. (Two further rounds give S = 8.875, 8.9375 for students who continue.)

## Discussion (8 minutes)

1. *Which f is right according to SST?*

   *Expected reasoning:* B.2 does not say; it names f and describes its job only. Any f is a modelling choice to be declared.

   *Common wrong answer:* "f(S) = S, because we have been using it."

   *Response:* We used it because it is simple; ask for the line in B.2 that states it (there is none).

2. *If f changes the error, could someone choose f after seeing a record to make the model look good?*

   *Expected reasoning:* Yes; that is why f must be declared before the record is analysed, and why a fit obtained by tuning f after the fact shows little.

   *Common wrong answer:* "No, the error is in the data."

   *Response:* The guided practice shows one record with errors 0, 0.5 and 1.

3. *In Lesson 1 we kept S and F̂ apart. C3 collapsed them. What did we gain and what did we hide?*

   *Expected reasoning:* Gained simple arithmetic and a state readable on the warmth scale; hid that S is a simulation and F̂ a prediction, so the meaning of S depends on f.

   *Common wrong answer:* "Nothing, they are the same."

   *Response:* The independent case shows S heading to 9 while F̂ heads to 8.

## Exit and Close (4 minutes)

**Exit ticket**
1. S = 3, F = 5. Under f(S) = S + 1, give F̂ and ε. Under f(S) = S, give ε.
2. Which of these two errors does SST Appendix B.2 say is correct?

**Answers**
1. f(S) = S + 1: F̂ = 4, ε = 1. f(S) = S: ε = 2.
2. Neither; B.2 does not specify f, so each error is correct only relative to its declared f.

Closing sentence: "f was one thing B.2 leaves open. Next lesson we meet another: a rehearsal where nothing was recorded at all."

## Support and extension

**Support.** Give students the declaration frame from the printout and have them complete it before any calculation: "In this record, f(S) = ___, chosen because ___. SST Appendix B.2 does not specify f." For students who confuse F̂ and S, colour the F̂ row on the table differently and always compute it as its own line.

**Extension.** Under f(S) = 0.5·S + 2.5 with constant feedback F, find the state at which the error is zero, and show the state heads there. Expected: 0.5·S + 2.5 = F gives S = 2F − 5; for F = 8, S = 11, which is off the 0–10 scale. Ask what that says about combining an f like this with a bounded scale, and whether B.2 would notice.

## Homework notes

[Homework 6](Homework/Lesson_06_Homework.md) uses Juno at the invented debate club. 5 points.

- **Task 1 (2 points).** S = 7, F = 5, α = 0.5. Under f(S) = S: F̂ 7, ε −2, ΔS −1, new state 6 (1). Under f(S) = S − 2: F̂ 5, ε 0, ΔS 0, new state 7 (1). Half credit per column with one slip.
- **Task 2 (1 point).** Under f(S) = S − 2 the round is a perfect match and nothing changes; under f(S) = S it is a mismatch of −2 and the state drops by 1. Full point for stating that whether the round "confirms" depends on f.
- **Task 3 (2 points).** Declaration for a supplied record: names a specific f (0.5), gives a reason that is about the model, not about Juno's personality (0.5), states that B.2 does not specify f (0.5), and states that the errors reported are relative to this f (0.5).
