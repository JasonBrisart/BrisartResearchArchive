# Lesson 4 Printout — Iterating the Loop
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Tavi starts at state 2. The section gives warmth 8 at every rehearsal. With α = 0.5, after how many rehearsals will Tavi's state reach 8?

My answer: ______ because ________________________________________________

## Key idea

- **iteration**: one pass through predict, compare and update, carrying the new state into the next round.

Conventions (classroom, not manuscript values): C1 warmth 0–10; C3 f(S) = S; C4 α = 0.5 unless the case says otherwise.

SST Appendix B.3: "When the prediction error approaches zero over successive iterations" (the limit of ε_t as t goes to infinity) "the simulation is said to be synchronized, and the identity enters a stable attractor state."

## Worked example — Tavi, constant feedback 8

S_1 = 2, F_t = 8 every round, α = 0.5.

| Round t | S_t | F̂_t = S_t | F_t | ε_t | ΔS_t = 0.5·ε_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 8 | 6 | 3 | 5 |
| 2 | 5 | 5 | 8 | 3 | 1.5 | 6.5 |
| 3 | 6.5 | 6.5 | 8 | 1.5 | 0.75 | 7.25 |
| 4 | 7.25 | 7.25 | 8 | 0.75 | 0.375 | 7.625 |
| 5 | 7.625 | 7.625 | 8 | 0.375 | 0.1875 | 7.8125 |

Pattern: each error is half the one before. With constant feedback, ε_{t+1} = (1 − α)·ε_t.

## Practice — Tavi, constant feedback 5

S_1 = 9, F_t = 5 every round, α = 0.5.

| Round t | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 9 | −4 | −2 | 7 |
| 2 | 7 | | | |
| 3 | | | | |
| 4 | | | | |

Each error is ______ times the one before.

## On your own — Tavi, constant feedback 4, α = 0.25

S_1 = 0, F_t = 4 every round, α = 0.25.

| Round t | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | | | | |
| 2 | | | | |
| 3 | | | | |
| 4 | | | | |

(a) What number multiplies each error to give the next? ______
(b) Predict ε_5 without computing S_5: ______
(c) Does the table show the state reaching 4? Explain. ________________________________________

Round only final answers to two decimals.

## Exit ticket

1. S_1 = 1, F = 7 every round, α = 0.5. ε_1 = ____  S_2 = ____  ε_2 = ____  S_3 = ____
2. Does your table show that the simulation is synchronized in B.3's sense? ________________________________
