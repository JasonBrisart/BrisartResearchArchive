# Level E - Session 6: Affective Weighting and α

**Duration:** 75 minutes

## Objective

Students analyse α as "learning rate (affective sensitivity or emotional weighting factor)" and show that a fixed α cannot express section 3.2's claim that intense or unexpected feedback carries more weight.

---

## 1. Frame - One Symbol, Two Names (10 min)

Read B.1 aloud: α is "learning rate (affective sensitivity or emotional weighting factor)."

**Ask:**
> "Is sensitivity a property of the person or of the feedback?"

---

## 2. Build - Trait vs. Trial (25 min)

Two readings:

| Reading | Meaning | Varies with |
|---|---|---|
| α as **sensitivity** | how strongly *this person* updates | person (C.3 links it to trait anxiety) |
| α as **weighting** | how much *this feedback* counts | feedback (3.2: intensity, unexpectedness) |

Section 3.2: "emotionally intense or unexpected feedback carries greater weight."

**Show:** with fixed α, the update is proportional to ε. Unexpected feedback already produces larger ε, so "unexpected carries more weight" is partly built in. "Intense" is not: two feedbacks with equal ε but different intensity produce the same update.

**Conclusion:** expressing 3.2 fully needs α_t (trial-varying) or a separate weight term w_t. Both are extensions.

---

## 3. Contest - Identifiability (25 min)

Propose `S_(t+1) = S_t + α · w_t · ε_t`.

**Ask:**
> "From behaviour alone, can we separate α from w_t?"

Without independent measures of intensity, no: only the product is estimable. This is the Level F measurement problem in miniature.

---

## 4. Apply - Write the Extension (10 min)

Each student writes one extended update rule and lists what must be measured independently to estimate it.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Numerical identifiability check

Two candidate parameter pairs, alpha=.2 with weight=2 and alpha=.4 with weight=1, yield the same effective rate .4. At error -3 both updates are -1.2. Repeat at error +1: both are +.4.

**Key:** observing more trials of the same form cannot separate the factors without additional constraints or independent measures. This is structural non-identifiability, not merely a small sample.

**Transfer:** if weight is independently fixed at 1 by design, the product ambiguity is removed for that toy model; whether the manipulation genuinely fixes psychological weight remains a separate measurement question.

---

## 5. Propagate (5 min)

**Say:**
> "Next session is the pivot. We separate whether feedback matched from whether it was good."

---

## Instructor Notes

- Do not let students conclude α "is" one thing. The manuscript leaves it open; the course records that.

## Reading

Manuscript sections 3.2, B.1, C.3.
