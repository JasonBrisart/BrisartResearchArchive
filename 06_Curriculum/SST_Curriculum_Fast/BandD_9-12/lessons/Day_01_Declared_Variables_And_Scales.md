# Band D - Day 1: Declared Variables and Scales

**Grades:** 9-12
**Duration:** 50 minutes
**Materials:** Model reference card, variable table template

---

## Objective

Students will define each variable in the source model with its meaning, unit/scale, and range, and flag what the source leaves unspecified.

## Success Looks Like

Each student completes a variable table with at least two "unspecified in source" flags.

---

## 1. Hook - A Formula With No Units (10 min)

Write `y = x + a·(z − x)` on the board.

**Ask:**
> "What does this mean?"

Students can't say without knowing what x, y, z, and a stand for.

---

## 2. Name - The Variable Table (15 min)

Show the model:

```
F̂_t     = f(S_t)              predicted feedback from the current role-simulation state
ε_t     = F_t − F̂_t           prediction error (observed − predicted)
S_(t+1) = S_t + α · ε_t        update with learning rate α
```

Build the table together:

| Symbol | Meaning | Scale / range | Specified in source? |
|---|---|---|---|
| S_t | role-simulation state at step t | ? | meaning yes; scale **no** |
| F_t | observed feedback | ? | **no** |
| F̂_t | predicted feedback | same as F_t | via f, which is **unspecified** |
| ε_t | prediction error | same as F_t | yes, by definition |
| α | learning rate | typically 0-1 | range **not stated** |

**Correction to expect:** Students fill in scales confidently. Ask: "Is that in the source, or your choice?" Mark choices as *declared assumptions*.

---

## 3. Work - Declare Your Scales (15 min)

Groups choose a scale for F (e.g. 1-5 coded welcome) and for S, then justify. They must state: "This is our declared assumption, not SST's."


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Worked variable declaration and exit

**Invented task:** a fictional character predicts the warmth of a scripted reply. For this exercise only, code replies from 1 (explicit refusal) to 5 (explicit invitation). Use the same scale for predicted and coded feedback. Let S be a scalar expected reply score and f(S)=S. These are teaching choices, not a complete measurement of identity.

**Worked row:** S=4, predicted feedback=4, observed reply coded 2, error=-2. Alpha is a dimensionless update fraction in this toy implementation.

**Error to catch:** a learner writes S="confident" and then adds -2 to it. That operation is undefined until the state representation and error-to-state mapping are declared.

**Exit:** name one declared assumption and one missing source specification. Accept different defensible scales; do not reward a scale simply because it matches the teacher's.

---

## 4. Compare - Two Groups, Two Scales (5 min)

Compare two groups' declarations. **Ask:** "Can we compare their results directly?" (No, not without a conversion.)

---

## 5. Carry - Exit Ticket (5 min)

List two things the source model does not specify.

---

## Instructor Notes

- This lesson sets the habit for the band: everything not in the source is labelled as an assumption.

## Variations

**Extension:** Students propose a version label ("SST-classroom v0.1") for their declared scales.
