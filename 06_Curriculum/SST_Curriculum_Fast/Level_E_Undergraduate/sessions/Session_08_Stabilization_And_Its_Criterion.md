# Level E - Session 8: Stabilization and Its Criterion

**Duration:** 75 minutes

## Objective

Students analyse B.3's stability criterion (lim ε_t → 0 as t → ∞), show that it cannot be checked on finite data, and write an operational replacement.

---

## 1. Frame - When Did It Stabilize? (10 min)

Show a 20-step invented ε series that shrinks, rebounds once, then shrinks again.

**Ask:**
> "Is this synchronized?"

---

## 2. Build - An Asymptote (25 min)

B.3: when `lim_(t→∞) ε_t → 0`, "the simulation is said to be synchronized, and the identity enters a stable attractor state."

**Say:**
> "A limit at infinity can't be observed in any finite study. Every study will need a finite stand-in: a window, a metric, a threshold."

Example: "|ε_t| < 0.5 for 6 consecutive observations."

Also note: 4.1's prediction ("reduced variability in self-concept over time") is a different, observable criterion. It measures S, not ε.

---

## 3. Contest - Who Picks the Threshold? (25 min)

Apply a strict and a loose criterion to the same data; get different verdicts.

**Ask:**
> "If the criterion is chosen after seeing the data, what have we shown?"

Draw out: pre-specification and versioning. A post-hoc criterion can make any series "stable."

---

## 4. Apply - Write Two Criteria (10 min)

Each student writes one ε-based and one S-variability-based criterion and applies both to the series.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Finite criterion comparison

**Invented errors:** 2,1,.4,.3,.2,1.2,.1,.1,.1. Criterion A: absolute error below .5 for three consecutive observations. It is met at observation 5, broken at 6, and met again at 9. Criterion B: below .15 for three consecutive observations; first met at 9.

**Key:** report both the first crossing and later violation. A one-time crossing does not establish permanent synchronization. Neither finite criterion is the author's infinite limit.

**Transfer:** with fixed-alpha noisy feedback, mean error near zero can coexist with persistent nonzero absolute errors. Require both signed and absolute summaries.

---

## 5. Propagate (5 min)

**Say:**
> "Next session: what happens when ε is high, and the manuscript says the system branches."

---

## Instructor Notes

- Second pivot session. Midterm follows this session.

## Reading

Manuscript B.3, 4.1, C.5.
