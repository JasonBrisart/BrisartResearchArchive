# Seminar 4 Homework — Yarrowdene Candidates
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Use Cards 1, 3 and 4 and the reading register (your Seminar 4 printout). Show your working for every value you compute.

**The Yarrowdene frost watch** (invented; not a summary of any published model). At each reading a grower checks the thermometer and the sky and calls whether X = 'frost forms before the next reading'. Cycles are numbered only. An audit of a Yarrowdene rendering lists three candidate points:

- (a) The belief prior operates across cycles rather than within a single one.
- (b) How strongly contradiction redirects the active simulation.
- (c) Whether the belief prior raises the revision threshold for belief-congruent simulations under ambiguity.

**Rendering Y-1** (every number a rendering convention)

| Format line | Rendering Y-1 |
|---|---|
| Integration rule | F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) |
| How a simulation is formed | a new simulation is formed at every cycle — under ambiguity (a(t) ≥ 0.6), (F(t−1) + 0.7) ÷ 2; under clear input, F(t−1); rounded to one decimal — and a carried simulation, if there is one, is Sim(t) in its place. At cycle 1 the simulation formed is given: 0.9, anticipating X |
| How E(t) is set | E(t) = the frost-risk rating the orchard schedule gives for cycle t |
| Persistence rule | carried into t + 1 if and only if E(t) ≥ 4; otherwise released |
| Fading rule | none beyond the schedule; a released simulation is not kept |
| Revision rule | after integration, if m(t) ≥ 0.5, the simulation's content becomes Input(t); the persistence rule then applies to the revised simulation |
| Belief-prior rule | belief value 0.7 (leaning to X), fixed; acts only when a(t) ≥ 0.6, on retrieval (Minfo(t) = 0.7; otherwise the record value 0.5) and on formation |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |
| Schedule | Input 0.8, 0.35, 0.4; frost-risk ratings 6, 6, 3 |

A simulation is *belief-congruent* here when it is on the belief's side: Sim > 0.5, since the belief leans to X.

## Task 1 — Classify the three points (3 points)

Give each point's status in the Core by the status test, with the section your reason rests on. Where a point is declared, say why no admissible witness can exist.

## Task 2 — The witness for point (c) (5 points)

Write Rendering Y-2: identical to Y-1 except that the belief prior enters the revision rule for belief-congruent simulations at ambiguous cycles. Trace Y-1 and Y-2 for the three cycles. Name the consequence on which they differ and the Constraint Sheet statements both satisfy.

| t | Input | a(t) | Minfo | Y-1: Sim, m(t), F(t), revised? | Y-2: Sim, m(t), F(t), revised? |
|---|---|---|---|---|---|
| 1 | 0.8 | | | | |
| 2 | 0.35 | | | | |
| 3 | 0.4 | | | | |

## Task 3 — Edition-indexed status of (c) (2 points)

Give the status of point (c) in the Core and in the Exploratory Edition, quoting the passage that decides the Exploratory's status.

## Optional, not scored — your project cluster

Choose the two underdetermined points from your cluster that your project's witnesses will use, and check that neither was worked in Seminars 1–4.
