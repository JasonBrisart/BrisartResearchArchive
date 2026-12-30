# Band D - Day 6: Branching and Choosing

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Candidate-state table

---

## Objective

Students will apply argmin selection over candidate role states and specify index mapping, tie handling, and information timing.

## Success Looks Like

Each student completes a selection with a stated tie rule and timing rule.

---

## 1. Hook - Three Possible Roles (5 min)

A character could take one of three roles at a club. Each has a predicted error. **Ask:** "Which would a model choose?"

---

## 2. Name - Argmin (10 min)

The manuscript (B.4) writes:

```
S_(t+1) = argmin_i ‖F_t − f(S_t^(i))‖
```

Note that it uses F_t, feedback that has *already* arrived. We simplify to:

```
i* = argmin_i |ε_i|
```

**Say:**
> "argmin returns an **index**, not a role. To interpret it, you need: a mapping from index to candidate state; a tie rule; and a rule about what information was available when choosing."

**Correction to expect:** "argmin gives the smallest error." No: min gives that. argmin gives *which one*.

---

## 3. Work - Run a Selection (20 min)

Table with candidates A, B, C and |ε| values including a tie. Students state their tie rule *before* computing.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Candidate table, tie rule, and timing

**Invented candidate predictions:** A=2, B=4, C=4, D=6. Already observed feedback is 4.5. Absolute discrepancies are 2.5, .5, .5, 1.5. Argmin returns the set {B,C}; it does not return .5.

**Declared tie rule:** retain the previously active candidate if tied; otherwise choose the earliest indexed candidate. If no previous candidate is stated, the second rule selects B. The rule is a teaching choice.

**Timing check:** using already observed 4.5 selects a retrospective fit. A prospective choice requires forecasts of future feedback and a decision rule available before that feedback arrives.

**Exit:** remove the tie rule. Correct answer: selection is not uniquely specified. Do not reward an arbitrary single answer.

---

## 4. Compare - Retrospective Fit (10 min)

**Ask:** "If we compute errors after outcomes are known, is that the character's choice?"

Guide to: fit after the fact isn't prospective prediction. Timing matters.

---

## 5. Carry - Exit Ticket (5 min)

Define argmin and name the three extra rules.

---

## Instructor Notes

- SST describes branching as a proposal, not an observed brain process. Say so.

## Variations

**Extension:** The source names a compression operator but doesn't specify it. Propose one and list what it discards.
