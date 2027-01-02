# Seminar 10 Homework — The Harrowden Sketch
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **about 2 hours** · **10 points**

Name: ______  Date: ______

The Harrowden sketch is a novelty-decay account invented for this course. It is not a summary of any published theory. It is written, as Card 10 requires, on a TFL background rendering. Every number below is a rendering convention. Cycles are numbered only. Cards 3, 6 and 10 and the reading register are on your Seminar 10 printout.

**The Harrowden background** (a mountain-hut warden's snow call; X = 'snow falls before the next reading'):

| Rule | Harrowden background |
|---|---|
| Integration | F(t) = 0.6·Input(t) + 0.2·Minfo(t) + 0.2·Sim(t) |
| Formation | The task cue forms the simulation under test at t = 1. When no simulation is active, a new one forms: under ambiguity (a(t) ≥ 0.6), (Input(t) + 0.7) ÷ 2, rounded to one decimal; under clear input, Input(t) rounded to one decimal |
| How E(t) is set | E(t) = the stake value, in points, attached to the outcome the active simulation anticipates |
| Persistence | the active simulation persists into t + 1 iff E(t) ≥ 5, keeping its content |
| Fading | none beyond the persistence rule |
| Revision | if m(t) ≥ 0.5 the simulation is revised: its content becomes Input(t) |
| Belief prior | value 0.7 favouring X; acts only when a(t) ≥ 0.6: retrieval returns Minfo(t) = 0.7 (otherwise the record value 0.5), and formation uses it as above |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |

**The Harrowden sketch** = the background with two rules replaced. (1) A content is active at cycle t iff its novelty n(t) ≥ 0.5. Novelty is 1.0 on the cycle the content forms, and after each cycle on which the content is active it falls by 0.2. There is no affect variable. (2) When a cycle's input contradicts the active content (m(t) ≥ 0.5), the content is kept unchanged and its novelty is reset to 1.0 instead of falling.

**Design for Task 2.** A simulation for X at 0.8 forms at cycle 1 (stake 6). Input: 0.8 at cycle 1; at cycle 2 either 0.8 (condition N, no contradiction) or 0.2 (condition C, m = 0.6); 0.5 on cycles 3–6. Record on each cycle whether the original content is active.

## Task 1 (3 points)

Is the Harrowden sketch an admissible TFL rendering? Give the Constraint Sheet statements it breaks, count the forbidden changes under the counting note, and give its relation to TFL (nested, adjacent or disjoint).

## Task 2 (4 points)

State a discriminating consequence between TFL and the Harrowden sketch, with the premise it needs (or 'none'). Then use the design above: give the cycles on which the original content is active in conditions N and C, for the Harrowden sketch and for the Harrowden background. Say what the design shows.

## Task 3 (3 points)

Is there an admissible TFL rendering that reproduces the Harrowden sketch exactly in designs that contain no contradicting input? If so, write the rules that differ from the background, trace it for condition N, and name the premise about TFL that the match depends on. If not, say why.

*Optional, not scored:* for your project, write the Lanreath model as a rival specification on a TFL background, and count its changes.
