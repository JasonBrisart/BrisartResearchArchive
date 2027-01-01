# Lesson 5 Printout — Small Alpha, Large Alpha
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Two invented section leaders both start at state 4 and get the same three rehearsals: warmth 8, then 0 (the section ignores them completely), then 8. Leader A uses α = 0.25, Leader B uses α = 0.75. Sketch both paths without calculating.

```
Warmth 10 |
        8 |
        6 |
        4 | *
        2 |
        0 |______________________________
            start   round 1   round 2   round 3
```

## Key idea

- **volatility**: mean absolute update per round over a declared stretch of rounds (classroom convention C12). Volatility = (|ΔS_1| + … + |ΔS_n|) ÷ n.

SST Appendix C.3 (a proposed study; no results are reported) hypothesises higher α "leading to faster and more volatile simulation updates".

Conventions (classroom, not manuscript values): warmth 0–10; f(S) = S.

## Worked example — Tavi, F = 8, 0, 8, S_1 = 4

α = 0.25:

| Round | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 4 | 4 | 1 | 5 |
| 2 | 5 | −5 | −1.25 | 3.75 |
| 3 | 3.75 | 4.25 | 1.0625 | 4.8125 |

Volatility = 3.3125 ÷ 3 ≈ 1.10

α = 0.75:

| Round | S_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|
| 1 | 4 | 4 | 3 | 7 |
| 2 | 7 | −7 | −5.25 | 1.75 |
| 3 | 1.75 | 6.25 | 4.6875 | 6.4375 |

Volatility = 12.9375 ÷ 3 = 4.3125

A larger α always gives larger updates on the same record, because ΔS = α·ε. Matching C.3's wording this way is built in, not evidence.

## Practice — S_1 = 5, F = 9 then 1

| α | Round 1: ε, ΔS | S_2 | Round 2: ε, ΔS | S_3 | Volatility |
|---|---|---|---|---|---|
| 0.25 | 4, 1 | | | | |
| 0.75 | 4, 3 | | | | |

The larger α ends nearer to the last feedback (1) because __________________, and its volatility is ______ times as large.

## On your own — S_1 = 3, F = 7, 3, 7

| α | S_2 | S_3 | S_4 | \|ΔS\| values | Volatility |
|---|---|---|---|---|---|
| 0.2 | | | | | |
| 0.8 | | | | | |

Compare the two paths after round 2 (S_3): ___________________________________________

## Exit ticket

1. S_1 = 6, F = 10 then 2, α = 0.5. S_2 = ____  S_3 = ____  volatility = ____
2. Which α gives volatility 0 on any record? ____
