# Lesson 17 Printout — Five Dimensions, One Model
**Grade 9** · The Formal System · **Quarter 3** · **50 minutes**

Name: ______________________  Date: ______________

## 1. Opening problem

**Our rules card** (every number and rule here is a classroom convention, not a manuscript value)

| Code | Rule |
|---|---|
| C1 | Input(t), Minfo(t), Sim(t) and F(t) are coded 0–10 (Harbour Town: 0 = ‘the ferry is certainly not leaving now’, 10 = ‘the ferry is certainly leaving now’). E(t) has its own 0–10 scale. |
| C2 | F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t); weights at least 0, adding to 1, fixed for a run |
| C3 | Persistence threshold θ = 5: if E(t) ≥ 5, Sim(t+1) = Sim(t) |
| C4 | Release: if E(t) < 5, Sim(t+1) = F(t) rounded to the nearest whole number (halves round up) |
| T1 | Integration by C2 only; E(t) never appears in F(t) |
| T2 | Persistence and release by C3 and C4 |
| T3 | No other term may be added |

**Core 2.5, first paragraph (exact text)**

> TFL is governed by a minimal parameter structure. Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation. Together, these define the controllable dimensions of the model without introducing new components.

Does our rules card cover all of the "controllable dimensions"? Circle: **yes / no**. One reason:

______________________________________________________________________

## 2. Key idea

**Core 2.5, second paragraph (exact text)**

> Taken together, these dimensions include relative influence in integration, a persistence boundary for simulation carry-over, conditions of fading, conditions of revision, and a belief-based constraint on retrieval and simulation under ambiguity.

**Core 3.3 (exact text, part)**

> Three interpretive dimensions are especially important for understanding how the loop unfolds: the point at which affective support is sufficient to carry a simulation forward, the pace at which unsupported continuity diminishes across windows, and the degree to which contradiction redirects the loop toward revision or release. These dimensions clarify the model's internal organization rather than adding new stages to it.

**parameter** — One of the controllable dimensions the Core lists in 2.5: relative integration weights, persistence threshold, conditions of fading, conditions of revision, belief-based constraint.

The Core gives **no value** for any parameter. A model card **audits** well when you can say, for each rule, which dimension it sets (or "none"), and which dimensions no rule sets.

## 3. Worked example — auditing our own card

| Rule | Dimension it sets | Reason |
|---|---|---|
| C2 weights | Relative integration weights | Sets how strongly each integration input contributes |
| C3 θ = 5 | Persistence threshold | Decides whether Sim(t) stays active into the next cycle |
| C4 release | None on its own | Says what replaces a released simulation; triggered by E(t), not by contradiction |
| C1 scale | None | Coding label (Core 4.6) |
| Halves round up | None | Calculation convention |

**No rule sets:** conditions of fading · conditions of revision · belief-based constraint.

## 4. Practice — the Quay Group card

All values are classroom conventions.

| Rule | Quay Group card | Dimension it sets, or "none" | Reason |
|---|---|---|---|
| Q1 | F(t) = 0.4·Input(t) + 0.4·Minfo(t) + 0.2·Sim(t) | | |
| Q2 | θ = 6: if E(t) ≥ 6, Sim(t+1) = Sim(t) | | |
| Q3 | If a harbour notice contradicts the departure expectation, Sim(t+1) is lowered by 3 points | | |
| Q4 | Results are shown to one decimal place | | |
| Q5 | With no reinforcement, E(t+1) = E(t) − 2 | | |
| Q6 | A ‘harbour atmosphere’ number from 0 to 10 is added to F(t) | | |

Frames: ‘Rule ___ sets ___ because Core 2.5 says it '___'.’ · ‘Rule ___ sets no dimension because ___.’

Dimension(s) no Quay Group rule sets: ___________________________

## 5. On your own — the Lantern Group card

All values are classroom conventions.

| Rule | Lantern Group card | Dimension it sets, or "none" | Reason |
|---|---|---|---|
| L1 | F(t) = 0.2·Input(t) + 0.5·Minfo(t) + 0.3·Sim(t) | | |
| L2 | When Input(t) is between 4 and 6 (an ambiguous horn), Minfo(t) is taken only from mornings that fit the long-held view that Harbour Town ferries are punctual | | |
| L3 | θ = 4 | | |
| L4 | All values are coded 0–100 instead of 0–10 | | |
| L5 | E(t) × 0.1 is added to w1 each cycle | | |

Dimension(s) no Lantern Group rule sets: ___________________________

One of these rules contradicts a Core sentence. Which, and which sentence? ___________________________

## 6. Exit ticket

1. Name the five dimensions Core 2.5 lists.
   ______________________________________________________________________
2. Rule: ‘halves round up’. Which dimension, if any? ______________________
3. Rule: ‘with no reinforcement, E(t) falls by 1 each cycle’. Which dimension? ______________________
