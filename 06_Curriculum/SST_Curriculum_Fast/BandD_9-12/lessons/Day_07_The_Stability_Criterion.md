# Band D - Day 7: The Stability Criterion

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Invented trajectory data

---

## Objective

Students will define a stability criterion (window, metric, threshold) and show how the choice changes conclusions.

## Success Looks Like

Each student applies two criteria to the same data and gets different verdicts.

---

## 1. Hook - When Is It Stable? (5 min)

Show a trajectory of S that wobbles then flattens. **Ask:** "When did it stabilize?" Expect disagreement.

---

## 2. Name - Window, Metric, Threshold (10 min)

Example criterion: "S is stable if |S_(t+1) − S_t| < 0.1 for 5 consecutive steps."

**Say:**
> "Appendix B.3 says the simulation is synchronized when ε_t approaches 0 as t goes to infinity. No study runs forever, so any real check needs a finite stand-in: a window, a metric, and a threshold. That stand-in is a design choice, and it must be stated before looking at the data."

---

## 3. Work - Two Criteria (20 min)

Apply a strict and a loose criterion to the same data. Record both verdicts.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Complete stability exercise

**Invented states:** 3.0,2.6,2.5,2.45,2.44,2.44,2.43. Before viewing them, declare criterion A: absolute state change at most .05 for three consecutive transitions. Criterion B: at most .005 for three consecutive transitions.

**Key:** A is met at the sixth state (changes .05,.01,0), using exact decimal values; B is not met. Use a small numerical tolerance when a spreadsheet represents .05 approximately.

These are state-change criteria, not the manuscript's asymptotic error criterion. A flat state with alpha=0 could have large persistent errors. Therefore state stability and synchronization must be checked separately.

**Exit:** construct a case where S stays constant but error does not approach zero. Example: alpha=0, S=4, repeated F=1.

---

## 4. Compare - Moving the Goalposts (10 min)

**Ask:** "What if we changed the criterion after seeing the data?"

Guide to: post-hoc changes must be versioned and disclosed.

---

## 5. Carry - Exit Ticket (5 min)

Write a criterion and explain one weakness.

---

## Instructor Notes

- Stability is not benefit. Reinforce from Band C.

## Variations

**Extension:** Does meeting the criterion show the *mechanism*? (No, only the threshold.)
