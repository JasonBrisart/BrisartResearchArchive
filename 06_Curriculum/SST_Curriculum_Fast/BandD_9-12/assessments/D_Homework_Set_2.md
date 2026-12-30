# Band D - Homework Set 2: Update Rule

**Assign after:** Day 4 · **Due:** Day 6 · **Time:** 30 minutes · **Points:** 20 · **Weight:** 4% of band grade

**Use invented data only.**

---

**Name:** ______________________

---

For both numerical traces, declare f(S)=S and use the same compatible scalar scale.

**1.** Iterate 6 steps with α = 0.3, S_0 = 2, F = 4,4,1,4,4,4.

---

**2.** Repeat with α = 0.9. Plot both.

---

**3.** Which assumption would you relax first, and why?

## Teacher-only checking notes

Carry the state after each row into the next row. For S0=2 and alpha=.3 with F1=4, the first state is 2.6; with alpha=.9 it is 3.8. A comparison needs the same feedback sequence.

Award credit for correct computation and a defensible argument, not agreement with SST. Preserve a learner's first calculation, identify the specific error, and use a changed sequence for recovery.

## Item-level scoring and teacher anchors

| Item | Points | Observable evidence |
|---|---:|---|
| 1 | 8 | Six updates formed correctly (6), initial state (1), correct carry-forward (1). |
| 2 | 8 | Second six-step trace (6), both trajectories plotted on labelled common axes (2). |
| 3 | 4 | Names an assumption (1), reason tied to this task (2), consequence of relaxing it (1). |

### Teacher-only response anchors

**Item 1:** Use the complete teacher table below. Preserve method credit after an early slip.

**Item 2:** The larger rate responds more to each feedback; it is not automatically better.

**Item 3:** Changing f or sampling requires a new specified model, not just a different label.

**Recovery:** identify the failed distinction, demonstrate one different case, then reassess a new case without the worked answer visible. Use error-carried-forward credit for numerical sequences. Keep teacher anchors out of student copies.

## Teacher-only complete numerical traces

Invented exercise values, f(S)=S, S0=2. Compute with full precision; round only for display.

### Alpha=.3

| Trial | Observed | Forecast before | Error | State after |
|---|---|---|---|---|
| 1 | 4 | 2 | 2 | 2.6 |
| 2 | 4 | 2.6 | 1.4 | 3.02 |
| 3 | 1 | 3.02 | -2.02 | 2.414 |
| 4 | 4 | 2.414 | 1.586 | 2.8898 |
| 5 | 4 | 2.8898 | 1.1102 | 3.22286 |
| 6 | 4 | 3.22286 | 0.77714 | 3.456002 |

### Alpha=.9

| Trial | Observed | Forecast before | Error | State after |
|---|---|---|---|---|
| 1 | 4 | 2 | 2 | 3.8 |
| 2 | 4 | 3.8 | 0.2 | 3.98 |
| 3 | 1 | 3.98 | -2.98 | 1.298 |
| 4 | 4 | 1.298 | 2.702 | 3.7298 |
| 5 | 4 | 3.7298 | 0.2702 | 3.97298 |
| 6 | 4 | 3.97298 | 0.02702 | 3.997298 |

## Grade Bands (shared standard)

| Points | Band |
|---|---|
| 17-20 | Secure (85% and above) |
| 13-16 | Developing (65-84%) |
| 9-12 | Emerging (45-64%) |
| 0-8 | Not yet (below 45%): reteach, then reassess with a new case |

A failed gate requirement overrides the band. Bands are instructional conventions, not validated cut scores.
