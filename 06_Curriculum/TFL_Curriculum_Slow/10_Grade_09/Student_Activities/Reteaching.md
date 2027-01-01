# Reteaching Routines M1–M8
**Grade 9** · The Formal System · **Student Activities** · **Quarters 1–4**

One routine for each of the year's predicted misconceptions, M1–M8. Each runs in about 10 minutes with a small group, on its own invented case — its own setting, people and records, written for this file. The routines rehearse the reasoning the papers assess, but none re-poses a quiz, test, project or final item, and the station re-attempts are built differently from the final's items. Quiz, test, project and final keys name the routine to use under "Use of results"; Lesson 31's routing table sends students here after the practice final.

**Stations.** M1, M3, M6 and M8 are written as stations for the days between Lesson 31's practice final and the final: set each on its own table with the case card and the re-attempt item; a student works the station their routing table names, then the re-attempt item, then checks against the answer on the back of the card.

All weights, thresholds and scales below are classroom conventions, not manuscript values. Tracing rules T1–T3 apply as printed on every tracing printout.

| Routine | Misconception | Lessons that address it | Case |
|---|---|---|---|
| M1 — Bracket check (station) | ‘Affect is one of the things combined into F(t).’ | 2, 13, 14 | Brack Hut weather vane |
| M2 — Three-column sort | ‘The weighted sum (and 0.5, 0.3, 0.2) is TFL's formula.’ | 3, 5 | Village post-office queue |
| M3 — Contribution table (station) | ‘The biggest weight always has the most influence.’ | 4 | Butcher's counter |
| M4 — Two runs, three statements to place | ‘Conditional determinism is a manuscript guarantee — or a claim that people have no free will.’ | 5, 7 | Greenhouse heater alarm |
| M5 — Inside or reach-limited | ‘Variable closure says nothing else exists / is just stubbornness.’ | 9, 12 | Fenwick Moss bird hide |
| M6 — Two weight sets, one record (station) | ‘One record is enough to know the weights.’ | 8, 24 | Car-park pay station |
| M7 — Headline rewrite | ‘A trace's numbers tell us what a person thinks or will do.’ | 16 | Ski-lift hut |
| M8 — Three-way sort (station) | ‘If the manuscript doesn't mention it, the manuscript denies it.’ | 21, 22 | Bus depot |

---

## M1 — Bracket check (station)

**For students who** put `E(t)` inside the integration relation, add an `E` term to an `F(t)` line, or let affect scale a weight.

**Case.** Invented warden **Linnea** at Brack Hut watches the roof weather vane for the wind turning north (0 = ‘the wind is certainly not turning now’, 10 = ‘certainly turning now’).

**Routine.**
1. Print three relations on the card:
   - R1 `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`
   - R2 `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]`
   - R3 `F(t) = Integration[Input(t), E(t)·Minfo(t), Sim(t)]`
2. For each, students write the list of arguments (everything inside the brackets) and tick the one that matches Core 2.5.
3. For each wrong one, they find the sentence that rules it out: R2 — "Affective state is deliberately absent from this relation." (Core 2.5); R3 — affective intensity "does not alter integration weighting" (Core 2.3).
4. Ask: *So where does `E(t)` go?* Students write the persistence rule, "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5).
5. Name the source of the confusion: the second Core 2.1 table says the current state "reflects the best available integration of input, memory, simulation, and affect" — source tension 1. The course uses R1 because Core 2.5 states it and Core 2.3 confines affect to persistence.

**Re-attempt item.** Linnea's cycle: `Input(t)` = 4, `Minfo(t)` = 6, `Sim(t)` = 7, `E(t)` = 8, weights (0.5, 0.3, 0.2), θ = 5. A student wrote F = 2.0 + 1.8 + 1.4 + 0.8 = 6.0, adding 0.1·`E(t)`. Correct the line and say what `E(t)` = 8 does instead.

**Answer.** F = 2.0 + 1.8 + 1.4 = **5.2**; `E(t)` = 8 is at least 5, so the simulation persists: `Sim(t+1)` = 7 (rule T2).

---

## M2 — Three-column sort

**For students who** attribute weights, the 0–10 scale, the threshold or ‘same inputs, same output’ to the Core.

**Case.** Invented customer **Arlo** in the village post-office queue expects his number to be called (0 = ‘certainly not called now’, 10 = ‘certainly called now’).

**Routine.** Draw three columns: *Core says* · *classroom model adds* · *neither says*. Students place six statements, each with a reason (a Core section, a convention code C1–C5, or ‘no passage’).

| Statement | Column | Reason |
|---|---|---|
| ‘`F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)`.’ | Core says | Core 2.5 |
| ‘For Arlo, w1 = 0.5.’ | Classroom model adds | C2; Core 2.5 names "Relative integration weights" with no values |
| ‘`E(t)` decides whether Arlo's expectation is carried into the next cycle.’ | Core says | Core 2.5 persistence rule |
| ‘If two groups code Arlo's cycle the same way with the same weights, they get the same `F(t)`.’ | Classroom model adds | Conditional determinism, a property of the fixed-weight model |
| ‘Each cycle in the post office lasts 300 ms.’ | Neither says | No edition gives a length (source tension 2) |
| ‘On Arlo's scale, 10 means certainly called now.’ | Classroom model adds | C1 |

Close by asking students to write the label sentence they will use: ‘These numbers are classroom conventions, not manuscript values.’

**Re-attempt item.** Place: (a) ‘A persistence threshold decides whether a simulation stays active.’ (b) ‘The threshold is 5.’

**Answer.** (a) Core says (Core 2.5, "A persistence threshold determines whether a simulation remains active into the next cycle."). (b) Classroom model adds (C3).

---

## M3 — Contribution table (station)

**For students who** name the dominant contribution from the largest weight.

**Case.** Invented customer **Nell** at a butcher's counter expects the butcher to call her (0 = ‘certainly not calling me now’, 10 = ‘certainly calling me now’). `Input(t)` = 2 (the butcher is looking the other way), `Minfo(t)` = 4, `Sim(t)` = 8; weights (0.7, 0.1, 0.2).

**Routine.**
1. Students predict, before calculating, which input dominates, and write the prediction down.
2. They fill the table: weight, value, weight × value.

| Input | Weight | Value | Contribution |
|---|---|---|---|
| `Input(t)` | 0.7 | 2 | 1.4 |
| `Minfo(t)` | 0.1 | 4 | 0.4 |
| `Sim(t)` | 0.2 | 8 | 1.6 |
| `F(t)` | | | 3.4 |

3. Compare with the prediction: the largest weight (0.7) does *not* give the largest contribution, because it multiplies a small value. Dominant: `Sim(t)`, 1.6.
4. Students write the rule: *multiply before comparing.*

**Re-attempt item.** Nell's next cycle: `Input(t)` = 2, `Minfo(t)` = 8, `Sim(t)` = 4, weights (0.6, 0.1, 0.3). Give the contributions and `F(t)`, and say which contribution is dominant.

**Answer.** 1.2, 0.8, 1.2; `F(t)` = **3.2**. No single contribution is dominant: `Input(t)` and `Sim(t)` are **tied** at 1.2 (write "tied", as in Lesson 4). The largest weight (0.6) only draws level with a weight half its size, because it multiplies a smaller value; and the largest value (8) gives the smallest contribution.

---

## M4 — Two runs, three statements to place

**For students who** call conditional determinism a TFL guarantee, or treat it as a claim about free will.

**Case.** Invented grower **Quill** waits for the greenhouse heater alarm (0 = ‘certainly not sounding now’, 10 = ‘certainly sounding now’). Groups Larch and Alder both run Quill's cycle (`Input(t)` 5, `Minfo(t)` 3, `Sim(t)` 8) with weights (0.4, 0.4, 0.2) and both get 2.0 + 1.2 + 1.6 = **4.8**.

**Routine.** Students place three statements as *about the classroom model*, *about the manuscript*, or *outside the framework's scope*:
- ‘Both runs gave 4.8 because the model uses fixed weights and the same codes.’ → classroom model (conditional determinism).
- ‘The Core's relation commits the framework to nothing beyond its prose.’ → manuscript (Core 2.5: the compact form "commits the framework to nothing beyond what has already been described").
- ‘So Quill had no choice about expecting the alarm.’ → outside scope: Core 5.4 says TFL "does not attribute agency, volition, goals, or selfhood to internal processes".

Then ask: *What would make Larch and Alder disagree?* (Different codes, weights, scale or an arithmetic slip — Lesson 6.) The property is conditional on all of these.

**Re-attempt item.** Correct: ‘TFL promises that two growers in the same greenhouse on the same night will have the same `F(t)`.’

**Answer.** TFL makes no such promise; the Core's compact form "is offered only as a notational summary" (Core 2.5). The repeatability belongs to the fixed-weight classroom model, and only when the coded inputs, weights and conventions are all the same — ‘the same greenhouse on the same night’ does not guarantee that.

---

## M5 — Inside or reach-limited

**For students who** read closure as ‘nothing else exists’, or as stubbornness that ignores awkward cases.

**Case.** Invented ranger **Hollis** at the Fenwick Moss bird hide, before dawn, expects the goose flock to lift off the marsh.

**Routine.** Students sort five factors into *inside* (name the declared variable or the belief prior) or *reach-limited* (name the Core 3.4 condition):

| Factor | Verdict |
|---|---|
| Goose calls heard through the mist | Inside: `Input(t)` |
| The hide logbook entry Hollis read last week: the flock lifted at 6:40 | Inside: `Minfo(t)` |
| A view built over many winters that the flock always lifts late on frosty mornings | Inside: belief prior |
| A gale so violent that every sound on the marsh is noise | Reach-limited: "chaotic input" |
| Hollis knocked unconscious by a fall from the hide ladder | Reach-limited: "extreme physiological disruption" (and "absent simulation content") |

Then read Core 3.4 aloud: "Where these conditions fall away, including under chaotic input, absent simulation content, or extreme physiological disruption, the framework's explanatory reach becomes limited." Ask: *Does this sentence say gales or falls do not exist?* (No — it says TFL does not claim to explain those cases.) Ask: *Was the limit written before or after looking at a result?* (Before: the conditions are stated in advance, which is what makes the limit principled rather than convenient — Lesson 12.)

**Re-attempt item.** Correct: ‘Closure means TFL says gales don't affect bird-hide rangers.’

**Answer.** Closure limits what the model uses to explain, not what is real: TFL "does not extend beyond the declared variables" (Core 3.4), and where a gale makes input chaotic its explanatory reach becomes limited. It makes no claim that gales have no effect.

---

## M6 — Two weight sets, one record (station)

**For students who** take one record (or one record plus the sum rule) as enough to fix the weights.

**Case.** Invented driver **Moss** at a car-park pay station expects the ticket to print (0 = ‘certainly not printing now’, 10 = ‘certainly printing now’). Record 1: `Input(t)` 4, `Minfo(t)` 8, `Sim(t)` 2, coded `F(t)` 5.0.

**Routine.**
1. Students test two weight sets on record 1: (0.3, 0.4, 0.3) → 1.2 + 3.2 + 0.6 = 5.0; (0.6, 0.3, 0.1) → 2.4 + 2.4 + 0.2 = 5.0. Both fit.
2. Ask: *Which is right?* The record cannot say: the weights are underdetermined.
3. Add record 2: `Input(t)` 8, `Minfo(t)` 2, `Sim(t)` 6, coded `F(t)` 6.0. Test again: (0.3, 0.4, 0.3) → 2.4 + 0.8 + 1.8 = 5.0 (fails); (0.6, 0.3, 0.1) → 4.8 + 0.6 + 0.6 = 6.0 (fits).
4. Optional algebra: record 1 gives w1 + 3w2 = 1.5; record 2 gives w1 = 2w2; so w2 = 0.3, w1 = 0.6, w3 = 0.1.
5. Close: the sum rule (weights add to 1) is a convention of the model, not a second record. The estimate holds only under the classroom model and says nothing about Moss.

**Re-attempt item.** Record: `Input(t)` 7, `Minfo(t)` 1, `Sim(t)` 4, coded `F(t)` 4.0. Show that (0.1, 0.1, 0.8) and (0.3, 0.3, 0.4) both fit. What follows?

**Answer.** 0.7 + 0.1 + 3.2 = 4.0 and 2.1 + 0.3 + 1.6 = 4.0. Two sets fit, so this record alone leaves the weights underdetermined (here F = 4 + 3·w1 − 3·w2, so any set with w1 = w2 fits); a second record with different inputs is needed.

---

## M7 — Headline rewrite

**For students who** turn a trace into a statement about what a person thinks, feels or will do, or leave conclusions unbounded.

**Case.** Invented operator **Yusuf** in a ski-lift hut expects the lift to stop for wind (0 = ‘certainly not stopping now’, 10 = ‘certainly stopping now’). Trace, weights (0.5, 0.3, 0.2), `Sim(1)` = 5, θ = 5: cycle 1 (`Input(t)` 4, `Minfo(t)` 6, `E(t)` 6) → `F` = 2.0 + 1.8 + 1.0 = 4.8, persist; cycle 2 (8, 7, `E(t)` 3) → `F` = 4.0 + 2.1 + 1.0 = 7.1, release, `Sim(3)` = 7.

**Routine.** Print an invented headline: ‘MODEL REVEALS LIFT OPERATOR WAS 7.1 SURE THE LIFT WOULD STOP.’ Students:
1. Underline every word that is about a person (‘operator was … sure’).
2. List the conventions the 7.1 depends on (weights, θ, rounding, the 0–10 coding).
3. Rewrite in three parts — what the run shows, under which conventions, what it does not show.

**Model rewrite.** ‘In this run of the classroom model (weights 0.5, 0.3, 0.2; θ = 5; release with rounding — classroom conventions) on an invented record, `F` rose from 4.8 to 7.1, mainly because the `Input(t)` contribution rose from 2.0 to 4.0. The run does not show what anyone was sure of, and these are not TFL's values.’

**Re-attempt item.** Rewrite: ‘The trace shows Yusuf panicked in cycle 2.’

**Answer.** Any three-part bounded version, for example: ‘Under the same conventions, `E(2)` = 3 is below 5, so the classroom model released the simulation after cycle 2; `E(t)` is a coded value in an invented record and the run says nothing about how anyone felt.’

---

## M8 — Three-way sort (station)

**For students who** read silence as denial, or a scope exclusion as a denial that something exists.

**Case.** The bus depot table: ten claim cards about TFL, set out beside a picture of an invented bus depot where a clerk, **Gethin**, waits for the night bus to pull in. For each card students write *denial*, *scope exclusion* or *silence*, with the passage where there is one.

| Card | Verdict | Passage |
|---|---|---|
| ‘Giving Gethin's model a rule for how his expectation fades adds a new component to his loop.’ | Denial | Core 2.5: the controllable dimensions, conditions of fading among them, are defined "without introducing new components" |
| ‘The three dimensions named in Core 3.3 are extra stages added to Gethin's loop.’ | Denial | Core 3.3, "These dimensions clarify the model's internal organization rather than adding new stages to it." |
| ‘In TFL, affect helps decide what Gethin's expectation is about, not only whether it is kept.’ | Denial | Core 2.5, affect's "role remains confined to whether an already-formed simulation is carried forward" |
| ‘TFL explains how the depot's drivers develop their habits from childhood to adulthood.’ | Scope exclusion | Core 5.4, TFL does not on its own explain "developmental trajectories" |
| ‘TFL maps the laminar pathways the loop runs through.’ | Scope exclusion | Core 5.4, "does not specify exact neural circuits, anatomical substrates, neurotransmitter systems, laminar pathways, or oscillatory signatures" |
| ‘TFL explains how Gethin comes to have an inner point of view at all.’ | Scope exclusion | Core 5.4, "It does not explain what consciousness is, why awareness exists, or how subjectivity arises" |
| ‘A simulation stays active for at most four cycles.’ | Silence | No passage gives a number of cycles; Core 2.5 names "A persistence threshold" and "Conditions of fading" without values |
| ‘`Input(t)` is coded more finely than `E(t)`.’ | Silence | No passage gives any coding scale (the course's 0–10 scales are convention C1) |
| ‘The weight on `Minfo(t)` is larger at night.’ | Silence | Core 2.5 names "Relative integration weights" and gives no values or conditions for them |
| ‘Each cycle starts when a new sound reaches Gethin.’ | Silence | Core 2.1 speaks of "discrete temporal windows that may be understood as bounded cycles of updating" but says nothing about what starts one |

Then the test question for each silence card: *Does any passage say this is not so?* If no, it is silence — and the course may fill it only with a labelled classroom convention.

**Re-attempt item.** (a) ‘TFL says the depot clock's tick marks the start of each cycle.’ (b) ‘TFL explains how long-term memories are consolidated overnight.’

**Answer.** (a) Silence: no passage says what marks the start of a cycle. (b) Scope exclusion, Core 5.4: TFL does not on its own explain "long-term memory consolidation".

---

## Side-by-side card test (used with the Q1 Quiz)

The Q1 Quiz key sends students who swap a remembered item (`Minfo(t)`, quiz card K3) and the belief prior (quiz card K4) to this short card test.

**Case.** Invented driver **Dara** waits at a level-crossing barrier. Card X: ‘The barrier stayed down for four minutes yesterday.’ Card Y: ‘A view built over years that this barrier always stays down too long.’

**Routine.** Place the two cards side by side and ask: *Which one could be false today without the other changing?* Yesterday's record (X) could be wrong without the long-built view changing, and the view (Y) holds across many cycles whatever yesterday's record says. X is one remembered item brought forward now — `Minfo(t)`; Y is a constraint across cycles — the belief prior, "Cross-cycle constraint, not a momentary variable" (Core 2.1 table).

**Re-attempt item.** ‘The timetable on the crossing post says trains pass at 10:15.’ — which card is it like, if Dara read it last week and recalls it now?

**Answer.** Like X: a remembered item brought forward in the present cycle, `Minfo(t)`.
