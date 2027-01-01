# Lesson 19 Printout — Unrolling the Update
**Grade 10** · Affective Weight and Persistence · **Quarter 3** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Invented record. Tavi, fixed α = 0.5, S_1 = 4, warmth scale 0–10 (C1, classroom convention, not a manuscript value), f(S) = S (C3, classroom convention). F_1 = 8, F_2 = 6, F_3 = 2.

S_2 = ______  S_3 = ______  S_4 = ______

Which feedback value matters most for S_4? Circle one: **8** **6** **2**  Why? ______________________

## Key idea

- With f(S) = S, B.2 can be written S_{t+1} = (1 − α)·S_t + α·F_t.
- Unrolled for three rounds: S_4 = (1 − α)³·S_1 + α(1 − α)²·F_1 + α(1 − α)·F_2 + α·F_3.
- **Recency weight:** the share of the current state contributed by one past feedback value when the update is unrolled. Weight of a value k rounds old = α·(1 − α)^(k − 1). Weight of S_1 = (1 − α)^(number of rounds). All weights add to 1.
- Under a fixed α, a weight depends **only on age**, not on intensity, valence or size.

## Worked example

| Source of the share | Recency weight (α = 0.5) | Value | Weight × value |
|---|---|---|---|
| S_1 | (0.5)³ = 0.125 | 4 | 0.5 |
| F_1 | 0.5·(0.5)² = 0.125 | 8 | 1 |
| F_2 | 0.5·0.5 = 0.25 | 6 | 1.5 |
| F_3 | 0.5 | 2 | 1 |
| **Total** | **1** | | **4** |

S_4 = 4, the same as stepwise. The newest feedback has the largest weight. The average (4 + 8 + 6 + 2) ÷ 4 = 5 is **not** the B.2 state: past rounds do not count equally.

## Practice

Lesson 5's record: Tavi, α = 0.25, S_1 = 4, F = 8, 0, 8. Stepwise: 5, 3.75, 4.8125.

| Source | Age k | Recency weight (α = 0.25) | Value | Weight × value |
|---|---|---|---|---|
| S_1 | start | | 4 | |
| F_1 | 3 | | 8 | |
| F_2 | 2 | | 0 | |
| F_3 | 1 | | 8 | |
| **Total** | | | | |

Which share is largest? ______________________ Why? ______________________

## On your own

Tavi, fixed α = 0.5, S_1 = 8, F = 2, 6, 6.

(a) Stepwise: S_2 = ______  S_3 = ______  S_4 = ______

(b) Unrolled S_4 = ____·8 + ____·2 + ____·6 + ____·6 = ______

(c) Share of S_4 from F_1 (weight and contribution): ______________________

(d) F_1's weight after three more rounds of feedback, whatever that feedback is: ______

## Exit ticket

1. Fixed α = 0.5. Recency weight of a feedback value 2 rounds old: ______
2. Fixed α = 0.2, S_1 = 5, F_1 = 10, F_2 = 0. Weights of S_1, F_1, F_2: ______, ______, ______  S_3 = ______
3. Under a fixed α, a recency weight depends on: ______________________
