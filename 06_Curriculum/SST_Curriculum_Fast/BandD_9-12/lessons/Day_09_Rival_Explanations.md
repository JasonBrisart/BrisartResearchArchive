# Band D - Day 9: Rival Explanations

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Invented dataset, rival model cards

---

## Objective

Students will specify the strongest simple rival to an SST explanation and show it can fit the same data.

## Success Looks Like

Each student fits a rival model and explains why fit alone doesn't decide between models.

---

## 1. Hook - A Simpler Story (5 min)

Data: a character's expectation drops after negative feedback. **Ask:** "Do we need SST to explain this?"

---

## 2. Name - Rivals (10 min)

Rival examples:

- **Simple averaging:** expectation = average of all past feedback
- **Last-response:** expectation = most recent feedback
- **Habit:** expectation doesn't depend on feedback at all

**Say:**
> "A good scientist states the *strongest* rival, not a strawman."

---

## 3. Work - Fit the Rivals (20 min)

Run SST's update rule and two rivals on the same invented data. Compare mean |ε|.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Rival forecasts on a common window

**Invented feedback:** 2,2,5,2. Set initial forecast=4 for both models. Model A uses alpha=.5 and f(S)=S. Model B predicts the most recent feedback.

A forecasts 4,3,2.5,3.75; absolute errors 2,1,2.5,1.75. B forecasts 4,2,2,5; absolute errors 2,0,3,3. Both must be scored against the same observed sequence. If excluding the initial trial, exclude it for both.

**Teacher question:** does a small in-sample difference establish which model generalizes? No. Use a held-out sequence and keep fitting separate from evaluation.

**Exit:** explain why fitting a flexible model on the same outcomes used for scoring can overstate performance.

---

## 4. Compare - Equivalence (10 min)

**Ask:** "If two models fit equally, what next?"

Guide to: find an observation where they predict differently.

---

## 5. Carry - Exit Ticket (5 min)

Name a rival and one situation where it would predict differently from SST.

---

## Instructor Notes

- Students often want SST to "win." Remind: the goal is a fair test.

## Variations

**Extension:** Show that the update rule with α = 1 *is* the last-response model.
