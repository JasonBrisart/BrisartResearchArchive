# Lesson 18 — Pooling Records
**Grade 7** · Persistence Is Not Accuracy · **Quarter 3** · **45 minutes**

| | |
|---|---|
| **Question** | What happens to the row rates when small records are added together? |
| **By the end** | Students build a pooled four-box table by adding matching boxes, compute its row rates, explain why averaging percents gives a wrong answer, and write two sentences comparing the pooled table with the tables it was made from. |
| **Source** | No manuscript section: this lesson is data reasoning with the classroom conventions for the four-box table and row rates (C10, C11, from Lessons 12–13) |
| **Before** | [Lesson 17 — What Would Count Against It?](Lesson_17_What_Would_Count_Against_It.md) |
| **After** | [Lesson 19 — When The Data Disagrees](Lesson_19_When_The_Data_Disagrees.md) |
| **Student material** | [Printout](Printouts/Lesson_18_Printout.md) · [Homework](Homework/Lesson_18_Homework.md) |
| **Materials** | Printout (the averaging note, four set tables A–D, a blank pooled table for each task, sentence frames); calculators allowed; the Quayside envelope stays sealed on the teacher's desk |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Small records are noisy: one card can swing a row rate by many points (Lesson 13 showed this). The natural move is to add records together. Doing that correctly is simple, but it has two traps, and today's lesson exists for both.

**Definition taught today.** A **pooled table** is a four-box table made by adding the matching boxes of several smaller tables.

Trap 1 — averaging percents. If one set's long row is 3 of 4 (75%) and another's is 2 of 6 (33%), the pooled long row is 5 of 10 (50%), not the average of 75% and 33% (54%). Averaging treats a set of 4 cards and a set of 6 as if they counted the same. The rule is: **add the counts box by box, then compute the row rates from the new counts.**

Trap 2 — the pool hides the parts. Sets can point in opposite directions, and their pool can show almost no difference. Today's three sets were kept by three people in three places:

| Set | Long-running: accurate / cards | Short-lived: accurate / cards |
|---|---|---|
| A — Ferry slip (10 cards) | 3 / 4 (75%) | 3 / 6 (50%) |
| B — Market hall (12 cards) | 2 / 6 (33%) | 4 / 6 (67%) |
| C — Tram depot (8 cards) | 2 / 3 (67%) | 2 / 5 (40%) |
| Pooled A + B + C (30 cards) | 7 / 13 (54%) | 9 / 17 (53%) |

In A and C long-running cards were accurate more often; in B short-lived cards were. The pool shows a one-point difference. Both statements are true at once, and an honest report gives both. Which sets are pooled is also a choice: A + B alone points the other way (long 50%, short 58%). The Lesson 17 habit applies — decide what will be pooled before looking, and report every part.

All four sets are invented, every card is prospective, and runs were counted with θ = 5. Nothing about these sets says anything about real people.

Conventions used (each a classroom convention, not a manuscript value):
- **C2 Threshold.** The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ.
- **C10 Cut-off.** Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. Only prospective, judged episodes (accurate or inaccurate) enter the four-box table.
- **C11 Row rates.** Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent.

**The misunderstanding this lesson prevents.** "The pooled number is the real answer and the small sets were just noise" — or its twin, averaging percents to pool.

## Opening Problem (6 minutes)

On the board:

> *A note left on the board says: 'Ferry slip long row 75%, Market hall long row 33%. So the long row for both sets together is (75 + 33) ÷ 2 = 54%.'*

Ask: is 54% the share of all long-running cards in the two sets that were accurate? Give the counts from the table (3 of 4 and 2 of 6). Three minutes in pairs.

- Strong answer: add the cards — 3 + 2 = 5 accurate out of 4 + 6 = 10 long-running cards = 50%, not 54%.
- Some pairs say "54% is close enough". Ask: *what if one set had 100 cards and the other had 2?* The bigger set should count for more; averaging gives them equal say.
- Some pairs average fractions (3/4 + 2/6 = 5/10 by adding tops and bottoms) and get 50% — right answer by the right method; name it: that *is* adding counts.

## Mini-Lesson (10 minutes)

Script: "A pooled table is a four-box table made by adding the matching boxes of several smaller tables. Matching boxes: long-accurate goes with long-accurate, short-inaccurate with short-inaccurate. Then — and only then — we work out row rates from the new counts. We never average percents."

Draw the four-box frame with row totals and the row-rate column.

### Worked example

Pool Set A and Set B.

| | Accurate | Inaccurate | Row total | Row rate |
|---|---|---|---|---|
| Long-running | 3 + 2 = 5 | 1 + 4 = 5 | 10 | 5/10 = 50% |
| Short-lived | 3 + 4 = 7 | 3 + 2 = 5 | 12 | 7/12 = 58% |

Check: 10 + 12 = 22 cards = 10 (A) + 12 (B). ✓

Compare with the parts: in Set A long-running cards were accurate more often (75% against 50%); in Set B short-lived cards were (33% against 67%). In the pool, short-lived cards were accurate more often by 8 points (58% against 50%). The pool follows B here because B's long row has more cards and a lower rate.

### Non-example

A pupil pools A, B and C by averaging each row's percents: long (75 + 33 + 67) ÷ 3 = 58%; short (50 + 67 + 40) ÷ 3 = 52%. That gives a 6-point gap in favour of long-running cards. The true pooled table (add counts: long 7 of 13 = 54%, short 9 of 17 = 53%) shows a 1-point gap. Averaging gave Set C's 3 long cards the same weight as Set B's 6, and it made the gap look six times bigger than it is.

## Workshop (18 minutes)

### Guided practice

Partly completed on the printout: add Set C to the A + B pool.

| | Accurate | Inaccurate | Row total | Row rate |
|---|---|---|---|---|
| Long-running | 5 + 2 = ___ | 5 + 1 = ___ | ___ | ___ |
| Short-lived | 7 + ___ = ___ | 5 + ___ = ___ | ___ | ___ |

Answers: long 7 accurate, 6 inaccurate, 13 cards, 7/13 = 54%; short 9 accurate, 8 inaccurate, 17 cards, 9/17 = 53%. Check: 13 + 17 = 30 = 10 + 12 + 8.

Sentence frames for the comparison:
- *In Sets ______ long-running cards were accurate more often; in Set ______ short-lived cards were.*
- *In the pool of all three, the row rates differ by ______ points, so the pool ______.*

Expected: In Sets A and C long-running cards were accurate more often; in Set B short-lived cards were. In the pool the rates differ by 1 point, so the pool hides that the sets disagree. Also notice: A + B pointed one way (short higher), A + B + C points the other (long higher by 1 point).

### Independent application

A fourth invented set, kept at Fernmouth Lock:

| Set | Long-running: accurate / cards | Short-lived: accurate / cards |
|---|---|---|
| D — Lock gates (8 cards) | 3 / 3 | 1 / 5 |

1. Give Set D's row rates.
2. Pool Set B and Set D. Give the pooled table and its row rates.
3. Write two sentences comparing the pool with B and D.

Expected answers:
1. Long 3/3 = 100%; short 1/5 = 20%.
2. Long: 2 + 3 = 5 accurate, 4 + 0 = 4 inaccurate, 9 cards, 5/9 = 56%. Short: 4 + 1 = 5 accurate, 2 + 4 = 6 inaccurate, 11 cards, 5/11 = 45%. Check: 9 + 11 = 20 = 12 + 8.
3. Set B had short-lived cards accurate more often (67% against 33%); Set D had long-running cards accurate more often (100% against 20%). The pool shows long-running cards accurate more often by 11 points, which hides that the two sets point in opposite directions; a report should give B and D as well as the pool.

## Discussion (7 minutes)

**Prompt 1.** The pool of A, B and C shows 54% against 53%. Does that mean run and accuracy had nothing to do with each other in these three sets?

*Expected reasoning:* No. Inside each set the rows differ by 17 to 34 points, in opposite directions. The pool's near-equal rates come from adding sets that disagree, not from each set being even. The pool describes the 30 cards together; it does not describe any one set.
*Common wrong answer:* "Yes — the pool is the real answer; the small sets were just noise."
*Response:* Ask the class to read Set B's row rates aloud, then Set A's. Ask: *is it true that in Set B short-lived cards were accurate more often?* (Yes.) *Is it still true after we pool?* (Yes — pooling does not change what happened in B.) Both statements go in a report.

**Prompt 2.** Pooling A and B gave "short-lived accurate more often"; adding C gave "long-running accurate more often". What stops someone choosing the pool that suits their claim?

*Expected reasoning:* Deciding before looking which sets will be pooled (the Lesson 17 habit), and reporting every set alongside the pool, so a reader can see each part.
*Common wrong answer:* "Always pool everything, then you can't cheat."
*Response:* Agree that pooling everything you said you would pool is fair — then ask whether "everything" was decided before or after looking. If a set was left out after the table was seen, the pool is no longer a fair test. The safeguard is the advance decision plus reporting the parts.

**Prompt 3.** Why is adding counts right and averaging percents wrong when the sets are different sizes?

*Expected reasoning:* A row rate is "accurate in the row ÷ episodes in the row". The pooled row has all the episodes from every set, so its rate must come from the pooled counts. Averaging gives each set the same say however many cards it has.
*Common wrong answer:* "They give nearly the same answer, so it doesn't matter."
*Response:* Use the non-example: averaging made a 1-point gap look like 6 points. Then ask what would happen with a 100-card set and a 2-card set.

## Exit and Close (4 minutes)

**Exit ticket**. Two invented sheets:

| Sheet | Long-running: accurate / cards | Short-lived: accurate / cards |
|---|---|---|
| Sheet 1 | 1 / 2 | 2 / 3 |
| Sheet 2 | 3 / 4 | 0 / 2 |

1. Give the pooled table's counts and row rates.
2. Which sheet points the same way as the pool?

**Answers**.
1. Long 4 accurate of 6 = 67%; short 2 accurate of 5 = 40%.
2. Sheet 2 (long 75% against short 0%). Sheet 1 points the other way (long 50% against short 67%).

Close: "A pool can hide a disagreement; a report shows the parts. Next lesson we open the Quayside envelope. Whatever it shows, we report all of it."

## Support and extension

**Support.** Give students the blank four-box frame with a "+" printed in each box and a check line under it: *row totals add to ______ = cards in all the sets.* Have them circle the matching box in each source table with the same colour before adding.

**Extension.** Call a set's *gap* its long row rate minus its short row rate (A +25, B −34, C +27, D +80 points). Pool every pair of sets from A–D (six pools) and find each pooled gap. Does every pooled gap lie between the gaps of the two sets it came from? Then answer: do six examples show that this must happen for *any* two sets? (Answers: A + B −8; A + C +26; A + D +50; B + C −11 (long 4/9 = 44%, short 6/11 = 55%); B + D +11; C + D +53 (long 5/6 = 83%, short 3/10 = 30%). All six lie between their parts. Six examples cannot show it must always happen; a strong answer says only "in these six pools it did", and the most careful students may find, by building their own small sets, that a pool can point the opposite way from both of its parts.)

## Homework notes

Homework 18 uses two invented library sets (5 points).

| Set | Long-running: accurate / cards | Short-lived: accurate / cards |
|---|---|---|
| Reading Room set (Bertram Shaw) | 2 / 5 | 3 / 4 |
| Van Round set (Dov Brenner) | 1 / 1 | 3 / 9 |

- **Task 1 (2 points).** Row rates: Reading Room long 2/5 = 40%, short 3/4 = 75% (1 point); Van Round long 1/1 = 100%, short 3/9 = 33% (1 point).
- **Task 2 (2 points).** Pooled long 3 accurate of 6 = 50%; pooled short 6 accurate of 13 = 46% (1 point counts, 1 point rates; carry an earlier slip forward).
- **Task 3 (1 point).** A sentence that says the Reading Room set had short-lived cards accurate more often, the Van Round set had long-running cards accurate more often, and the pool (50% against 46%) hides this disagreement. An answer that averages percents (for example (40 + 100) ÷ 2 = 70%) loses the Task 2 rate point but can still earn Task 3.
