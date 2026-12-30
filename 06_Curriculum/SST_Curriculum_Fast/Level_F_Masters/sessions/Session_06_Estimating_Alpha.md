# Level F - Session 6: Estimating α

**Duration:** 140 minutes of instruction + one 10-minute break (one 150-minute weekly meeting)

## Objective

Students fit a delta-rule model to simulated data, recover α, and demonstrate identifiability limits.

---

## 1. Frame - Simulated Data (10 min)

Use the explicitly invented deterministic calibration table below first. Hide its generating alpha during the fitting exercise. A noisy parameter-recovery exercise is an optional extension and must be labelled synthetic.

---

## 2. Build - Fitting (40 min)

Use the supplied deterministic calibration table as the first fitting exercise. Keep its generating alpha hidden in the student copy. Declare S0=4, f(S)=S, the feedback sequence, and the pre-feedback forecast column as the fitting target.

1. Choose candidate alpha values from 0 to 1 in .01 increments.
2. For each candidate, generate the forecast before each feedback using only earlier feedback.
3. Compare those forecasts with the supplied forecast targets using a stated loss, such as summed squared error.
4. Select the minimum-loss candidate and retain the full loss profile, not only the winner.
5. Reveal the generating value and check indexing before interpreting any parameter.

**Worked diagnostic:** using the current observed feedback as the current forecast leaks the answer into the prediction. Using the state after the update shifts the sequence by one trial. Neither is repaired by a better optimizer.

**Noise and uncertainty:** the supplied table is noise-free calibration, so recovery of .35 is a debugging check, not a confidence interval. A separate, explicitly synthetic recovery experiment must state where noise enters, the seed, repetition count, boundary handling, and all failed fits. A real study would additionally need a justified observation model.

**Decision:** if several parameter combinations yield the same forecast sequence, report the identifiable combination. Do not assign a psychological meaning to alpha that the data and model cannot separate from an unmeasured weight.

---

### Optional standard-library reference implementation

This is a deterministic calibration example for the declared scalar identity-mapping model. It is not a human dataset, a psychological parameter estimate, or a noisy uncertainty analysis. Use it to check trial indexing before a separately specified recovery exercise. Hide the generating rate and teacher output in the learner copy when appropriate.

```python
# Purpose: Check a deterministic scalar update and recover its generating rate.
# Communication / relationships: Standalone teaching example; no files or network.
# Settings / parameters: Identity mapping, initial state 4, grid step .01.
# Edge cases: Equal-length targets; no missing values; ties reported explicitly.
# Known limitations: Noise-free toy calibration is not an uncertainty estimate.
# Examples: Run this block to inspect the minimum-loss rate and loss profile.
from decimal import Decimal

D = Decimal
feedback = tuple(map(D, ("2", "5", "3", "6", "2", "4",
                         "1", "5", "3", "6", "4", "2")))

def forecasts(rate, values, initial=D("4")):
    state = initial
    result = []
    for observed in values:
        result.append(state)  # Prediction is saved BEFORE current feedback.
        state = state + rate * (observed - state)
    return tuple(result)

# Invented exact calibration targets; not measurements from participants.
target = forecasts(D(".35"), feedback)
profile = []
for step in range(101):
    rate = D(step) / D(100)
    predicted = forecasts(rate, feedback)
    loss = sum((a - b) ** 2 for a, b in zip(predicted, target))
    profile.append((rate, loss))
minimum = min(loss for rate, loss in profile)
winners = [rate for rate, loss in profile if loss == minimum]
print("Minimum-loss rates:", winners)
print("Loss:", minimum)
```

**Teacher check:** the exact grid includes .35, and the noise-free loss there is zero. Inspect the full `profile` before discussing uniqueness or information. A real recovery exercise must additionally specify noise location, seed, repetitions, missingness, and fitting failures; this code does not supply that evidence.

## 3. Contest - What Can't Be Recovered (30 min)

Add a weight term `S_(t+1) = S_t + α · w_t · ε_t` with w_t unmeasured.

**Show:** α and the mean of w are not separately identifiable. Only α·w̄ is.

Also: S_0 and α trade off in short series.

**Ask:**
> "C.3 hypothesizes trait anxiety correlates with α. If you estimate α·w̄, what have you correlated?"

---

## Break (10 min)

Required. Not counted in stage time.

---

## 4. Apply - Parameter Recovery Plan (55 min)

**Includes 40 minutes of supervised design lab:** after the activity below, students work on their own study design with instructor consultation. Each student leaves with one written revision to their design log.

Each student writes a parameter recovery check for their design: simulate with known values, fit, report recovery.


### Instructor activity resources

Use these resources within the existing activity block. Complete the required task stated above; use optional variants only if time permits. Keep teacher solutions separate from learner copies. Do not add these notes as another mandatory lesson stage.

### Parameter-recovery lab specification

Use the invented deterministic calibration series supplied in this session's numerical appendix before introducing noise. Fit alpha on a grid from 0 to 1 in steps of .01, using pre-feedback forecasts as the observed outcome. State the initial state and feedback sequence.

Then add explicitly synthetic measurement noise to forecasts, leaving the latent update rule unchanged. Repeat with fixed random seeds. Report recovery bias, spread, boundary estimates, and failed fits; do not report only the best run.

**Recovery diagnostic:** if a noise-free series generated at alpha=.35 is not recovered near .35, debug indexing before interpreting a psychological parameter. More sophisticated optimization will not fix a shifted trial index.

### Deterministic calibration data and key

These are invented, noise-free teaching values, not observations from people. Use the forecast-before column as the elicited-prediction target. S0=4, f(S)=S, alpha=.35. Fit before reading the stated generating value if using this as a blind exercise.

| Trial | Observed | Forecast before | Error | State after |
|---|---|---|---|---|
| 1 | 2.000000 | 4.000000 | -2.000000 | 3.300000 |
| 2 | 5.000000 | 3.300000 | 1.700000 | 3.895000 |
| 3 | 3.000000 | 3.895000 | -0.895000 | 3.581750 |
| 4 | 6.000000 | 3.581750 | 2.418250 | 4.428138 |
| 5 | 2.000000 | 4.428138 | -2.428138 | 3.578289 |
| 6 | 4.000000 | 3.578289 | 0.421711 | 3.725888 |
| 7 | 1.000000 | 3.725888 | -2.725888 | 2.771827 |
| 8 | 5.000000 | 2.771827 | 2.228173 | 3.551688 |
| 9 | 3.000000 | 3.551688 | -0.551688 | 3.358597 |
| 10 | 6.000000 | 3.358597 | 2.641403 | 4.283088 |
| 11 | 4.000000 | 4.283088 | -0.283088 | 4.184007 |
| 12 | 2.000000 | 4.184007 | -2.184007 | 3.419605 |

The noise-free grid search should recover .35. Rounded display values may create tiny residuals. A noisy recovery experiment is an optional learner-designed extension, not a supplied empirical dataset.

---

## 5. Propagate (5 min)

**Say:**
> "You can fit SST. Next session: can you beat its rival?"

---

## Instructor Notes

- First pivot. The Operationalization Examination follows.
- Provide a spreadsheet or R/Python template; the point is identifiability, not coding.

## Reading

Manuscript C.3.
