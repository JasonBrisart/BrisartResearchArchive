# Band D - Day 3: The Update Rule

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Spreadsheet template

---

## Objective

Students will iterate S_(t+1) = S_t + α·ε_t over several steps and describe how α shapes the trajectory.

## Success Looks Like

Each student produces two trajectories with different α and explains the difference.

---

## 1. Hook - Fast and Slow Learners (5 min)

Two invented characters receive identical feedback. One changes expectations quickly, one slowly. **Ask:** "What single number could capture that?"

---

## 2. Name - Iterating (10 min)

Assume (declared): f(S) = S, so F̂_t = S_t. Then:

```
S_0 = 4, α = 0.5, F_1 = 2
ε_1 = 2 − 4 = −2
S_1 = 4 + 0.5·(−2) = 3
```

**Say:**
> "The assumption f(S) = S is ours. The source does not specify f."

---

## 3. Work - Two Trajectories (20 min)

Spreadsheet: 8 steps of feedback (2,2,3,2,2,2,4,2). Run α = 0.2 and α = 0.8. Plot both.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Spreadsheet specification and teacher check

Use columns: trial, state before, predicted=f(state before), observed, error=observed-predicted, state after=state before+alpha*error. Carry state after into the next row's state before. Set S0=4 for both runs.

Feedback sequence: 2,2,3,2,2,2,4,2. This is an invented exercise, not participant data.

**First two rows:** alpha .2 gives state after 3.6, then 3.28. Alpha .8 gives 2.4, then 2.08. A learner who gets 2.4 then 2.4 has not carried the updated state forward.

**Exit:** alpha=0 keeps S at 4; alpha=1 sets the next state equal to the latest feedback under f(S)=S. Neither fact establishes an actual person's learning process.

---

## 4. Compare - What α Means (10 min)

**Ask:** "Which trajectory reacts to the single 4? Which is 'better'?"

Guide to: neither is better in general; it depends on what we're modelling.

---

## 5. Carry - Exit Ticket (5 min)

What happens when α = 0? When α = 1?

---

## Instructor Notes

- Keep the f(S) = S assumption visible on the board throughout.

## Variations

**Extension:** Let α vary by step. What new assumption have you added?
