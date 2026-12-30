# Level E - Session 4: The Prediction-Error Loop

**Duration:** 75 minutes

## Objective

Students read the three relations in B.2, iterate them by hand and in a spreadsheet, and identify the assumptions required to do so.

---

## 1. Frame - Run It Before You Read It (10 min)

Put the model on the board:

```
F̂_t     = f(S_t)                         predicted emotional feedback
ε_t     = F_t − F̂_t                      affective prediction error
S_(t+1) = S_t + α · ε_t                   update; α = "learning rate (affective sensitivity or emotional weighting factor)"
lim_(t→∞) ε_t → 0                         stability criterion (synchronization)
S_(t+1) = argmin_i ‖F_t − f(S_t^(i))‖    branching selection under high ε
C(S_(t−n), …, S_t) → S*                   compression to a trait-like identity construct
```

**Say:**
> "Today we use the first three lines only."

---

## 2. Build - Iterating by Hand (25 min)

Declare (and label as declared): S and F share a 1-7 scale; f(S) = S; α = 0.4.

```
S_0 = 6, F_1 = 3
F̂_1 = 6, ε_1 = −3, S_1 = 6 + 0.4·(−3) = 4.8
F_2 = 3: F̂_2 = 4.8, ε_2 = −1.8, S_2 = 4.08
```

**Ask:**
> "What happens if F stays at 3 forever?"

S converges toward 3. ε → 0.

**Say:**
> "Under these assumptions, the simulation converges to whatever the environment keeps returning. Keep that in mind for Session 8."

---

## 3. Contest - What Did We Assume? (20 min)

List every choice not in the manuscript:

1. f is the identity function
2. S is a scalar (the manuscript calls S an "identity simulation", which sounds richer than one number)
3. S and F share a scale
4. α is fixed across time
5. Every F_t is sampled

**Ask:**
> "Which assumption would you relax first, and what would it cost?"

---

## 4. Apply - Spreadsheet (15 min)

Students build the loop for 10 steps with two α values (0.2, 0.8) and the same feedback sequence. Plot both.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Common-window calculation and recovery

With S0=6, alpha=.4, f(S)=S, feedback 3,3,6: forecasts are 6,4.8,4.08; errors -3,-1.8,+1.92; states after are 4.8,4.08,4.848. All values are invented.

**Teacher diagnostic:** a student who uses 3 as the second forecast has substituted the last-response model. A student who subtracts in reverse has changed the error convention. Treat these as different errors.

**Transfer:** alpha=0 produces no state updating despite nonzero error. Ask why a flat state is not sufficient evidence of synchronization.

---

## 5. Propagate (5 min)

**Say:**
> "The loop assumes the person receives F_t. Next session: what if they never saw it?"

---

## Instructor Notes

- Students from Band D will find the computation easy. Spend their time on the assumption list.
- Problem Set 1 is assigned after this session.

## Reading

Manuscript Appendix B.1-B.2; section 3.1.
