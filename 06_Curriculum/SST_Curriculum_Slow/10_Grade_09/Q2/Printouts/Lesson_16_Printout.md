# Lesson 16 Printout — The Same Arithmetic Elsewhere
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

| t | ? | ? | ? | ? | ? | ? |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |

Without the headings, could you tell whether this table is about a radio host, a bakery or a thermostat? Why?

______________________________________________

## Key idea

- **fit** — A model fits a record when its computed predictions come close to the record's observed values; fit alone does not show which mechanism produced the record.

S_{t+1} = S_t + α·ε_t corrects a forecast by a fraction of its last error. The arithmetic is not about people. The meaning of S_t as an "Internal identity simulation at time t" (SST Appendix B.1) is something SST adds.

SST 6.0 claims: "identity coherence can be measured by tracking emotional prediction accuracy, feedback congruence, and simulation stability across contexts". This is a claim in the manuscript, not a reported result.

Two questions for every fitting table: **What does the fit show? What would be equally true if the record came from a bakery?**

## Worked example

Marrow Lane Bakery (invented). Plan 40 seeded loaves for day 1; customers ask for 52 every day; next plan = plan + 0.5 × shortfall.

| Symbol | Pell's record | Marrow Lane Bakery | Brightwater weather station |
|---|---|---|---|
| S_t | internal identity simulation (SST Appendix B.1) | loaves planned for day t | |
| F̂_t | predicted feedback, = S_t under f(S) = S | loaves forecast, = plan | |
| F_t | archivist's feedback code | loaves customers asked for | |
| ε_t | feedback minus prediction | demand minus forecast | |
| α | 0.5 (classroom convention, not a manuscript value) | 0.5 (manager's rule) | |

| t (day) | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 40 | 40 | 52 | 12 | 6 | 46 |
| 2 | 46 | 46 | 52 | 6 | 3 | 49 |
| 3 | 49 | 49 | 52 | 3 | 1.5 | 50.5 |
| 4 | 50.5 | 50.5 | 52 | 1.5 | 0.75 | 51.25 |

**Not this:** "The forecasts fit demand so well that the manager's plan clearly has a personality that learns what customers think of it."

## Practice

Brightwater weather station (invented). Day 1 forecast high: 10 °C. Observed highs: 18, 18, 18, 14 °C. Next forecast = forecast + 0.5 × (observed − forecast). First fill the weather column of the relabelling table above.

| t (day) | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 10 | | 18 | | | |
| 2 | | | 18 | | | |
| 3 | | | 18 | | | |
| 4 | | | 14 | | | |

Frame: "While the observed high stayed at ___, the error ___. When it changed at day ___, the error ___."

## On your own

Pell's Run 1 (Lesson 14), for comparison:

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 2 | 2 | 0 | −2 | −1 | 1 |
| 2 | 1 | 1 | 0 | −1 | −0.5 | 0.5 |
| 3 | 0.5 | 0.5 | 1 | 0.5 | 0.25 | 0.75 |
| 4 | 0.75 | 0.75 | 1 | 0.25 | 0.125 | 0.875 |
| 5 | 0.875 | 0.875 | 1 | 0.125 | 0.0625 | 0.9375 |

(a) For Pell, the bakery and the weather station, list the errors and say what happens to their size while the observed value stays the same.

| Table | Errors | While the observed value holds, the size … |
|---|---|---|
| Pell | | |
| Bakery | | |
| Weather | | |

(b) "The fit of Pell's table shows ______________________. It does not show ______________________, because ______________________."

(c) Name one thing true of Pell's record and not of the bakery's that SST would need in order to say Pell's table is about an identity simulation.

______________________________________________

## Exit ticket

1. Marrow Lane, rye loaf: plan 20, demand 28 each day, α = 0.5. Forecast for day 2: ___ Day 3: ___
2. Which does a well-fitting B.2 table on Pell's record show? (A) The rule's predictions moved toward the codes under our conventions. (B) Pell has an internal identity simulation. ___
3. In the bakery table, what does S_t stand for? ______________
