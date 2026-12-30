# Level E - Session 9: Branching and Selection

**Duration:** 75 minutes

## Objective

Students read B.4, apply argmin selection, and identify the missing rules: trigger threshold, index-to-state mapping, ties, and information timing.

---

## 1. Frame - Three Ways to Say It (10 min)

Fictional case: a new club member must present a proposal. Three ways to present it: formal, joking, brief.

**Ask:**
> "If you could predict the room's response to each, which would you choose?"

---

## 2. Build - The Selection Rule (25 min)

B.4: under high ε, generate S_t^(1)…S_t^(n). Then:

```
S_(t+1) = argmin_i ‖F_t − f(S_t^(i))‖
```

Four gaps:
1. **Trigger:** "high ε" has no threshold.
2. **Index:** argmin returns *i*, not a state; S_(t+1) is set to the state at that index.
3. **Ties:** no rule.
4. **Timing:** the rule uses F_t, feedback already received. Selecting the variant that best fits *past* feedback is retrospective fit, not "projected prediction error" as the text says.

---

## 3. Contest - Retrospective or Prospective? (25 min)

**Ask:**
> "Section 3.3 says branching explores which expression 'might produce better alignment.' Does B.4 do that?"

Draw out: to be prospective, the rule needs a forecast of F_(t+1), not F_t. Write the prospective version as an extension.

---

## 4. Apply - Run It (10 min)

Table with four variants and their f(S^(i)) values including a tie. Students state tie rule first, then select.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Worked branching audit

**Invented candidates:** predictions 3,4.5,4.5,6; observed F=4.6. Absolute discrepancies are 1.6,.1,.1,1.4. The minimizing index set is {2,3}. Selecting a state requires a declared tie rule and index-to-state mapping.

**Prospective extension:** choose before the next feedback using an explicitly forecast distribution of future responses and a declared expected-loss rule. Do not silently replace the manuscript's F_t with a future value.

**Exit:** explain why enumerating several written options is not direct evidence of parallel neural simulations.

---

## 5. Propagate (5 min)

**Say:**
> "Next: what happens after many stable steps. The manuscript names a function and leaves it empty."

---

## Instructor Notes

- Branching is described as a cognitive process; nothing in a behavioural study observes it directly. Say so.

## Reading

Manuscript 3.3, B.4, C.2.
