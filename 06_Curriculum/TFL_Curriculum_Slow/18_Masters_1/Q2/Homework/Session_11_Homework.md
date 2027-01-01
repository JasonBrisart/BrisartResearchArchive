# Session 11 Homework — Adjustment and Selection in the Postal Sorter Data (PS-11)
**Master's Year 1** · Validity, Identification and Replication · **Quarter 2** · **about 90 minutes** · **10 points**

Name: ______  Date: ______

**Dataset PS-11** (Postal Sorter Task; a study team; invented). Two parts of one methods report.

**Part A — a simulated dataset with a known truth.** Arousal raises both rated intensity and persistence. Observed standardised slope of persistence on rated intensity: **.38**. Confounded portion produced by arousal: **.20**. Direct relation: **.18**. The team adjusts for a self-rated arousal item with reliability **.55**. Their summary: *After we controlled for arousal, intensity still predicted persistence, so arousal was controlled and the arousal-only account is excluded.*

**Part B — a selection dataset.** 120 cases crossing rated intensity (high or low) with content (practised parcel or novel parcel), 30 per cell, independent in the full sample. The team analyses only participants who mentioned the parcel when asked, after the session, which parcel they remembered. The chance of mentioning it:

| Chance of mentioning the parcel | Novel parcel | Practised parcel |
|---|---|---|
| Low intensity | .10 | .50 |
| High intensity | .50 | .90 |

Rule you need: "In a single-confounder linear classroom model, adjusting for a confounder measured with reliability r removes r × (the confounded portion); the remainder (1 − r) × portion is residual confounding."

## Task 1 — Residual confounding (3 points)

Compute what the adjustment removes, the adjusted slope and the residual confounding. Compare the adjusted slope with the direct relation.

## Task 2 — The selected cases (3 points)

Compute the expected number of selected cases in each cell, then P(practised | high intensity) and P(practised | low intensity) among the selected. Compare with the full sample and name what the selection did.

## Task 3 — Which selections are colliders? (2 points)

For each selection rule, say whether it is selection on a collider for intensity and practice, with a one-line reason: (i) analysing only parcels with sharp labels; (ii) analysing only participants who mentioned the parcel afterwards; (iii) analysing only participants whose session was not cut short by a timetable clash.

## Task 4 — Rewrite the summary (2 points)

Rewrite the team's Part A summary so it claims no more than the adjustment can show, and name the kind of design that would do what the summary claims.
