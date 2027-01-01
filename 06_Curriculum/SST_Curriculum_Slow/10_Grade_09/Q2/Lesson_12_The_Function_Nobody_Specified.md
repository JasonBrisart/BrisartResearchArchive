# Lesson 12 — The Function Nobody Specified
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How does B.2 get a predicted value from the simulation, and what happens when we must choose the rule ourselves? |
| **By the end** | Students compute F̂_t = f(S_t) and ε_t under two stated rules for f, show that the same record gives different errors under each, explain that B.2 does not say which rule is right, and write the class convention f(S) = S with its label. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.2 Loop Dynamics (step 1, Simulation Prediction; step 2, Error Calculation); B.1 Core Loop Variables |
| **Before** | [Lesson 11 — When Subtraction Is Not Allowed](Lesson_11_When_Subtraction_Is_Not_Allowed.md) |
| **After** | [Lesson 13 — One Update Step](Lesson_13_One_Update_Step.md) |
| **Student material** | [Printout](Printouts/Lesson_12_Printout.md) · [Homework](Homework/Lesson_12_Homework.md) |
| **Materials** | Printout (B.2 step 1 quotation, two-rule table for Pell, Ilse and Nadia, conventions box, exit ticket); a large "Conventions box" poster for the classroom wall, filled in at the end of the lesson and kept up for the rest of the quarter |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In Lessons 9–11 every F̂ was handed to us as a stated expectation. B.2 does not work that way. Its step 1, "Simulation Prediction", is

> F̂_t = f(S_t), "where f is a predictive function mapping the current simulation to expected emotional feedback" (SST Appendix B.2).

So the prediction is *computed from* the simulation by a function f. The manuscript names f and says what it maps from and to, but never says what f is. It gives no formula, no example and no constraint. To compute anything with B.2 we must choose f ourselves, and two readers who choose differently will get different predictions and different errors from the same record.

Two terms are taught today:

- **predictive function f** — The rule in SST Appendix B.2 that turns the current simulation into a predicted feedback value, F̂_t = f(S_t); the manuscript does not say what the rule is.
- **classroom convention** — A number or rule the class chooses for practice that the manuscript does not give; it is labelled every time it is used.

Students have already met conventions (the feedback scale since Lesson 9). Today the term is defined, and the class adopts its second convention: **f(S) = S** (classroom convention, not a manuscript value). That is, the simulation is put on the feedback scale and the predicted feedback is simply its value. It is the simplest choice, not the manuscript's: B.2 would allow any rule that maps a simulation to an expected feedback.

Students also see one rival rule, f(S) = S − 1 ("always expects a little worse than the simulation"), used only to show that the choice matters. Neither rule is SST's.

**The misunderstanding this lesson prevents (M5):** "f(S) = S (and the −3..+3 scale) are SST's own." The class convention looks official because it will be used every lesson; the label is what keeps it honest.

## Opening Problem (7 minutes)

On the board:

> Two students analyse the same Radio Kestrel what-if. Suppose Pell's simulation going into show 9 is S_9 = 1.5 (a what-if starting value for this lesson, not worked out from his shows 7 and 8). The archivist codes show 9 at F_9 = 1.
> Student P writes ε_9 = −0.5. Student Q writes ε_9 = +0.5. Both say they used B.2 correctly.

Ask: "Can both be using B.2 correctly? Where could the difference come from?" (3 minutes in pairs, 4 whole class.)

Likely answers and what to do:
- "One of them subtracted the wrong way." Check: if P did 1 − 1.5 = −0.5, could Q have done 1.5 − 1 = 0.5? Yes, that is one possibility, and Lesson 10 rules it out. Ask: is there another way to get +0.5 with the *right* order? (Yes, if Q's F̂ was 0.5.)
- "They had different predictions." Strong. Ask: where does F̂ come from in B.2? Lead into the quotation.
- "One rounded." No rounding gives a sign change; move on.

## Mini-Lesson (11 minutes)

Script:

> Read B.2 step 1 with me: F-hat at t equals f of S at t, "where f is a predictive function mapping the current simulation to expected emotional feedback". A function is a rule: put a value in, get a value out. B.2 tells us what goes in (the simulation) and what comes out (expected feedback). It does not tell us the rule. Look for it: there is no formula for f anywhere in Appendix B.
>
> So if you want a number, you choose f. Student P chose "the prediction equals the simulation": f(S) = S. Student Q chose "the prediction is one point below the simulation": f(S) = S − 1. Both are rules that map a simulation to an expected feedback. B.2 cannot tell them apart.

### Worked example

Pell, show 9 (what-if start): S_9 = 1.5, F_9 = 1.

| Rule (classroom convention, not a manuscript value) | F̂_9 = f(S_9) | ε_9 = F_9 − F̂_9 |
|---|---|---|
| Rule A: f(S) = S | 1.5 | 1 − 1.5 = −0.5 |
| Rule B: f(S) = S − 1 | 1.5 − 1 = 0.5 | 1 − 0.5 = 0.5 |

Answer: under Rule A the feedback was 0.5 less approving than predicted; under Rule B it was 0.5 more approving. Same record, same subtraction, opposite signs. The difference comes entirely from the choice of f.

### Non-example

A study guide (invented) says: "SST predicts F̂ = S, so Pell's error is −0.5." This looks like a correct use of B.2 but attributes the class's rule to the manuscript. B.2 does not say F̂ = S; it says F̂ = f(S) and leaves f unspecified. The correct sentence is: "Under the classroom convention f(S) = S (not a manuscript value), Pell's error is −0.5."

## Workshop (20 minutes)

### Guided practice

Harrow Point (invented): before her fifth outing in July (outing 5), Ilse's simulation is S_5 = 0.5; the coach codes outing 5 at F_5 = 0.

Fill the two-rule table together (printout headings: *Rule · F̂_5 · ε_5 · In words*):

| Rule | F̂_5 | ε_5 | In words |
|---|---|---|---|
| A: f(S) = S | 0.5 | 0 − 0.5 = −0.5 | 0.5 less approving than predicted |
| B: f(S) = S − 1 | 0.5 − 1 = −0.5 | 0 − (−0.5) = 0.5 | 0.5 more approving than predicted |

Frame on the printout: "Under the classroom convention f(S) = ___, F̂ = ___ and ε = ___. Under f(S) = ___, …. The manuscript does not settle which, because B.2 …"

### Independent application

Saltgate (invented): before her sixth August tour (tour 6), Nadia's simulation is S_6 = −1; the volunteer coordinator codes tour 6 at F_6 = −1.

Tasks: (a) compute F̂_6 and ε_6 under Rule A and Rule B; (b) a volunteer says, "Rule A must be the right one, because it gives ε = 0 and Nadia's prediction was perfect." Write two sentences in reply; (c) write the conventions box line for f exactly as it will appear on every table from now on.

Expected answers: (a) Rule A: F̂_6 = −1, ε_6 = −1 − (−1) = 0. Rule B: F̂_6 = −2, ε_6 = −1 − (−2) = 1. (b) A rule that makes the error zero on one tour is not thereby the right rule; any rule can be adjusted to fit one value. The manuscript does not say what f is, so choosing a rule because it gives a small error builds the conclusion into the assumption. (c) "Predictive function: f(S) = S (classroom convention, not a manuscript value)."

## Discussion (8 minutes)

1. "Why might the author have left f unspecified?"
   *Expected reasoning:* Strong: B.2 is a general schema; the manuscript calls Appendix B "a symbolic representation of the core feedback mechanism" (SST Appendix B), not a fitted model. Leaving f open keeps it general, but it also means B.2 alone predicts no numbers. Both points are needed for a strong answer.
   *Common wrong answer:* "Because it is obvious that F̂ = S."
   *Response:* If it were obvious, Rule B would be impossible; it is not.
2. "Could someone choose a rule after seeing the data, to make all the errors small?"
   *Expected reasoning:* Strong: yes, and that is why the rule must be declared before computing; a rule picked to make errors small says nothing about whether the simulation idea is right.
   *Common wrong answer:* "That would be cheating, so nobody would do it."
   *Response:* The issue is not honesty; it is that results under a rule chosen afterwards cannot count as a test.
3. "From now on we use f(S) = S. What does that mean for S_t?"
   *Expected reasoning:* Strong: S_t is now a number on the feedback scale, and F̂_t = S_t. That is a property of our convention, not a claim that an identity simulation *is* a number from −3 to +3.
   *Common wrong answer:* "So S_t is the predicted feedback."
   *Response:* Under our rule the two have the same value; B.1 still defines them as different things ("Internal identity simulation at time t" and "Predicted emotional feedback at time t").

## Exit and Close (4 minutes)

**Exit ticket**
1. S_t = −1, F_t = 0. Give F̂_t and ε_t under f(S) = S, and under f(S) = S − 1.
2. Where in the manuscript is f defined by a formula?
3. Write the conventions box line for f.

**Answers**
1. f(S) = S: F̂ = −1, ε = 1. f(S) = S − 1: F̂ = −2, ε = 2. 2. Nowhere: B.2 names f and says it maps "the current simulation to expected emotional feedback" but gives no formula. 3. Predictive function: f(S) = S (classroom convention, not a manuscript value).

Close: fill in the classroom Conventions box poster together (feedback scale; f(S) = S). "Next lesson we add the third line, α, and use B.2's step 3 to change the simulation itself." Remind students that the Q2 Quiz (15 minutes) follows this lesson in its own short period and covers Lessons 9–12.

## Support and extension

- **Support:** give students a function machine drawing on the printout (S goes in, F̂ comes out) with two interchangeable "rule cards" (= S; = S − 1). Students physically swap the card and recompute.
- **Support:** students who confuse S and F̂ under Rule A write both columns anyway, even when equal, so the two symbols stay separate.
- **Extension:** propose a third rule, f(S) = 0.5·S ("expects responses half as strong as the simulation"). Compute F̂ and ε for Pell's show 9 (F̂ = 0.75, ε = 0.25) and Nadia's tour 6 (F̂ = −0.5, ε = −0.5). Then describe, without computing, one record in which Rule A and this rule would give the same error. (Any record with S = 0: both give F̂ = 0.)

## Homework notes

Homework: Copperleaf Museum Café (invented); Ansel, the new café host; the café supervisor codes customers' response.

- Task 1 (2 points): Visit 1, S_1 = 1, F_1 = 2: Rule A F̂ = 1, ε = 1; Rule C f(S) = S + 1, F̂ = 2, ε = 0. Visit 2, S_2 = −0.5, F_2 = 0: Rule A F̂ = −0.5, ε = 0.5; Rule C F̂ = 0.5, ε = −0.5. Award 2 for all eight values, 1 for at least five.
- Task 2 (2 points): B.2 says only that f maps "the current simulation to expected emotional feedback" and gives no formula (1); so both rules are allowed and the record cannot decide between them, because each rule produces its own F̂ and hence its own error (1). An answer that says "Rule C is right because it gives ε = 0 at visit 1" earns 0 for the second point.
- Task 3 (1 point): "Predictive function: f(S) = S (classroom convention, not a manuscript value)." The label is required.
