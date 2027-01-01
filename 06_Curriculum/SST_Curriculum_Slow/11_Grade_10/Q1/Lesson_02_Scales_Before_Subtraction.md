# Lesson 2 — Scales Before Subtraction
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | When can a predicted and an observed score be subtracted? |
| **By the end** | Students check whether a prediction and an observation share units, range and direction; convert a 1–5 star rating to the 0–10 warmth scale with a declared rule; convert a reverse-coded score; and compute ε_t only after both sides are compatible. |
| **Source** | SST Appendix B.1 Core Loop Variables; SST Appendix B.2 Loop Dynamics (step 2, Error Calculation) |
| **Before** | [Lesson 1 — Reading the Update Symbols](Lesson_01_Reading_The_Update_Symbols.md) |
| **After** | [Lesson 3 — One Step with Alpha](Lesson_03_One_Step_With_Alpha.md) |
| **Student material** | [Printout](Printouts/Lesson_02_Printout.md) · [Homework](Homework/Lesson_02_Homework.md) |
| **Materials** | Printout (opening numbers, star-to-warmth conversion table, Hollis and Tavi cases, coldness record, exit ticket); a number line 0–10 drawn on the board with a 1–5 star line drawn beneath it, both ends aligned |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

B.1 defines the error as ε_t = F_t − F̂_t, and B.2 describes the step in words: "The system detects emotional mismatch between expected and actual feedback." Neither section says what scale F_t and F̂_t are on. Subtraction is only meaningful when both numbers measure the same thing in the same units over the same range in the same direction. If they do not, the difference is a number with no meaning, and every later step (update, iteration, weight) inherits the error.

Definitions:
- **compatible scales**: two quantities are on compatible scales when they use the same units, range and direction, so subtracting them is meaningful.
- **reverse-coded scale**: a scale on which a higher number means less of the quantity of interest (for example a "coldness" scale used for warmth).

The definition extends the one students met in Grade 9 (the same thing, in the same units, in the same direction) by naming range: a 1–5 star rating and a 0–10 warmth score can both measure warmth, in the same direction, and still not be subtractable until one is rescaled onto the other's range.

Conventions used this lesson (classroom conventions, not manuscript values):
- **C1.** Warmth 0–10 for F_t and F̂_t; 0 = coldest, 10 = warmest; 5 is the neutral midpoint.
- **C2.** A 1–5 star rating becomes 0–10 warmth by (stars − 1) × 2.5. This maps 1 star to 0 and 5 stars to 10 and keeps equal steps equal (each star is 2.5 warmth points).

| Stars | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| Warmth (C2) | 0 | 2.5 | 5 | 7.5 | 10 |

A reverse-coded 0–10 coldness score converts to warmth by warmth = 10 − coldness, provided the case declares that the coldness scale is the warmth scale run backwards. That proviso is part of the case, not a fact about feedback.

C2 is a choice. Another rule (stars × 2, which maps 1 star to 2 and 5 stars to 10) gives a different error from the same record. Students should see that the error they compute depends on the conversion they declare; that is why the conversion has to be written down.

The misunderstanding this lesson prevents: **subtracting numbers because they are numbers.** "4 stars" and "warmth 6" look subtractable; they are not, until one is converted.

## Opening Problem (7 minutes)

On the board, with no units: *Hollis predicted 4. The club gave 6. What is the error?*

Students answer in 30 seconds. Most write +2. Then reveal the record (printout): Hollis, an invented member of a public-speaking society, predicted the club would rate her speech 4 stars out of 5; the club's response was logged by the club secretary as warmth 6 on the 0–10 scale.

Ask: "Is the club's response above or below Hollis's prediction?" Give 2 minutes in pairs. Likely answers:
- *Above, because 6 > 4.* Ask where 4 stars sits on the 0–10 line on the board. Students see it sits near the top.
- *Below, because 4 out of 5 is 80% and 6 out of 10 is 60%.* Strong instinct; the percentage route is a conversion, and it gives a different number from C2 (Mini-Lesson).
- *Can't tell.* The best first answer. Ask what they would need to know.

Close: "The +2 was a number. Whether it meant anything depended on something we had not checked."

## Mini-Lesson (11 minutes)

Script:

"B.1 gives us ε_t = F_t − F̂_t. It never says what scale F is on. So before any subtraction we ask three questions: same units? same range? same direction?" Write them on the board as a checklist.

"Stars and warmth points: different units, different ranges (1–5, 0–10), same direction (higher is warmer). Two failures. We fix them by converting one side with a rule we declare." Introduce C2 and the conversion table, aligned on the board's two number lines.

"Notice what C2 does. It sends 1 star to 0 and 5 stars to 10. A rule like 'double the stars' sends 1 star to 2: then no star rating can ever mean the coldest response. Neither rule is in SST. We use C2, and we say so."

### Worked example

Hollis's record. Predicted: 4 stars. Observed: warmth 6.

1. Check: units differ (stars, warmth points); ranges differ (1–5, 0–10); direction same. Not compatible.
2. Convert the prediction with C2 (classroom convention): (4 − 1) × 2.5 = 7.5. So F̂ = 7.5.
3. Now both are warmth 0–10. ε = F − F̂ = 6 − 7.5 = −1.5.

Stated answer: ε = −1.5. The club's response came in 1.5 warmth points below Hollis's prediction.

### Non-example

*ε = 6 − 4 = +2, so the club was warmer than Hollis expected.*

Why it is wrong: 4 is a star rating and 6 is a warmth score; the subtraction mixes units. It gets the size wrong (2 instead of 1.5) and, worse, the sign wrong: the response was below the prediction, not above it. A wrong sign reverses the direction of every later update.

If a student used percentages (80% versus 60%, error −20 points on a 0–100 scale), acknowledge it as a declared conversion that also makes the scales compatible and also gets the sign right; it differs in size because the scale differs. On this course we use C2 so that everyone's numbers can be checked against each other.

## Workshop (20 minutes)

### Guided practice

Tavi (printout), together, 7 minutes. *Before a sectional later in the term, Tavi predicted the section's response would be 2 stars out of 5. The orchestra manager logged the section's response as warmth 4 (0–10).*

Table on the printout, filled together:

| Question | Answer |
|---|---|
| Same units? | No (stars versus warmth points) |
| Same range? | No (1–5 versus 0–10) |
| Same direction? | Yes (higher is warmer on both) |
| Conversion declared | C2 (classroom convention): (2 − 1) × 2.5 = 2.5 |
| ε = F − F̂ | 4 − 2.5 = +1.5 |
| Above or below the prediction? | Above |

Point out that the naive subtraction (4 − 2 = +2) happens to have the right sign here but the wrong size. A right sign does not make the method right.

### Independent application

Tavi, coldness record (printout), alone, 10 minutes. *For another sectional that term, Tavi predicted warmth 6 (0–10). The orchestra manager, using a different form, logged the section's response on a 0–10 coldness scale: coldness 2. The form states that the coldness scale is the warmth scale run backwards (coldness 0 = warmth 10).*

Students complete the same check table and compute ε.

**Expected:** units: warmth versus coldness points, the same size of step but measuring opposite things; range same (0–10); direction opposite. Convert: warmth = 10 − 2 = 8. ε = 8 − 6 = +2: above the prediction. The naive subtraction 2 − 6 = −4 gets the sign wrong (it says the response was colder than predicted when it was warmer).

Extra for early finishers: what would ε be if the form had not stated that the scales mirror each other? (Cannot be computed; the conversion would be a guess. Acceptable answer: "unknown until the relation between the scales is declared.")

## Discussion (8 minutes)

1. *Under C2, Hollis's 4 stars became 7.5. Under 'stars × 2' it would be 8. Which error is right?*

   *Expected reasoning:* Neither is right in the manuscript's terms, because SST gives no scale or conversion; each is right relative to its declared rule (−1.5 under C2, −2 under stars × 2), and the sign agrees.

   *Common wrong answer:* "C2, because the teacher gave it."

   *Response:* We use C2 so that everyone's work can be compared, not because SST says so; any report must state the rule.

2. *A reverse-coded scale flipped the sign in the independent case. Why is a sign error worse than a size error for the update rule?*

   *Expected reasoning:* The update adds a fraction of the error to the state (Lesson 3), so a wrong sign moves the simulation in the wrong direction, away from the feedback, while a size error only moves it too far or not far enough in the right direction.

   *Common wrong answer:* "Both are equally bad because both are wrong."

   *Response:* Ask what happens to S if the error has the wrong sign every round (it moves away from the feedback every round).

3. *SST's B.2 step says the system 'detects emotional mismatch between expected and actual feedback'. Does our conversion tell us how a person would compare stars with warmth?*

   *Expected reasoning:* No; C2 is how we make our classroom record computable. It says nothing about how anyone compares expectations.

   *Common wrong answer:* "Yes, people convert like this in their heads."

   *Response:* That is a claim about minds; our conversion was chosen for arithmetic.

## Exit and Close (4 minutes)

**Exit ticket**
1. A prediction of 5 stars meets observed warmth 7. Convert with C2 and compute ε.
2. Convert coldness 7 (mirror of the warmth scale) to warmth.

**Answers**
1. (5 − 1) × 2.5 = 10; ε = 7 − 10 = −3.
2. Warmth = 10 − 7 = 3.

Closing sentence: "We can now compute an error we trust. Next lesson we use it: a fraction of the error gets added to the simulation, and that fraction is α."

## Support and extension

**Support.** Give students the two aligned number lines on a strip of card so they can read a star value straight across to warmth before using the formula. For reverse-coded scores, have students write "W = 10 − C" at the top of the page and circle the direction check every time. Students who still subtract mixed units: ask them to write the unit after every number (7.5 warmth, 6 warmth) before they subtract.

**Extension.** A third form records the response on a −3 to +3 scale (−3 = very cold, +3 = very warm). Students write a linear conversion that sends −3 to 0 and +3 to 10, check it on the midpoint, and convert +1. Expected: warmth = (x + 3) × 10 ÷ 6; midpoint 0 → 5; +1 → 40 ÷ 6 ≈ 6.67. Then ask whether the −3 to +3 midpoint really means "neutral" or only "middle of the form" (the form's wording decides; the number cannot).

## Homework notes

[Homework 2](Homework/Lesson_02_Homework.md) uses Oskar on an invented stage crew. 5 points.

- **Task 1 (2 points).** Oskar predicted 1 star; observed warmth 3. Compatibility check names a mismatch of units or range (0.5); C2 conversion (1 − 1) × 2.5 = 0 (0.5); ε = 3 − 0 = +3 (0.5); "above the prediction" (0.5). A student who reads 1 star as "1 on the warmth scale" gets ε = +2: 0 for the conversion, but award the last half-point if "above" follows from their number.
- **Task 2 (2 points).** Crew chief logs coldness 4 (mirror scale); Oskar predicted warmth 9. Warmth = 10 − 4 = 6 (1); ε = 6 − 9 = −3 (1). Error carried forward: if the conversion is wrong but ε is computed correctly from it, award the second point.
- **Task 3 (1 point).** A crewmate applied C2 to both numbers. Full point for a sentence that says C2 converts star ratings only; the logged 3 is already a warmth score on 0–10, so converting it again treats it as a 3-star rating and moves it to 5 (the error is +3, not 5). Half a point for "the 3 should not be converted" without the reason.
