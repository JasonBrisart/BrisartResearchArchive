# Seminar 8 Printout — Ranking by What Rests on Them
**Doctoral Year 1** · Specification Audit · **Quarter 2** · **3 hours**

Name: ______  Date: ______

## Opening problem

Preparation question (bring your answers): for each point in the Treharne matrix, write the background setting and the alternative in one line each.

In class: what would you need to know to decide a single cell of the matrix?

## Key idea

Fix a **background rendering** (every point not under test keeps its background setting) and a consequence list. A **dependency mark** goes on point P and consequence C when changing only P's setting changes C's status (holds, fails, vacuous, judged by Card 6's check table). A point's **dependency count** is its number of marks. The **load-bearing point** is the point or points with the highest count; an **idle point** is an open or underdetermined point with a count of zero. All of this is for the stated list and background, and equal counts share a rank.

A change to or from vacuous is a mark. A cell decided by a trace in which two things changed is not a mark. Status (open, underdetermined) and weight (the count) are different questions.

## The Treharne sheet

*Invented for this course; the background rendering and matrix are by Dr Nadira Treharne.*

**The task.** The ferry-slip call: X = 'the ferry docks at the next bell'. Input(t) runs from 0.1 to 0.9 in steps of 0.1. For a stored simulation, the task sheet supplies a cue overlap o(t) between 0 and 1 on each later cycle. Cycles are numbered only. Every number is a rendering convention.

**The Treharne background rendering**

| Element | Rule |
|---|---|
| Integration rule | F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) |
| Belief-prior rule | value 0.7, favouring X; graded engagement: Minfo(t) = 0.5 + a(t) × (0.7 − 0.5) |
| How a simulation is formed | when none persists into cycle t: F(t−1) + a(t) × (0.7 − F(t−1)) ÷ 2, rounded to one decimal, halves up |
| How E(t) is set | the stake value attached to the simulated outcome (content-tied), from the stake schedule |
| Persistence rule | the active simulation persists into t + 1 iff E(t) ≥ 4, keeping its content |
| Fading rule | none beyond the schedule |
| Confirmation (P-i) | plays no part |
| Persisting and new simulations (P-ii) | a persisting simulation replaces formation |
| Revision or release (P-iii) | if m(t) ≥ 0.5: revised to Input(t) (one decimal) at the end of cycle t when E(t) ≥ 4; otherwise released |
| Store (P-iv) | a released simulation is kept with its intensity tag (the highest E(t) it had while active) and re-enters, as the active simulation, on a later cycle when o(t) ≥ 0.6 and its tag ≥ 4 |
| What sets E(t) (P-v) | as above: content-tied stakes |
| Readout | X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5 |

**The five alternative settings** (each changes only its own point)

| Point | Alternative setting |
|---|---|
| P-i | a simulation confirmed at t (m(t) ≤ 0.1) does not persist into t + 1; it is stored like a released simulation |
| P-ii | a new simulation is formed every cycle; while one persists, Sim(t) = the average of the persisting simulation and the new one (the persisting simulation keeps its own content) |
| P-iii | if m(t) ≥ 0.5, the simulation is always released |
| P-iv | nothing is stored; a released simulation is gone |
| P-v | E(t) = 10 × a(t) |

**Treharne's draft matrix** (● marked, · unmarked; list: CL1, CL2, CL3, CL6, CL7, CL8)

| Point | CL1 | CL2 | CL3 | CL6 | CL7 | CL8 | Her count |
|---|---|---|---|---|---|---|---|
| P-i | ● | · | ● | · | · | · | 2 |
| P-ii | · | ● | · | · | · | · | 1 |
| P-iii | · | · | ● | · | · | · | 1 |
| P-iv | · | · | · | · | ● | ● | 2 |
| P-v | · | · | · | · | · | ● | 1 |

Her closing line: 'Ranking by importance: P-iii first, since contradiction is discussed in Core 1.0, 2.5, 3.1, 3.3, 3.4, 4.1 and 4.2; P-i last, since the Core never discusses confirmation.'

## Worked example

**P-v × CL1.** A simulation at 0.8 is formed at t = 1; Input(t) = 0.6 on cycles 1–4 (a(t) = 0.8, m(t) = 0.2), Minfo(t) = 0.66, F(t) = 0.66 (X).

| Setting | Stakes | E(t) on cycles 1–4 | Run | CL1 in this case |
|---|---|---|---|---|
| Background | 6, 6, 6, 6 | 6 | 4 | passes |
| Background | 2, 2, 2, 2 | 2 | 1 | |
| P-v | 6, 6, 6, 6 | 8 | 4 | support cannot change at fixed ambiguity |
| P-v | 2, 2, 2, 2 | 8 | 4 | |

Holds → vacuous: **marked**.

**P-ii × CL2.** Input(t) = 0.5, a(t) = 1.0, Minfo(t) = 0.70, persisting simulation at 0.8.

| Setting | Sim(t), persisting version | F(t), persisting | F(t), no-lean (0.5) | Drift | CL2 |
|---|---|---|---|---|---|
| Background | 0.8 | 0.62 | 0.56 | +0.06 | holds |
| P-ii | 0.65 | 0.59 | 0.56 | +0.03 | holds |

Holds → holds: **no mark**.

**Not a ranking:** Treharne's closing line ranks by how often the manuscripts discuss a topic, not by what rests on the point.

## Practice

**Row P-iii.** A simulation at 0.8 (X) formed at t = 1; Input(t) = 0.7, 0.2, 0.3. Compute F(t) and decide what happens at each cycle.

| Setting | Stakes | Cycle 1 | Cycle 2 | Cycle 3 |
|---|---|---|---|---|
| Background | 6, 6, 6 | | | |
| P-iii | 6, 6, 6 | | | |
| Background | 6, 3, 3 | | | |
| P-iii | 6, 3, 3 | | | |

Then decide the six cells of row P-iii: CL1 ___ CL2 ___ CL3 ___ CL6 ___ CL7 ___ CL8 ___ Count ___

**Row P-iv.** A simulation at 0.8 (X) formed at t = 1; Input(t) = 0.7, 0.7, 0.7, 0.5, 0.5, 0.6; stakes 6, 6, 2, 2, 2, 2; o(6) = 0.7. Also run: the same with stakes 2 from the start; and the original with o(6) = 0.4.

| Setting | Cycles 1–3 | Cycles 4–5 | Cycle 6 |
|---|---|---|---|
| Background | | | |
| P-iv | | | |

Row P-iv: CL1 ___ CL2 ___ CL3 ___ CL6 ___ CL7 ___ CL8 ___ Count ___

## On your own

About 30 minutes, alone. These are the products you defend in the Critique round.

1. Decide every cell of row P-i, with at least one trace. Suggested case for CL1: a simulation at 0.8 formed at t = 1, Input(t) = 0.8 on cycles 1–4, stakes 6 on every cycle against 2 on every cycle.
2. Correct Treharne's matrix. Name each error and the reason.
3. Give the counts and the ranking, with its background and list.
4. Would P-ii stop being idle if CL2 were checked as the size of the drift rather than its direction? Show why.

| Point | CL1 | CL2 | CL3 | CL6 | CL7 | CL8 | Count |
|---|---|---|---|---|---|---|---|
| P-i | | | | | | | |
| P-ii | | | | | | | |
| P-iii | | | | | | | |
| P-iv | | | | | | | |
| P-v | | | | | | | |

## Critique round

Trios. Present your row P-i, corrected matrix and ranking; critics choose from these cards; answer each with a named defence move. Formative and unscored.

| Challenge card | What a sound answer establishes |
|---|---|
| 'Confirmation closure is an Exploratory idea, so it has no place in a Core matrix.' | Whether the closing setting is admissible in a Core rendering, and what the Core's status for the point is. |
| 'Vacuity is not a change of status.' | What Card 6 says, and why the rule is there. |
| 'P-ii is underdetermined, so it must matter.' | The difference between a point's status and its count. |

- **Defence moves (recalled from Master's 2).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move. Classroom convention: the manuscripts give no such rule.

## Exit ticket

1. Treharne's list has no CL4 column. If one were added, would P-iii's row get a mark there? Why or why not?
2. Suppose the background's prior acted only when a(t) ≥ 0.6 instead of in proportion to a(t). What would happen to the CL6 column, and to P-iii's count?
3. What is P-ii's status in the Core, and does its count of zero change that status?

## Cards for this seminar

- **Card 8 · Dependency rule.** Fix a background rendering and a consequence list. Mark point P and consequence C when changing only P's setting (to another admissible setting) changes C's status (holds, fails, vacuous). P's dependency count is its number of marks. Rank points by count. Equal counts share a rank, and any further ordering is a labelled judgement. A count of zero makes the point idle for that list and background. State the background and the list with every ranking. Classroom convention: the manuscripts give no such rule.
- **Card 6 · Consequence status and the directional check.** In a rendering, a consequence holds, fails, or is vacuous (its condition cannot occur in that rendering). A directional consequence holds when the stated quantity moves in the stated direction for some change of the stated condition and never in the opposite direction; otherwise it fails. A consequence is rendering-invariant when it fails in no admissible rendering (show this with a proof sketch). It is rendering-dependent when it holds in one admissible rendering and fails in another (show this with a witness). Report vacuity wherever it occurs; vacuity alone does not make a consequence dependent. In a dependency matrix (Convention 12), any change of status, including to or from vacuous, is a mark. Classroom convention: the manuscripts give no such rule.
- **CL1** Core 4.1: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." Renderings in this course check only the "more successive windows" clause, because cycles have no durations.
- **CL2** Core 4.1: "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation."
- **CL3** Core 4.1: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance."
- **CL6** Core 4.2: "Stronger priors are expected to preserve interpretation against mild contradiction, while stronger contradiction redirects the loop toward revision or suppression depending on the remaining affective support behind the active simulation."
- **CL7** Core 3.2: "reentry is expected to depend on the affective intensity attached to the earlier simulation together with the degree of cue overlap at reactivation."
- **CL8** Core 4.5: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts."
- **Card 6 · Check table (the rows used today).** Run the directional check case by case: a case fixes the input sequence and everything else and varies only what the row says. A consequence holds in a rendering when it passes in every case the row lists, fails if it fails in any, and is vacuous if no such case can occur. Classroom convention: the manuscripts give no such rule.

| Item | Vary only | Look at | Cases covered | Passes when |
|---|---|---|---|---|
| CL1 | affective support E(t), ambiguity a(t) fixed | the number of successive cycles the simulation stays active | every case in which the input never contradicts the simulation (m(t) below the rendering's contradiction threshold on every cycle) | some rise in support lengthens the run and none shortens it |
| CL2 | the simulation persisting, against a no-lean simulation (0.5) in its place | F(t): its lean toward the simulation's outcome | every cycle with a leaning active simulation, at any input | F(t) moves toward the simulation's outcome; the "behavioral selection" clause only under a stated readout |
| CL3 | mismatch m(t), rising; support high or low | whether the original content stays active; revision or release | every contradiction case | continuity never rises as m(t) rises and falls at some m(t); where support is high enough to keep the loop, contradiction revises rather than releases |
| CL6 | (i) the prior's lean, under mild contradiction; (ii) support, under strong contradiction | (i) F(t)'s lean toward the belief-congruent outcome; (ii) revision or release | (i) every case in which the input leans against the simulation with m(t) below the contradiction threshold, at any input; (ii) every case with m(t) at or above it | (i) some stronger prior moves F(t) toward the belief and none moves it away; (ii) the outcome changes with support in some case, and more support never turns a revision into a release |
| CL7 | (a) the stored intensity of the earlier simulation; (b) cue overlap | whether the stored simulation re-enters | every case with a stored simulation | changing (a) alone changes reentry in some case, and so does changing (b) alone |
| CL8 | the design | the rendering against a system that carries only ambiguity forward, one driven only by generic arousal, and one that only repeats (Exploratory 3.7 describes the three) | — | for each of the three, some design makes the predictions differ; it fails when the rendering's persistence rule can be rewritten as a rule in ambiguity alone, generic arousal alone, or repetition alone |

- **RR1** Core 2.5's "depends on E(t)" says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table ("Strong affective support tends to keep a simulation active across cycles."): no admissible persistence rule makes a simulation less likely to persist when affective support rises. Classroom convention: the manuscripts give no such rule.
- **RR2** Core 3.4's "the possibility of contradiction-driven revision or release" and Core 4.6's "contradiction-driven updating or suppression" are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
- **RR3** Core 2.5's "how strongly ... contribute" allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict.
- **RR5** Where a consequence names ambiguous input, "ambiguous" means input the rendering's own rule treats as underdetermined (Core 2.4). Where a consequence names no input condition, it is checked for all inputs.
