# Level G - Seminar 2: Specification Audit

**Duration:** 170 minutes of instruction + one 10-minute break (180 minutes total)

## Objective

Participants produce a complete audit of SST's formal specification.

---

## 1. Frame - Six Relations (20 min)

```
F̂_t     = f(S_t)                         predicted emotional feedback
ε_t     = F_t − F̂_t                      affective prediction error
S_(t+1) = S_t + α · ε_t                   update; α = "learning rate (affective sensitivity or emotional weighting factor)"
lim_(t→∞) ε_t → 0                         stability criterion (synchronization)
S_(t+1) = argmin_i ‖F_t − f(S_t^(i))‖    branching selection under high ε
C(S_(t−n), …, S_t) → S*                   compression to a trait-like identity construct
```

---

## 2. Build - The Audit Table (65 min)

For each relation: what is specified; what is not; what an implementer would have to decide; whether the decision changes predictions.

Plus the cross-system audit: abstract {S, R, E, F, A} vs. Appendix B. F means valence in one and feedback in the other.

Plus internal consistency: 3.5 says compressed identity "becomes resistant to further change," but no relation changes α or f after compression.

---

## Break (10 min)

Required. Stand, leave the room, no screens. Not counted in stage time. Do not drop it to recover time; shorten the next stage instead.

---

## 3. Contest - Underspecification vs. Flexibility (40 min)

**Ask:**
> "Is underspecification a defect, or appropriate for an early framework?"

Draw out the cost: each unspecified element is a free parameter that can absorb disconfirming data.

---

## 4. Apply - Minimum Specification (35 min)

Groups write the minimum additions that would make one SST claim testable.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Minimum-specification workshop

**Worked target:** compression-related resistance to updating. Add a declared finite low-error window, a defined compression function, and a post-compression update rule. State which of these are absent from B.5.

**Counterexample:** merely computing a mean state and naming it S* does not change future dynamics. A claim of resistance needs a measurable difference in later response to the same error.

**Deliverable:** a two-column patch: source statement and proposed operational addition. The audit must not quietly replace the manuscript with a repaired model and then claim the original was fully specified.

---

## 5. Propagate (10 min)

**Say:** "Bring a rival from your own field next time."

---

## Instructor Notes

- The audit table becomes a shared seminar document, revised through Seminar 10.

- **Typical audit finding missed on first read:** B.4 selects using F_t, feedback already received, so "projected prediction error" in the text and the retrospective rule disagree.
- **Second typical miss:** α's dual description makes C.3's trait-anxiety hypothesis untestable as stated (see Level F Session 6).
