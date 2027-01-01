# Lesson 13 Printout — One Update Step
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

> Radio Kestrel, Pell's Sunday request show (invented). Going into week 1 the record gives Pell's simulation as S_1 = 2. The archivist codes week 1 at F_1 = 0.

Under our conventions, what was the error? If the simulation "moves toward" the feedback, where might it be going into week 2? Give a number and a reason.

______________________________________________

## Key idea

SST Appendix B.2, step 3 (Simulation Update Rule): **S_{t+1} = S_t + α·ε_t**. "The internal simulation is updated to reduce future error" (SST Appendix B.2).

- **learning rate α** — The number in S_{t+1} = S_t + α·ε_t that sets what fraction of the error is added to the simulation; B.1 glosses it as "affective sensitivity or emotional weighting factor".
- **update ΔS_t** — The change made to the simulation at step t: ΔS_t = α·ε_t, so S_{t+1} = S_t + ΔS_t.

**Conventions box**

| Convention | Value | Label |
|---|---|---|
| Feedback scale | whole numbers −3 (strongly disapproving) to +3 (strongly approving) | classroom convention, not a manuscript value |
| Predictive function | f(S) = S | classroom convention, not a manuscript value |
| Learning rate | α = 0.5 | classroom convention, not a manuscript value |

**Four lines, always in this order**

1. Predict: F̂_t = f(S_t) = S_t
2. Error: ε_t = F_t − F̂_t
3. Update: ΔS_t = α·ε_t = 0.5 × ε_t
4. New simulation: S_{t+1} = S_t + ΔS_t

Sign check: ε and ΔS have the same sign; S moves toward F_t.

## Worked example

Pell, Sunday show, week 1.

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |

1. F̂_1 = 2  2. ε_1 = 0 − 2 = −2  3. ΔS_1 = 0.5 × (−2) = −1  4. S_2 = 2 + (−1) = 1

**Not this:** "S_2 = S_1 + ε_1 = 0. This is the B.2 update." That is the update with α = 1, a different convention, presented as if it were the manuscript's rule.

## Practice

Fenwick Chess Club (invented): S_8 = −1 (Teodor, going into tournament 8 of his first season); the secretary codes tournament 8 at F_8 = 1.

| Line | Write | Teodor |
|---|---|---|
| 1. Predict | F̂_8 = f(S_8) = | |
| 2. Error | ε_8 = F_8 − F̂_8 = | |
| 3. Update | ΔS_8 = α·ε_8 = | |
| 4. New simulation | S_9 = S_8 + ΔS_8 = | |
| Sign check | ε and ΔS same sign? S moved toward F_8? | |

Number line: −3  −2  −1  0  +1  +2  +3

## On your own

Harrow Point (invented): S_6 = 0.5 (Ilse, going into her sixth August outing, outing 6); the coach codes outing 6 at F_6 = 2.

(a) Conventions box (write all three lines with labels):

______________________________________________

(b)

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 6 | 0.5 | | 2 | | | |

Sign check: ______________________________________________

(c) The coach's notebook says: "S_7 = 2.5, because she was 2 points out." Find the two things wrong.

______________________________________________

## Exit ticket

1. S_t = 0, F_t = −2, α = 0.5 (classroom convention). ε_t = ___ ΔS_t = ___ S_{t+1} = ___
2. S_t = −1.5, F_t = 1, α = 0.5. ε_t = ___ ΔS_t = ___ S_{t+1} = ___
3. Which value in item 1 came from a classroom convention rather than from B.2? ______
