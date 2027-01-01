# Lesson 3 Printout — One Step with Alpha
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Tavi's state is 4 (Tavi expects warmth 4). The section responds with warmth 7. Where should Tavi's state be after this rehearsal?

4  5.5  7  8.5   My choice: ______ because ________________________________________________

## Key idea

SST Appendix B.2, "At each time step t":
1. Predict: F̂_t = f(S_t)
2. Error: ε_t = F_t − F̂_t
3. Update: S_{t+1} = S_t + α·ε_t

- **learning rate (α)**: the number that sets what fraction of the error is added to the state. B.1: "Learning rate (affective sensitivity or emotional weighting factor)".
- **update (ΔS_t)**: ΔS_t = α·ε_t.

Classroom conventions (not manuscript values):
- **C3.** f(S) = S: the prediction equals the state.
- **C4.** 0 ≤ α ≤ 1; in Quarter 1 use α = 0.5 unless the case says otherwise.

Same rule, rewritten: S_{t+1} = (1 − α)·S_t + α·F_t. The new state lies a fraction α of the way from S_t to F_t.

## Worked example — Tavi

S_1 = 4, F_1 = 7, α = 0.5.

| Step | Calculation | Value |
|---|---|---|
| Predict (C3) | F̂_1 = S_1 | 4 |
| Error | 7 − 4 | 3 |
| Update size | 0.5 × 3 | 1.5 |
| New state | 4 + 1.5 | 5.5 |

Non-examples: α = 1 gives S_2 = 7 (old state erased). α = 1.5 gives S_2 = 8.5; with the same feedback 7 next round, ε_2 = −1.5 (overshoot: the sign flips although the feedback did not change).

## Practice — Tavi, α = 0.25

S = 8, F = 6, α = 0.25.

| Step | Calculation | Value |
|---|---|---|
| Predict | | |
| Error | | |
| Update size | | |
| New state | | |

The new state lies ______ of the way from ______ to ______.

## On your own — Tavi, α = 0.5

S = 6, F = 3, α = 0.5.

(a)

| Step | Calculation | Value |
|---|---|---|
| Predict | | |
| Error | | |
| Update size | | |
| New state | | |

(b) Mark S_1, F_1 and S_2:

0 —— 1 —— 2 —— 3 —— 4 —— 5 —— 6 —— 7 —— 8 —— 9 —— 10

(c) S_2 with α = 0: ______  S_2 with α = 1: ______

## Exit ticket

1. S = 2, F = 6, α = 0.5. ε = ____  ΔS = ____  new state = ____
2. New state with α = 1: ____
3. True or false: SST Appendix B gives α = 0.5. ______
