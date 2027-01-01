# Lesson 10 — Computing Prediction Error
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | How is ε_t computed, and what does its sign mean on our scale? |
| **By the end** | Students compute ε_t = F_t − F̂_t for every row of a record, say in words what a positive, negative or zero error means on the declared scale, and show that the sign depends on the coding direction rather than on anything that happened. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables; B.2 Loop Dynamics (step 2, Error Calculation); SST Appendix A (Affective Prediction Error) |
| **Before** | [Lesson 9 — Reading the Symbols](Lesson_09_Reading_The_Symbols.md) |
| **After** | [Lesson 11 — When Subtraction Is Not Allowed](Lesson_11_When_Subtraction_Is_Not_Allowed.md) |
| **Student material** | [Printout](Printouts/Lesson_10_Printout.md) · [Homework](Homework/Lesson_10_Homework.md) |
| **Materials** | Printout (feedback scale card, Pell shows 1–6 table, Ilse outings 1–4 table, Nadia tours 1–5 table, recoded Pell table, exit ticket); a number line from −3 to +3 drawn on the board |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Appendix B.1 gives one rule completely: the affective prediction error at time t is "computed as" ε_t = F_t − F̂_t, and B.2 repeats it as step 2, "Error Calculation", adding: "The system detects emotional mismatch between expected and actual feedback" (SST Appendix B.2). In Quarter 1 (Lesson 4) students decided *whether* a story moment showed a mismatch; now they compute *how large* and *in which direction*.

Two terms are taught today:

- **ε_t (prediction error)** — ε_t = F_t − F̂_t: observed feedback minus predicted feedback at step t; on our scale it is positive when the feedback was more approving than predicted.
- **feedback scale** — The classroom convention for coding feedback as a whole number from −3 (strongly disapproving) to +3 (strongly approving).

The order matters: observed minus predicted, never the reverse. The manuscript fixes that order in B.1; it does not fix the scale. The −3 to +3 scale, its direction (+ = approving) and the coder's judgements are all ours. So the *sign* of ε_t has meaning only through our coding: a positive error means "more approving than predicted" because we decided that +3 is approving. Flip the coding and every sign flips while nothing in the story changes.

The manuscript's prose word for the same idea is in Appendix A: affective prediction error is "The discrepancy between predicted and observed emotional responses during social interaction" (SST Appendix A). B.1 turns "discrepancy" into a signed subtraction.

**The misunderstanding this lesson prevents (M4):** "a positive ε is good and a negative ε is bad for the person". ε only says which way and how far the coded feedback lay from the stated expectation. It says nothing about whether the show went well for Pell, and nothing about how he felt.

## Opening Problem (7 minutes)

On the board:

> Before show 1, Pell expected the callers at +2. The archivist coded them at 0.
> Before show 4, Pell expected +1. The archivist coded them at +2.

Ask: "In which show was Pell further off? In which direction was he off each time?" Students answer on the printout (3 minutes); discuss (4 minutes).

Likely answers and what to do:
- "Show 1, by 2; show 4, by 1." Correct sizes. Ask for direction: show 1 the callers were *less* approving than he expected; show 4 *more* approving.
- "Show 1 was −2, show 4 was +1." Ask how they got the sign; if they did "observed minus expected", say that is exactly the manuscript's order.
- "Show 1 was +2" (expected minus observed). Do not correct yet; the Mini-Lesson will settle the order from B.1.
- "Show 4 was better for Pell." Hold this: Discussion 3 comes back to it.

## Mini-Lesson (11 minutes)

Script:

> B.1 says ε_t is computed as F_t minus F̂_t. The sampled feedback comes first, the prediction is subtracted. Read it as "what came in minus what was expected". On our scale, positive means the feedback was more approving than predicted, negative means less approving, zero means it matched the prediction exactly.
>
> Use the number line. Put a dot at the prediction, an arrow to the observed value. The arrow's length is the size of the error; its direction is the sign. Right is positive because we put +3 on the right.

Then put the convention on the board in a box: *Feedback scale: −3 strongly disapproving … 0 neutral … +3 strongly approving (classroom convention, not a manuscript value).*

### Worked example

Radio Kestrel (invented), Pell's Saturday request show, shows 1–6. F̂ is Pell's stated expectation before each show; F is the station archivist's code.

| t (show) | F̂_t | F_t | ε_t = F_t − F̂_t | In words |
|---|---|---|---|---|
| 1 | 2 | 0 | 0 − 2 = −2 | 2 points less approving than predicted |
| 2 | 2 | 1 | 1 − 2 = −1 | 1 point less approving |
| 3 | 1 | 1 | 1 − 1 = 0 | matched |
| 4 | 1 | 2 | 2 − 1 = 1 | 1 point more approving |
| 5 | 0 | 0 | 0 − 0 = 0 | matched |
| 6 | 1 | −1 | −1 − 1 = −2 | 2 points less approving |

Answer: ε = −2, −1, 0, 1, 0, −2. Point out show 6: subtracting a positive from a negative, −1 − 1 = −2, the step students most often get wrong. If a student remembers the Q1 Project story *Pell's second show*, where two callers thanked Pell for playing requests early, point out that the story matched his expectation on that one point; the archivist's code covers every caller across the whole of show 2, and it came out one point below his stated +2.

### Non-example

The station manager (invented) asks the archivist to recode the same six shows with the scale reversed: +3 now means strongly disapproving. Every code changes sign, and so does every stated expectation if it is written on the new scale:

| t (show) | F̂_t (reversed) | F_t (reversed) | ε_t |
|---|---|---|---|
| 1 | −2 | 0 | 2 |
| 2 | −2 | −1 | 1 |
| 3 | −1 | −1 | 0 |
| 4 | −1 | −2 | −1 |
| 5 | 0 | 0 | 0 |
| 6 | −1 | 1 | 2 |

Every nonzero error flips sign; the sizes stay the same. Nothing about the six shows changed. So "show 1 had a positive error" is not a fact about show 1; it is a fact about show 1 *under a coding*. This is why every record must state its scale and direction.

## Workshop (20 minutes)

### Guided practice

Harrow Point Rowing Club (invented): Ilse's stated expectation before each of her May outings 1–4 (the same month as the Lesson 9 record), and the club coach's code for the crew's response.

| t (outing) | F̂_t | F_t | ε_t = F_t − F̂_t | In words: more or less approving than predicted, and by how much |
|---|---|---|---|---|
| 1 | 1 | 1 | | |
| 2 | 0 | −1 | | |
| 3 | 2 | 0 | | |
| 4 | 1 | 3 | | |

Support written on the printout: "Write F_t first, then subtract F̂_t." and the frame "At outing ___ the crew's coded response was ___ point(s) [more / less] approving than Ilse predicted."

Do outing 1 together (0: matched), outing 2 in pairs, outings 3–4 alone, then check.

Expected: ε = 0, −1, −2, 2. Outing 2: 1 point less approving than predicted. Outing 3: 2 points less approving. Outing 4: 2 points more approving.

### Independent application

Saltgate Lighthouse Museum (invented): Nadia's stated expectation before each of her June tours 1–5; the museum's volunteer coordinator codes the visitors' response.

| t (tour) | F̂_t | F_t |
|---|---|---|
| 1 | −1 | 1 |
| 2 | 0 | 0 |
| 3 | 1 | 0 |
| 4 | 1 | 2 |
| 5 | 2 | 2 |

Tasks: (a) compute ε for each tour; (b) at which tour was the visitors' response furthest from Nadia's prediction, and in which direction? (c) A volunteer writes: "Tour 1 had ε = 2, so tour 1 was Nadia's best tour." Write one sentence saying what ε = 2 does and does not tell us.

Expected answers: (a) ε = 2, 0, −1, 1, 0. (b) Tour 1: 2 points more approving than she predicted. (c) ε = 2 says the coded response was 2 points more approving than Nadia's stated expectation on this scale; it does not say the tour was good, or best, or how Nadia felt: a tour coded +3 that she expected at +3 would have ε = 0.

## Discussion (8 minutes)

1. "Why does B.1 write F_t − F̂_t and not F̂_t − F_t? Would the reverse be wrong?"
   *Expected reasoning:* Strong: either order measures the same distance; B.1 chooses observed minus predicted, and since everyone must use one order to compare results, we follow the manuscript's. With the reverse order every sign would flip, exactly as in the recoding non-example.
   *Common wrong answer:* "The reverse is mathematically wrong."
   *Response:* It is not wrong arithmetic, it is a different definition; the problem is mixing the two in one record.
2. "Two shows have ε = 0 (shows 3 and 5). Were they the same kind of show?"
   *Expected reasoning:* Strong: no; at show 3 the callers were coded +1 and at show 5 they were coded 0. ε = 0 only says each matched its prediction.
   *Common wrong answer:* "Both were neutral."
   *Response:* Put both on the number line; the dots are in different places.
3. "Show 4 had a positive error. Was it a better show for Pell?"
   *Expected reasoning:* Strong: the record cannot say. ε = 1 means the coded response was 1 point more approving than predicted. "Better for Pell" is a claim about Pell's experience that this record does not contain; and with the reversed coding the same show has ε = −1.
   *Common wrong answer:* "Yes, positive means good."
   *Response:* Show the reversed table again and ask whether show 4 became worse when the manager changed the scale.

## Exit and Close (4 minutes)

**Exit ticket**
1. F̂_t = −1, F_t = 2. Compute ε_t.
2. F̂_t = 3, F_t = 1. Compute ε_t and say what it means on our scale.
3. True or false: if the scale were reversed, the error in item 2 would become +2.

**Answers**
1. ε_t = 2 − (−1) = 3. 2. ε_t = 1 − 3 = −2: the coded feedback was 2 points less approving than predicted. 3. True: F̂ becomes −3, F becomes −1, ε = −1 − (−3) = 2.

Close: "Today every record was clean: same scale, same direction, no gaps. Next lesson the records are faulty, and the first thing to decide is whether you may subtract at all."

## Support and extension

- **Support:** students who lose the sign with negatives use the number line: dot at F̂, arrow to F, count steps, sign from the arrow's direction. The printout's scale card has the number line printed.
- **Support:** for students who reverse the order, write "came in − expected" above the ε column in their table.
- **Extension:** In the Pell table, add up the six errors (−2 −1 + 0 + 1 + 0 − 2 = −4) and add up their sizes (2 + 1 + 0 + 1 + 0 + 2 = 6). Ask: which total would tell the station manager more about how far off Pell's expectations were, and why could the first total be 0 even if every show were off? (Positive and negative errors cancel in the signed total; the total of sizes cannot cancel.)

## Homework notes

Homework: Kettle Row Farmers' Market (invented); Osei, the new stall-row announcer; the market steward codes shoppers' response.

| t | F̂_t | F_t | ε_t |
|---|---|---|---|
| 1 | 1 | 1 | 0 |
| 2 | 0 | 2 | 2 |
| 3 | 2 | 0 | −2 |
| 4 | −1 | −2 | −1 |

- Task 1 (2 points): the four errors. 2 for all four, 1 for three; a sign slip at market day 4 (−2 − (−1) = −1) is the common error.
- Task 2 (1 point): market day 2: 2 points more approving than Osei predicted. Both the day and "by 2" are needed.
- Task 3 (2 points): with +3 = disapproving, F̂_2 = 0 and F_2 = −2, so ε_2 = −2 (1); the sign changed because the coding direction changed, not because anything at the market changed (1).
