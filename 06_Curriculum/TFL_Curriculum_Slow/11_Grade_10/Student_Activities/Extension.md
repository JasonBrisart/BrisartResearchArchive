# Extension
**Grade 10** · The Gate and the Commitments · **Quarters 1–4** · **Two or three sittings of about 25 minutes per task**

One deeper task per quarter for students who have secured the quarter's assessments. Each takes two or three sittings of about 25 minutes, uses invented material only, and is read for reasoning; it adds no points. Teacher notes follow each task.

## Extension Q1 — Build a model that breaks the gate

**After:** Lesson 8 (Other Ways to Wire Affect).

Invent a model of your own, different from Model Colour, Model Volume and Model Seesaw, in which E(t) changes integration **weighting** (not content). Write its rule in the form F = … with E in it.

1. Use one invented case (Input, Minfo, Sim given) and compute F at E = 2 and at E = 8 under your model and under the classroom model `F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)` (classroom convention).
2. Quote the line of Core 2.3 your model breaks and say which of the two denials it violates.
3. Say whether your model is still inside variable closure (Core 3.4): does it add a variable, or only change how a declared one is used?
4. Describe the first-cycle observation that would separate your model from the gate: what is compared, what must be held equal, and why it has to be made at cycle 1.
5. Find one case values for which your model and the classroom model give the *same* F at E = 8. What does that show about using a single case to tell the two apart?

**Teacher notes.** Strong work: a rule in which E rescales the weights while they still sum to 1, e.g. weights (0.5 + 0.02·E, 0.3, 0.2 − 0.02·E) for E up to 10; the line broken is "does not alter integration weighting" (Core 2.3), denial 2; the model keeps the declared variables but uses E where Core 2.5 says it "is not an argument of integration"; the separating observation is a high-E versus low-E difference at cycle 1 with Input, Minfo and Sim equal; step 5 works whenever Input = Sim (then shifting weight between them changes nothing), so one case can fail to discriminate. Watch for models that let E add content (that is denial 1, not the task).

## Extension Q2 — The strongest objection to Core 4.6

**After:** Lesson 16 (Answering an Objection).

Core 4.6 lists what may be adapted (task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, signal-processing settings) and what may not be eliminated.

1. Write the strongest objection you can to this list. It must name a specific adaptation that the list allows but that, in your judgement, could change what the framework predicts. (For example: is any choice of parameter values really harmless, if a threshold high enough means nothing ever persists?)
2. Write a four-part rebuttal in the Lesson 16 form: restate the objection fairly, answer it from the text with sections, make one specific concession, and give a bounded conclusion.
3. Say what a reader would need from the Core, that it does not give, to settle the objection. Cite Core 4.6 on what the Core leaves open.

**Teacher notes.** Good objections target parameter values or feature mappings: a threshold above the top of the E scale, or a mapping that compresses every input to one value, would keep every listed category yet empty out "affective persistence" or "content-identifiable simulation". A good answer notes that Core 4.6's second sentence forbids adaptations that "eliminate" these elements, so the two lists must be read together (Lesson 12), and concedes that the Core gives no numbers by which to judge when a parameter choice has eliminated an element (tension 2). Credit the concession most: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure" (Core 4.6) is the honest limit.

## Extension Q3 — Expected counts by hand

**After:** Lesson 23 (What the Model Cannot Show).

Let f(e) be the expected number of steps until E first falls below 4, starting from E = e, counting the crossing step. For any start below 4, f = 0.

1. **Coin Gate** (Practice Set Q3: heads, E falls by 1; tails, E falls by 2). Explain why f(e) = 1 + ½·f(e − 1) + ½·f(e − 2). Compute f(4), f(5) and f(6) by hand. Compare f(6) with Team Shrike's start-6 mean in Practice Set Q3.
2. **Gate Box** (one die: 1–3, E falls by 1; 4–5, falls by 2; 6, rises by 1, never above 10). Write the equation for f(e). Explain why the coin's three-state hand calculation does not work here and how many unknowns the die version has.
3. Solve the die system (by elimination or with a spreadsheet) and give f(5) and f(8) to three decimal places. Compare them with Class 10C's means (start 5: 2.2; start 8: 5.3).
4. In two sentences: what do these exact values tell you about the Gate Box, and what do they tell you about TFL?

**Teacher notes.** (1) Each flip costs one step and moves to e − 1 or e − 2 with probability ½ each. f(4) = 1 (any flip crosses); f(5) = 1 + ½·1 + ½·0 = 1.5; f(6) = 1 + ½·1.5 + ½·1 = 2.25; Team Shrike's 2.2 is close. (2) f(e) = 1 + ½·f(e − 1) + ⅓·f(e − 2) + ⅙·f(min(e + 1, 10)). A 6 sends E up, so f(5) depends on f(6), which depends on f(7), up to f(10): seven unknowns, f(4) to f(10), solved together. (3) Exact values: f(5) = 3174/1421 ≈ 2.234; f(8) = 258/49 ≈ 5.265 (also f(4) ≈ 1.372, f(6) ≈ 3.285, f(7) ≈ 4.265, f(9) ≈ 6.228, f(10) ≈ 7.043). Class 10C's 2.2 and 5.3 are within chance of these. (4) They are facts about the rules (built in by construction); they say nothing about TFL, which gives no threshold, fading rate or numbers of any kind (Core 2.5).

## Extension Q4 — A probe schedule for dormant versus resolved

**After:** Lesson 28 (Designing a Reentry Investigation).

Use the extended Gate Box (classroom convention: reentry at a cue if stored E + overlap + die ≥ 13; low overlap 2, high overlap 5), with one change for this task: a hidden card marks some released runs *resolved* (they never re-enter), as in Lesson 27.

1. Design a cue schedule (which quiet steps get cues, which overlap, how many cues at most) that makes *dormant* and *resolved* as distinguishable as a finite record allows, for stored E values 5, 6 and 7.
2. For each stored E, give the chance that a dormant run is still silent after your full schedule. (A dormant run's chance of missing one cue is 1 minus its chance of reentry at that cue; misses at separate cues multiply.)
3. Write the stop rule and the outcome definition.
4. State what your schedule still cannot show, inside the model and outside it.

**Teacher notes.** Reentry chances: stored E 5, high cue 2/3; stored E 6, high 5/6; stored E 7, high 1 (7 + 5 = 12, any die reaches 13). A schedule of high cues only is strongest: after three high cues a dormant stored-E-5 run is still silent with chance (1/3)³ = 1/27 ≈ 0.037, stored E 6 with (1/6)³ = 1/216 ≈ 0.005, stored E 7 never. So in the model, silence after the schedule makes "resolved" very likely but certain only for stored E 7 (and only because rule 4 makes it so: built in by construction). Outside the model, neither edition says any cue guarantees reentry or how cue overlap is measured, and Exploratory 5.0 calls the question "an open methodological problem"; no schedule closes it for minds. Strong answers say both parts.
