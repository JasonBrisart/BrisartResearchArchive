# Level E - Problem Set 1

**Assign after:** Session 4 · **Due:** Session 6 · **Points:** 25 · **Weight:** 6% of course grade

## Reminder
You are never graded on whether a prediction was correct, or on whether you conclude the framework is right. Use fictional cases only.

---

## Part 1 - Two Variable Systems (7 points)

**(a)** Complete the mapping table between the abstract's {S, R, E, F, A} and Appendix B's {S_t, F_t, F̂_t, ε_t, α}. Mark each row *maps*, *absent*, or *ambiguous*.

**(b)** Explain the notation collision involving the letter F.

---

## Part 2 - Iterating the Loop (10 points)

Declare: f(S) = S; 1-7 scale; S_0 = 2; F = 5, 5, 5, 2, 5, 5.

**(a)** Iterate six steps with α = 0.3 and α = 0.7. Show ε_t and S_t each step.

**(b)** Which run responds more to the single 2? Is that run "better"? Explain.

---

## Part 3 - Assumptions (8 points)

List four assumptions you made in Part 2 that the manuscript does not specify. For two of them, describe invented data where the assumption would make the model mislead.

---

## Scoring

| Part | Pts | Criteria |
|---|---|---|
| 1 | 7 | R and valence marked absent; α marked ambiguous; F collision stated precisely |
| 2 | 10 | Arithmetic correct; comparison avoids calling either α "better" without a criterion |
| 3 | 8 | Four genuine unspecified assumptions; two concrete failure scenarios |

## Instructor-only solution and calibration

Part 1: S maps; R is not explicit; environmental feedback probably maps to Appendix B F; abstract F means valence, not Appendix B feedback; A may be represented by alpha but its interpretation is ambiguous. Part 2: use the numerical appendix below for both alpha trajectories. Part 3: identity f, scalar state, common scale, fixed alpha, and complete sampling are declared choices.

Score the published part allocations, keeping arithmetic errors separate from inference errors. Accept a specific unresolved conclusion when the record cannot decide. Remove this section from the student copy.

### Numerical appendix: alpha=0.3

Invented exercise values; f(S)=S and S0=2. Values rounded only for display.

| Trial | Observed | Forecast before | Error | State after |
|---|---|---|---|---|
| 1 | 5.000000 | 2.000000 | 3.000000 | 2.900000 |
| 2 | 5.000000 | 2.900000 | 2.100000 | 3.530000 |
| 3 | 5.000000 | 3.530000 | 1.470000 | 3.971000 |
| 4 | 2.000000 | 3.971000 | -1.971000 | 3.379700 |
| 5 | 5.000000 | 3.379700 | 1.620300 | 3.865790 |
| 6 | 5.000000 | 3.865790 | 1.134210 | 4.206053 |

### Numerical appendix: alpha=0.7

Invented exercise values; f(S)=S and S0=2. Values rounded only for display.

| Trial | Observed | Forecast before | Error | State after |
|---|---|---|---|---|
| 1 | 5.000000 | 2.000000 | 3.000000 | 4.100000 |
| 2 | 5.000000 | 4.100000 | 0.900000 | 4.730000 |
| 3 | 5.000000 | 4.730000 | 0.270000 | 4.919000 |
| 4 | 2.000000 | 4.919000 | -2.919000 | 2.875700 |
| 5 | 5.000000 | 2.875700 | 2.124300 | 4.362710 |
| 6 | 5.000000 | 4.362710 | 0.637290 | 4.808813 |

## Grade Bands (shared standard)

| Points | Band |
|---|---|
| 22-25 | Secure (85% and above) |
| 17-21 | Developing (65-84%) |
| 12-16 | Emerging (45-64%) |
| 0-11 | Not yet (below 45%): reteach, then reassess with a new case |

A failed gate requirement overrides the band. Bands are instructional conventions, not validated cut scores.
