# Session 11 Printout — What Control Cannot Do
**Master's Year 1** · Validity, Identification and Replication · **Quarter 2** · **100 minutes**

Name: ______  Date: ______

## Opening problem (Reading Check)

Preparation question (Core 4.5, second sentence): what does 'attributable to' require that a covariate cannot give?

______________________________________________________________

An abstract: *Halden's observational Orchard Gate study found that rated intensity predicts persistence runs (slope .45). After controlling for self-rated arousal, the slope remains substantial (.27), ruling out the arousal-only account.* Write the one question you would ask before accepting 'ruling out'.

______________________________________________________________

## Key idea

Core 4.5: the phenomena must "remain attributable to the interaction of simulation continuity, affective persistence, and belief-constrained retrieval rather than to these simpler alternatives." Core 4.6: the account "does not fix a single observational scheme, exclusion logic, or comparison procedure."

- **Residual confounding**: the part of a confounder's influence left after adjusting for an imperfect measure of it.
- **Collider (selection) bias**: an association created by selecting cases on an outcome that two causes both affect.

**Convention 9 card:** "In a single-confounder linear classroom model, adjusting for a confounder measured with reliability r removes r × (the confounded portion); the remainder (1 − r) × portion is residual confounding."

## Worked example, part 1 — Study OG-S (invented)

Dr Elias Fenmore, Halden Methods Unit. A simulated Orchard Gate dataset (400 simulated participants) built with a known truth. Arousal raises both rated intensity and persistence. Observed standardised slope of persistence on rated intensity: **.45**; confounded portion produced by arousal: **.30**; direct relation: **.15**. Reliability of the arousal rating: **.60**.

| Quantity | Working | Value |
|---|---|---|
| Removed by adjusting for the arousal rating | | |
| Adjusted slope | | |
| Residual confounding | | |
| Check: adjusted slope = direct + residual | | |

Which rows could a real study, without a simulated truth, not compute? Why?

______________________________________________________________

## Worked example, part 2 — Study OG-C (invented)

200 Orchard Gate cases crossing rated intensity (high or low) with uncertainty about the row (high or low), 50 per cell, independent in the full sample. In this constructed example a case is 'persistent' (persistence run of 3 or more, strict rule; the threshold is a study convention) whenever intensity or uncertainty is high.

| Full sample | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | 50 | 50 | |
| Intensity low | 50 | 50 | |

| Persistent cases only | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | | | |
| Intensity low | | | |

The association among persistent cases, in one sentence:

______________________________________________________________

## Non-example

Same 200 OG-C cases. The team keeps only cases in which the participant later reported the view as foggy. The report depends on uncertainty alone: 80% of high-uncertainty cases and 30% of low-uncertainty cases report fog, at either intensity.

| Fog-report cases only | Uncertainty high | Uncertainty low | P(uncertainty high) |
|---|---|---|---|
| Intensity high | 40 | 15 | 40/55 = .73 |
| Intensity low | 40 | 15 | 40/55 = .73 |

What feature of this selection variable keeps it from creating an association?

______________________________________________________________

## On your own — Studies OG-S2 and OG-C2 (invented)

**OG-S2.** A second simulated dataset: observed slope **.52**; confounded portion through arousal **.36**; direct relation **.16**; arousal measured by a composite with reliability **.75**. Compute what adjustment removes, the adjusted slope and the residual confounding. Does the more reliable measure solve the problem?

**OG-C2.** 160 cases crossing intensity (high or low) with content (practised scene or novel scene), 40 per cell, independent in the full sample. Chance that a case is persistent:

| Chance of being persistent | Novel scene | Practised scene |
|---|---|---|
| Low intensity | .20 | .60 |
| High intensity | .60 | .90 |

(a) Expected number of persistent cases in each cell:

| Persistent cases (expected) | Novel scene | Practised scene |
|---|---|---|
| Low intensity | | |
| High intensity | | |

(b) Among persistent cases: P(practised | high intensity) = ______ ; P(practised | low intensity) = ______

(c) What might a team studying persistent cases only wrongly conclude about the habit-based account?

## Exit ticket

1. Observed slope .36, confounded portion .24, covariate reliability .50. Compute the amount removed, the adjusted slope and the residual confounding.
2. A study keeps only participants whose probes named their prediction at least twice. Is this selection on a collider for intensity and arousal? Why?
3. In one sentence: what can a manipulation with a manipulation check do that a covariate cannot?
