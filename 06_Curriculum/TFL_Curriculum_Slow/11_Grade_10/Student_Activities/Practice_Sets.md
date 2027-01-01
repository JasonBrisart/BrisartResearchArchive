# Practice Sets
**Grade 10** · The Gate and the Commitments · **Quarters 1–4** · **One set per quarter, not scored**

Name: ______  Date: ______

One set per quarter, each on a new invented case. Sets are for practice and are not scored. Every number the manuscripts do not give is a classroom convention, not a manuscript value: F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t) on 0–10 scales; Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4, otherwise the fresh simulation given is used. Answers are in the teacher-only section at the end.

## Practice Set Q1 — Skerry Point weather station (gate calculations and claim cards)

Bryn, the keeper of the invented Skerry Point weather station, forms an expectation of whether rain will arrive by 15:00, on a 0–10 scale. E values are given; they are part of the model, not anyone's feelings.

### Part A — Gate calculations

**A1.** Cycle 1: Input 6, Minfo 8, Sim 9. Compute F(1) with E(1) = 1 and again with E(1) = 9. What, if anything, does E(1) change in cycle 1?

**A2.** Cycle 2: Input 2, Minfo 6; the fresh simulation for cycle 2 would be 3. The cycle-1 simulation is 9. Version X: E(1) = 4. Version Y: E(1) = 3. Decide which simulation enters cycle 2 in each version, compute F(2) in each, and name the route by which E(1) changed F(2).

**A3.** A three-cycle trace. Cycle 1 uses the simulation shown.

| Cycle | Input | Minfo | Simulation (cycle 1) or fresh simulation (later cycles) | E |
|---|---|---|---|---|
| 1 | 4 | 5 | 7 | 6 |
| 2 | 3 | 4 | 2 | 3 |
| 3 | 5 | 5 | 6 | 8 |

(a) Which simulation is used in cycle 2, and in cycle 3? (b) Compute F(2) and F(3). (c) Is a simulation carried out of cycle 3 into cycle 4?

**A4.** Bryn's expectation is not reinforced, so E falls by 1 per cycle (classroom convention), starting at E(1) = 7. Write E for cycles 1–5. Into which cycles is the simulation carried, and in which cycle is it first not carried?

### Part B — Claim cards

Put each card in a bin: **D1** (violates denial 1), **D2** (violates denial 2), **G** (consistent with exclusive gating), **X** (consistent with Core 2.3 but wrong for another reason). Give the deciding reason.

| Card | Text |
|---|---|
| a | Because Bryn is anxious, his rain expectation reads 8 instead of 5. |
| b | When Bryn is tense, the barometer counts for more than his memory of past Aprils. |
| c | Bryn's strong concern keeps this morning's rain expectation active into the next cycle. |
| d | Bryn's rain expectation lasted all afternoon, so it must have rained. |
| e | Bryn's low intensity lets the old expectation fade, and a fresh one is formed from the new barometer reading. |
| f | Bryn's worry is added to the barometer reading and his memory to make up his current state. |

## Practice Set Q2 — Ospley Museum guide model (sorting, rulings and a counter-observation)

The invented Gallery Guide Model describes a museum guide's expectation of whether a school group will reach the last room before closing.

### Part A — Commitment, prediction, convention or Exploratory-only?

Sort each statement and name the wording or section that decides it.

- (a) *Affective intensity governs whether simulations persist across windows.*
- (b) *Stronger priors are expected to steer retrieval toward memories that fit the established belief.*
- (c) *In the Gallery Guide Model the guide's expectation is carried forward if E(t) ≥ 4.*
- (d) *A visitor who watches another group finish the tour has their own unfinished expectation closed.*
- (e) *The loop's dynamics come from the declared variables, not from hidden extra stages.*
- (f) *When contradiction intensifies, the active simulation is expected to lose continuity unless belief and affective support keep a reinterpretation going.*

### Part B — Adaptation rulings

A museum team proposes seven changes. Rule each **permitted** (name the Core 4.6 category) or **not permitted** (name the element it eliminates). Check both lists every time.

1. Replace the harbour cards with gallery-floor cards.
2. Turn "minutes left before closing" into the 0–10 scale by dividing by 6, rounding, and capping at 10.
3. Record each of the guide's expectations under a colour card drawn at random each window (red, amber or green), so the same expectation may carry a different colour in the next window.
4. Mark windows of the same fixed length with a phone timer instead of the wall clock.
5. Smooth the recorded E trace with a three-window moving average before plotting it.
6. Use a new retrieval function that looks up the past visit that best fits the guide's belief prior.
7. Drop the comparison with simpler accounts to save time.

### Part C — A counter-observation with an *unless* clause

Core 4.1 states: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance."

(a) Write a counter-observation for this prediction in the museum case: what is compared, what must be true of belief and affective support, and what result would count against it.
(b) An invented report says: *Under strong contradiction (the closing bell rang early), the guide's expectation kept going; belief support and affective support were both high.* Does this count against the prediction? Explain.

## Practice Set Q3 — The coin variant of the Gate Box (outcome definitions, protocol gaps, results)

**Coin Gate (classroom convention, not a manuscript value).** Start E is given. Each flip of one coin: heads, E falls by 1; tails, E falls by 2. Outcome: the number of flips until E first falls below 4, counting the flip that crosses.

### Part A — Outcome definitions

**A1.** A run from start 7 went: heads, tails, heads. Write E after each flip. How many flips does the run take under the card's definition? How many if the crossing flip is not counted?

**A2.** Using the card, what are the smallest and largest possible counts from start 6, and from start 8?

### Part B — Protocol gaps

*Protocol Q (invented): Flip a coin from a starting E. Keep flipping until E is low. Do some runs for each start and fill in the table afterwards.*

Name four gaps a stranger would have to guess at, and write a repaired line for each.

### Part C — Results without interpretation

Team Shrike's invented record, ten runs per start, counting the crossing flip:

| Start E | Flips per run |
|---|---|
| 6 | 2, 2, 3, 2, 2, 2, 3, 2, 2, 2 |
| 8 | 3, 4, 4, 3, 5, 3, 4, 4, 3, 4 |

(a) For each start give the mean, median and range. (b) Write one results sentence for the two conditions together. (c) Strip the interpretation out of this paragraph and keep only what was observed: *Starting at 8 obviously lasted longer because higher E keeps the gate open, which proves TFL's persistence prediction. Start 6 runs were short, only 2.2 flips.*
(d) Exact expected counts from the card (classroom calculation) are 2.25 flips from start 6 and about 3.56 from start 8. Does Team Shrike's record test anything about TFL? One sentence.

## Practice Set Q4 — Beacon Hill depot (reentry episodes and the Quarter 4 table)

### Part A — Reentry episodes

An observer's invented log records the coded expectations of Sefa, a model sorting supervisor at the Beacon Hill parcel depot. Classify each as uninterrupted persistence, delayed reentry, new simulation, or not classifiable from the record. For each delayed reentry, name the two Core 3.2 factors and give their levels.

| Episode | Coded content | Log, Mon → Sun | Earlier E | Situation when active again |
|---|---|---|---|---|
| (a) | the conveyor will stall | active Mon; not active Tue; active Wed; not active Thu, Fri; active Sat | 6 | Wednesday and Saturday: the conveyor gives the same grinding hum as on Monday |
| (b) | the night shift will be short-staffed | active every day Mon–Sun | 4 | — |
| (c) | the parcel van will be late | active Tue; not active Wed, Thu, Fri; active Sat | 7 | Saturday: a different driver on a different route; only the depot gate is the same as on Tuesday |
| (d) | Monday's code: *a delivery problem*; Friday's code: *the scanner will reject parcels* | active Mon; not active Tue, Wed, Thu; active Fri | 5 | Friday: the scanner beeps at the first parcel |

### Part B — The Quarter 4 table

The invented Lark Hollow play-script study. Invented readers read a short play script whose final scene was written either intense or mild (a property of the script). Some days later each reader was shown a poster that either reused an image from the final scene (high cue overlap) or showed only the opening scene (low cue overlap), and wrote a three-line review. Outcome: the review mentions the final scene. n = 40 per cell.

| n = 40 per cell | High cue overlap | Low cue overlap |
|---|---|---|
| Intense final scene | 30 | 14 |
| Mild final scene | 18 | 10 |

(a) Compute the four percentages. (b) Compute the cue difference at each intensity, the intensity difference at each cue level, and the interaction. (c) Write a bounded conclusion.

### Part C — Quiet or gone?

Extended Gate Box (classroom convention): reentry at a cue if stored E + overlap + die ≥ 13; low overlap 2, high overlap 5; a run with a hidden *resolved* card never re-enters. Team Stilt's log (invented) records which cues were given and whether the simulation came back; the cue dice were rolled behind a screen and not written down.

| Run | Stored E | Cues, in order | Came back? |
|---|---|---|---|
| 1 | 8 | low cue (step 4), low cue (step 9) | no at step 4; yes at step 9 |
| 2 | 5 | low cue (step 3), low cue (step 6), high cue (step 10) | no, no, no |

(a) Which run's log settles *dormant* or *resolved*? Which way, and why? (b) For the other run, what is the chance that a dormant run would have missed all its cues? Does its log show it has resolved? (c) Team Stilt may give run 2 one more cue. Is there an overlap that would settle the question whatever happens? Which cue would you give, and what would each result show?

---

## Teacher answers (teacher only)

### Practice Set Q1

- **A1.** F(1) = 0.5×6 + 0.3×8 + 0.2×9 = 3.0 + 2.4 + 1.8 = 7.2 for both E values. E(1) changes nothing in cycle 1; it decides only whether the simulation 9 is carried into cycle 2 (E = 1: no; E = 9: yes).
- **A2.** X: 4 ≥ 4, simulation 9 carried; F(2) = 1.0 + 1.8 + 1.8 = 4.6. Y: 3 < 4, fresh 3; F(2) = 1.0 + 1.8 + 0.6 = 3.4. Difference 1.2 = 0.2 × (9 − 3). Route: the persistence route; E(1) is in neither sum (Core 2.5) and only decided which simulation entered cycle 2 (Core 2.3). Watch for "4 is not above 4".
- **A3.** (a) E(1) = 6 ≥ 4, so 7 is carried into cycle 2; E(2) = 3 < 4, so cycle 3 uses the fresh 6. (b) F(2) = 1.5 + 1.2 + 1.4 = 4.1; F(3) = 2.5 + 1.5 + 1.2 = 5.2. (c) Yes: E(3) = 8 ≥ 4.
- **A4.** E = 7, 6, 5, 4, 3. Carried into cycles 2, 3, 4 and 5 (E(1)–E(4) ≥ 4); first not carried into cycle 6, because E(5) = 3.
- **B.** a D1 (E changes the expectation's content); b D2 (E changes integration weighting); c G; d X (persistence is not accuracy); e G; f D1 (E made an integration input that contributes content to the current state).

### Practice Set Q2

- **A.** (a) commitment (Core 1.0, C1); (b) prediction, "expected to" (Core 4.2, retrieval bias); (c) classroom convention (the threshold is in neither edition); (d) Exploratory-only (Exploratory 4.4, observational resolution), even though it is worded like a prediction; (e) commitment (Core 1.0, C4); (f) prediction (Core 4.1, resolution through contradiction).
- **B.** 1 permitted, task materials. 2 permitted, feature mappings. 3 not permitted, eliminates content-identifiable simulation: it looks like a change of coding labels (permitted), but a label drawn at random each window does not stay with its content, so a later window cannot tell whether the same expectation came back. 4 permitted, equivalent measurement channels (windows stay fixed). 5 permitted, signal-processing settings. 6 permitted, retrieval functions; belief-constrained retrieval is kept, so the second list is not breached. 7 not permitted, eliminates meaningful comparison against simpler alternatives.
- **C.** (a) Compare strong against weak contradiction (e.g. the closing bell early by 20 minutes against on time), with belief support and affective support both low and equal in the two versions; counts against: under the stronger contradiction the expectation keeps its continuity as long as, or longer than, under the weaker one. (b) No: with high belief and affective support the *unless* clause applies, and Core 4.1 expects revision rather than simple disappearance; the report would need to show whether the content was revised. Persistence here does not count against the prediction.

### Practice Set Q3

- **A1.** E: 7 → 6 (heads) → 4 (tails) → 3 (heads). 3 flips counting the crossing flip; 2 if it is not counted.
- **A2.** From 6: smallest 2 (tails, tails or heads, tails or tails, heads), largest 3 (heads, heads, then either). From 8: smallest 3 (tails, tails, tails), largest 5 (five heads).
- **B.** Any four, with repairs that leave no choice: which start values (*starts 6 and 8*); what "low" means (*until E first falls below 4*); whether the crossing flip counts (*count it*); how many runs (*ten per start*); recording afterwards (*write each face as it lands on the record sheet*); what to do with a coin that rolls off the desk (*reflip; it does not count*).
- **C.** (a) Start 6: sum 22, mean 2.2, median 2, range 2–3. Start 8: sum 37, mean 3.7, median 4 (sorted 3, 3, 3, 3, 4, 4, 4, 4, 4, 5; middle pair 4 and 4), range 3–5. (b) e.g. *Across ten runs per start, counting the flip on which E first fell below 4, start 6 took a mean of 2.2 flips (median 2, range 2–3) and start 8 a mean of 3.7 flips (median 4, range 3–5).* (c) *Start-8 runs took a mean of 3.7 flips and start-6 runs a mean of 2.2 flips.* Removed: *obviously*, *because higher E keeps the gate open*, *which proves TFL's persistence prediction*, *short*, *only*. (d) No: the difference between starts is built in by construction (the card moves E down by 1 or 2 every flip), so the record shows how ten runs scatter around the card's expected values, not anything about TFL or minds.

### Practice Set Q4

- **A.** (a) delayed reentry, twice: the same content returns on Wednesday after Tuesday's quiet day, and again on Saturday after Thursday and Friday; earlier E 6; cue overlap high both times (the same grinding hum). (b) uninterrupted persistence. (c) delayed reentry; earlier E 7; cue overlap low (only the depot gate is shared; accept "partial" with that reason). Low E or low overlap makes reentry less expected under Core 3.2, not impossible. (d) not classifiable from this log: Monday's code, *a delivery problem*, does not identify which expectation was active, so nobody can show that Friday's scanner expectation is the same simulation returning rather than a new one (Core 3.4: the active simulation "must remain identifiable so later cycles can be compared against it"). The fault is in the coding, not the days.
- **B.** (a) 30/40 = 75%; 14/40 = 35%; 18/40 = 45%; 10/40 = 25%. (b) Cue difference: intense 75 − 35 = +40 points, mild 45 − 25 = +20 points. Intensity difference: high cue 75 − 45 = +30, low cue 35 − 25 = +10. Interaction 40 − 20 = 20 points (or 30 − 10 = 20). (c) e.g. *Lark Hollow's reviews named the final scene more often when the poster reused a final-scene image — 40 points more for intense scripts and 20 more for mild ones — so the poster's effect was 20 points larger for intense scripts. Core 3.2 expects reentry to depend on both factors, and this invented table fits that; it cannot tell us how the two combine (Core 3.2 gives no form), "intense" is a property of the script rather than a measured E(t), and no real reader was involved.*
- **C.** (a) Run 1, **dormant**: it came back at step 9, which a run with a *resolved* card can never do. Its step-4 miss settles nothing: at stored E 8 a low cue needs a die of 3 or more, so a dormant run misses it 1 time in 3. (b) Run 2: at stored E 5 a low cue needs a 6, so a dormant run misses it 5 times in 6; a high cue needs 3 or more, so a dormant run misses it 1 time in 3. All three: 5/6 × 5/6 × 1/3 = **25/108 ≈ 0.23**. About one dormant run in four would leave this log, so it does not show *resolved*. (c) **No overlap settles it at stored E 5**: even a high cue misses a dormant run 1 time in 3. Give a high cue (the better chance): a reentry would show *dormant*; a miss would make *dormant* less likely (all four cues missing: 25/108 × 1/3 = 25/324 ≈ 0.077) but could not show *resolved*. Where the card does make a cue certain (stored E 7 or more with a high cue), that certainty is built in by our rule; neither edition says any cue guarantees reentry (Exploratory 5.0 calls telling "a dormant, latent loop from one that has permanently resolved" "an open methodological problem").
