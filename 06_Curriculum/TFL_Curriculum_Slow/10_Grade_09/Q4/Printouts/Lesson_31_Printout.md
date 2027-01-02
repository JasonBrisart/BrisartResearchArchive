# Lesson 31 Printout — Practice Final
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Invented student Kit writes about Rhodri, an invented boatman at the Harbour Town slipway: ‘Under weights (0.2, 0.3, 0.5), Rhodri's F is 5.6, so TFL says his simulation dominates.’ (Input 3, Minfo 5, Sim 7.) Find two errors.

1. ______________________________________________________________________________
2. ______________________________________________________________________________

## Key idea

- Marks are earned **element by element**.
- **Error carried forward:** a slip costs the step where it happens; correct later steps from your own value still score.
- A **bounded conclusion** says what was shown, under which conventions, and what was not shown.
- Restating a lesson earns nothing. Agreeing with TFL earns nothing.

## Worked example — marking a trace with an early error

Weights (0.4, 0.4, 0.2), Sim(1) = 5, θ = 5 (classroom conventions); rows (Input, Minfo, E): (3, 6, 6), (7, 6, 2), (8, 5, 6). 2 points per cycle.

| Cycle | Answer given | Correct | Marking |
|---|---|---|---|
| 1 | F 4.6, persist, Sim(2) = 5 | Same | 2 / 2 |
| 2 | F 6.2, persist, Sim(3) = 5 | F 6.2, release, Sim(3) = 6 | 1 / 2 |
| 3 | F = 3.2 + 2.0 + 1.0 = 6.2, persist | 6.4 | 2 / 2 (carried forward from Sim(3) = 5) |

**Not an answer:** asked to compute F, writing out the integration relation earns 0.

## Practice — planning the paper (together)

17 points in 17 minutes = one point a minute, the final's pace. Items 1–2 by minute 5 · item 3 by minute 9 · item 4 by minute 12 · items 5–6 by minute 17. Stuck for a minute? Move on.

## On your own — practice paper (17 minutes, 17 practice points, not scored)

All weights, thresholds and scales are classroom conventions, not manuscript values. Rules T1–T3 apply: T1 F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t), E(t) never appears; T2 if E(t) ≥ 5, Sim(t+1) = Sim(t), otherwise Sim(t+1) = F(t) rounded (halves up); T3 no other term.

**Passage strip (practice).** Where an item asks for a passage, give its letter. Not every passage is needed.
- **A** — Core 2.5: "Affective state is deliberately absent from this relation."
- **B** — Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window."
- **C** — Core 3.3: "These dimensions clarify the model's internal organization rather than adding new stages to it."
- **D** — Core 4.6: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."
- **E** — Core 5.4, on what TFL covers: "nor does it on its own explain large-scale network transitions, long-term memory consolidation, identity formation, narrative construction, developmental trajectories, collective cognition, or the full richness of emotional experience"

**Noor** (invented) watches the school-garden rain gauge. Scale: 0 = "no rain in the next minute", 10 = "rain arrives now".

**P1.** Give the role of each card: (a) dark cloud overhead now; (b) Noor recalls that yesterday afternoon's dark cloud brought rain within the hour; (c) how intensely the moment registers. Is (c) an argument of integration? Give the passage letter that settles it. *(2 practice points)*

**P2.** Input 3, Minfo 9, Sim 4, weights (0.5, 0.3, 0.2). Give the three contributions and F. Name the dominant contribution, and explain why ‘w1 is largest, so Input dominates’ is wrong. *(3 practice points)*

**P3.** Trace two cycles. Weights (0.5, 0.3, 0.2), Sim(1) = 4, θ = 5. *(4 practice points)*

| Cycle | Input(t) | Minfo(t) | E(t) | F(t) | Persist / release | Sim(t+1) |
|---|---|---|---|---|---|---|
| 1 | 2 | 6 | 6 | | | |
| 2 | 6 | 6 | 4 | | | |

**Ivo** (invented) waits for a museum clock's hour chime. Scale: 0 = "the chime is certainly not sounding now", 10 = "certainly sounding now".

**P4.** Two records, same fixed weights adding to 1: A (Input 8, Minfo 2, Sim 6, F 5.4) and B (Input 4, Minfo 6, Sim 2, F 3.8). Find w1, w2, w3 and check record A. *(3 practice points)*

**P5.** Denial, scope exclusion or silence? Give the passage letter where there is one. (a) ‘A cycle lasts 200 ms.’ (b) ‘Affect is an argument of integration.’ (c) ‘TFL explains collective cognition.’ *(3 practice points)*

**P6.** Proposal for Ivo's model: ‘code E(t) on 0–5 instead of 0–10, and keep θ = 5.’ Say whether it is permitted (passage letter and phrase), then what it does to persistence decisions, ending in a bounded conclusion. *(2 practice points)*

## Marking (P1–P2 at the end of the Workshop, P3–P6 in the Discussion) and routing (Exit)

| Item | My points | Lost element(s) | Pattern |
|---|---|---|---|
| P1 | /2 | | |
| P2 | /3 | | |
| P3 | /4 | | |
| P4 | /3 | | |
| P5 | /3 | | |
| P6 | /2 | | |

**Routing table** (routines are in Reteaching.md in Student_Activities)

| Pattern | Routine | Re-attempt |
|---|---|---|
| Affect put inside integration, or E(t) added in a trace | M1 — Bracket check | R1 |
| A classroom number called the Core's | M2 — Three-column sort | R2 |
| Dominance judged by the largest weight | M3 — Contribution table | R3 |
| One record treated as enough | M6 — Two weight sets, one record | R4 |
| Silence read as denial or exclusion | M8 — Three-way sort | R5 |
| Conclusion about a person, or unbounded | M7 — Headline rewrite | R6 |

**Re-attempt items** (circle one in the Exit; do it before the homework tasks)
- **R1.** List the arguments of `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` and say what E(t) does instead.
- **R2.** Core or classroom convention? (a) θ = 5. (b) Persistence of Sim(t) into the next cycle depends on E(t).
- **R3.** Input 1, Minfo 8, Sim 2, weights (0.6, 0.2, 0.2): contributions, F, dominant contribution.
- **R4.** Record (Input 9, Minfo 1, Sim 5, F 5.0). Show that weights (0.3, 0.3, 0.4) and (0.5, 0.5, 0) both fit. What follows?
- **R5.** ‘TFL prescribes clinical protocols.’ Denial, scope exclusion or silence?
- **R6.** Rewrite as a bounded conclusion: ‘The trace proves Noor expects rain.’

## Exit ticket

1. Routing table filled. My two priority routines: ______________________ and ______________________ · Re-attempt item circled: R___
2. True or false: on the final, a wrong Sim(3) means every later value in the trace scores 0. ______
