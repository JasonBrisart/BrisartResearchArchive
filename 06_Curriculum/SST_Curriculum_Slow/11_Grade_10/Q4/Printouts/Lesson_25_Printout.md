# Lesson 25 Printout — Estimating Alpha from a Record
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

Name: ______  Date: ______

## Opening problem

**Table A — Tavi, five rehearsals (invented record).** Warmth scale 0–10 (classroom convention C1, not a manuscript value).

| Round t | Recorded S_t | F_t | ε_t = F_t − S_t | ΔS_t = S_{t+1} − S_t | Ratio ΔS_t ÷ ε_t |
|---|---|---|---|---|---|
| 1 | 2 | 6 | | | |
| 2 | 3.5 | 8 | | | |
| 3 | 5.5 | 4 | | | |
| 4 | 5.0 | 8 | | | |
| 5 | 6.0 | — | | | |

If Tavi's simulation followed B.2 with one α and f(S) = S (classroom convention C3), what was α? ______________________

## Key idea

- B.2 update: S_{t+1} = S_t + α·ε_t, with ε_t = F_t − F̂_t and, in our classroom model, F̂_t = S_t.
- Each round's **update ratio** ΔS_t ÷ ε_t is that round's own estimate of α.
- **Sum of squared errors (SSE):** the total of (recorded − model-predicted)² over the rounds used to compare models.
- **Grid search:** trying a short declared list of parameter values and keeping the one with the smallest SSE. The grid is a classroom convention (C13), not a manuscript value.
- Short cut: residual = recorded ΔS − α·ε (the same as recorded S_{t+1} − predicted S_{t+1}).
- An estimated α describes *this record under these choices*. SST Appendix B gives α no value.

## Worked example

Table A with α = 0.4.

| t | S_t | F_t | ε_t | Predicted S_{t+1} | Recorded S_{t+1} | Residual | Residual² |
|---|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 4 | 3.6 | 3.5 | −0.1 | 0.01 |
| 2 | 3.5 | 8 | 4.5 | 5.3 | 5.5 | 0.2 | 0.04 |
| 3 | 5.5 | 4 | −1.5 | 4.9 | 5.0 | 0.1 | 0.01 |
| 4 | 5.0 | 8 | 3.0 | 6.2 | 6.0 | −0.2 | 0.04 |
| | | | | | | **SSE** | **0.10** |

| α (grid, classroom convention) | Predicted S_2 … S_5 | SSE |
|---|---|---|
| 0.2 | 2.8, 4.4, 5.2, 5.6 | 1.9 |
| 0.4 | 3.6, 5.3, 4.9, 6.2 | 0.10 |
| 0.6 | 4.4, 6.2, 4.6, 6.8 | 2.1 |

Best on this grid: α = 0.4.

**Watch out:** adding the residuals without squaring gives −0.1 + 0.2 + 0.1 − 0.2 = 0, which looks perfect but hides four misses.

## Practice

**Table B — three more Tavi rounds (invented).** Grid {0.2, 0.3, 0.4} (classroom convention).

| Round | ε | Recorded ΔS |
|---|---|---|
| 1 | 6 | 1.8 |
| 2 | −2 | −0.8 |
| 3 | 4 | 1.4 |

| α | Round | α·ε | Residual (ΔS − α·ε) | Residual² |
|---|---|---|---|---|
| 0.2 | 1 | | | |
| 0.2 | 2 | | | |
| 0.2 | 3 | | | |
| | | | **SSE** | |
| 0.3 | 1 | | | |
| 0.3 | 2 | | | |
| 0.3 | 3 | | | |
| | | | **SSE** | |
| 0.4 | 1 | | | |
| 0.4 | 2 | | | |
| 0.4 | 3 | | | |
| | | | **SSE** | |

Sentence starter: *For α = __, the model predicts ΔS = __ × __ = __; the record shows __; the miss is __.*

Best α on this grid: ______

## On your own

**Table C — Tavi, later in the season (invented).** Grid {0.2, 0.25, 0.3} (classroom convention).

| Round t | Recorded S_t | F_t |
|---|---|---|
| 1 | 8 | 2 |
| 2 | 6.4 | 9 |
| 3 | 7.1 | 3 |
| 4 | 5.9 | — |

(a) Compute ε, ΔS and the ratio for rounds 1–3.

(b) Compute the SSE for each α on the grid.

(c) Which α fits best? In one sentence, say how decisive the choice is.

______________________________________________________________

______________________________________________________________

## Exit ticket

1. Two rounds (ε, ΔS): (2, 0.6), (−4, −1.0). SSE for α = 0.25: ______ SSE for α = 0.3: ______
2. Better fit on this grid: ______
3. Finish: *This estimate describes …, not …* ______________________________________
