# Level E - Session 10: Compression and Fixation

**Duration:** 75 minutes

## Objective

Students examine C(S_(t−n), …, S_t) → S* as a named but unspecified operator and propose candidate specifications with their costs.

---

## 1. Frame - A Function With No Body (10 min)

Write `C(S_(t−n), …, S_t) → S*`.

**Ask:**
> "What does C compute?"

Silence is the correct answer.

---

## 2. Build - Candidates (25 min)

| Candidate | S* is | Loses |
|---|---|---|
| Mean | average of the window | variability, order |
| Last value | S_t | history |
| Mode of a categorical role | most frequent role | intensity |
| Exponentially weighted mean | recency-weighted | depends on decay parameter |

Section 3.5: compression happens after "consistent, low-error outcomes across multiple contexts," and the result "becomes resistant to further change."

**Ask:**
> "Which candidate makes S* resistant to change? None of them, by themselves." Resistance requires S* to change the update itself, e.g. by lowering α.

---

## 3. Contest - Is Fixation Testable? (25 min)

**Ask:**
> "What observation would show compression occurred, rather than just stable S?"

Draw out: a change in *updating behaviour* (smaller response to the same ε) after a stable period. That's a testable signature, and it's not in the manuscript.

---

## 4. Apply - Specify C (10 min)

Each student specifies C and states how it would alter subsequent updates.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Compression counterexample

**Invented history:** 2,4,2,4. Mean compression gives S*=3, a state never observed. Last-value compression gives 4 and discards the oscillation. Neither alone makes later updating resistant.

**Teaching extension:** after a pre-stated low-error window, lower alpha from .4 to .1. This changes later response to the same error and supplies a testable signature. It is an added rule, not part of B.5 as written.

**Exit:** name one observation that distinguishes a summary statistic from a change in updating dynamics.

---

## 5. Propagate (5 min)

**Say:**
> "Next session: three older ideas that explain the same data without SST."

---

## Instructor Notes

- If the term runs short, this session is the one to cut. Assign its reading and fold the key point into Session 13.

## Reading

Manuscript 3.5, B.5.
