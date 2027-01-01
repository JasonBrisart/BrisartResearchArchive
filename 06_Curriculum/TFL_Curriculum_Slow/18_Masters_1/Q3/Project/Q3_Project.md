# Quarter 3 Project — Preregistration for the Market Scale Study
**Master's Year 1** · Validity, Identification and Replication · **Quarter 3** · **Set in Session 13, due after Session 18** · **25 points**

Name: ______  Date: ______

## The task

Write the complete preregistration for the Market Scale Study: a document that a reviewer could check line by line against a later report. It must fix, before any data exist, what the study tests, which result earns which verdict, how many participants it needs and why, which tests form its confirmatory family, how it will test Core 2.3's null claim, and what it will do about exclusions, stopping and deviations. Length: about 2,000–2,500 words plus tables. Show every calculation.

Everything below is invented. This is a design exercise: no data are collected and the study is not run.

## Supplied material

### The Market Scale Task (study conventions)

- **Display and prediction:** on each trial a stall-holder's balance scale is shown for 6 seconds while goods are added to both pans; the participant then types a sealed prediction of the pan (left or right) the scale will tip toward. *The 6-second window is a study convention; Core 4.6 requires fixed temporal windows but neither edition gives a length.*
- **Ambiguity:** clear (the goods' weights are printed) or smudged (the weights are smudged).
- **Stakes:** a correct pan earns 1 or 10 points, and the stake for each trial comes from the program's fixed schedule, so no participant picks it.
- **Probes:** after each trial comes a filler task with five probes ('What is on your mind?'). *Probes every 10 seconds — a study convention.* Two coders, blind to stakes and to the sealed prediction, code each probe M (names the predicted pan), P (names the scale but no pan, or the other pan) or N (anything else). *Strict: only a probe naming the same predicted outcome counts as a match. Lenient: a probe naming the same event with a different or unspecified outcome also counts. Both are study conventions.*
- **Bias:** later smudged displays, with no outcome shown, are scored as the share read toward the pan the participant predicted.

### The design skeleton (fixed for this project)

- **Stakes between participants:** each participant plays all 18 trials at one stake (half at 1 point, half at 10).
- **Ambiguity within participants:** 9 clear and 9 smudged trials, interleaved by a fixed schedule.
- **Repetition:** each of six pan sequences is shown three times, balanced across ambiguity levels, so the change across repeated showings can be estimated.
- **Checks** after every block of six trials: rated intensity of the prediction (1–7; the target of the stakes manipulation) and rated arousal (1–7; must not move). *Arousal is treated as equated if the 90% CI for the high-minus-low difference lies inside ±0.5 scale points (study convention).*
- **Capacity:** the lab can test at most 150 participants in the main study.

### The pilot

| Quantity | Value |
|---|---|
| Participants | 12 per stake group, 18 trials each |
| Stakes effect on persistence run (strict), in single-trial SD units | d = .58, 95% CI [.17, .99] |
| ICC of single-trial persistence runs | .22 (estimated from the 24 pilot participants) |
| SD of single-trial persistence runs | 1.3 probes |

### Four candidate outcomes

| Code | Outcome |
|---|---|
| A | Persistence run: consecutive matched probes from the first (0–5), strict rule, per trial |
| B | Matched-probe count: all M probes in the trial (0–5), not necessarily consecutive |
| C | Bias: share of later smudged displays read toward the predicted pan |
| D | Post-trial rating, 'How much did the prediction stay on your mind?' (1–7) |

### The draft equivalence arm for Core 2.3 (Arm E; separate participants)

On every test trial of Arm E the participant sees one and the same scale, reads one and the same market note beforehand, and is handed the pan to seal by the program; the only thing that differs between test trials is whether 1 or 10 points ride on them. Outcome: within the 6-second window, how often an ambiguous pointer is read as leaning toward the sealed pan, in percentage points (10 points minus 1 point). Planned N = 120. Pilot SD of participants' high-minus-low differences: 18 percentage points.

Draft decision rule: 'If the stakes difference is not significant (p > .05), Core 2.3 is supported.'

Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."

## Passages you will cite

- Core 4.1, first bullet: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations."
- Core 4.1, second bullet: "As simulation persistence increases, interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation."
- Core 4.5: "TFL is intended to remain distinguishable from uncertainty-only, arousal-only, and habit-based accounts."
- Core 5.2: "Introspective report may help clarify active content, but it cannot bear the full interpretive weight of the model on its own."
- Core 2.5: "Affective state is deliberately absent from this relation."
- Core 2.1, second table: "The current state reflects the best available integration of input, memory, simulation, and affect."

## Rules you will need

- **Convention 10** (power, normal approximation, classroom): α = .05 two-sided (z = 1.96); power .80 (z = 0.84) or .90 (z = 1.28). Between groups: n per group = 2(z_α + z_β)²/d² (15.68/d² at .80; 20.995/d² at .90). Paired: n = (z_α + z_β)²/dz² (7.84/dz² at .80). Round **up**.
- **Design effect** = 1 + (m − 1) × ICC. Effective sample size = total trials ÷ design effect. For a between-person comparison with d in single-trial SD units: participants per group = n × design effect ÷ m, rounded up at the last step. Reliability of a participant's mean of m trials = m × ICC ÷ (1 + (m − 1) × ICC).
- **Convention 12** (Holm): *α = .05; the family is the set of tests declared in the preregistration.*
- **Convention 13:** *Equivalent if the 90% CI lies wholly inside ±bound; different if the 95% CI excludes 0; otherwise inconclusive. Bounds come from the prespecified SESOI.*
- **Convention 11:** *Two planned looks, each tested at α = .025 — a conservative classroom convention (an even split of .05).*
- **Convention 16:** *The SESOI is this study's choice; the manuscripts give no magnitudes (tension 2).*
- **Course rules:** the decision-rule template (Session 13) and the rule for deviations and confirmatory status (Session 18).

## Steps

1. **Hypotheses.** State TFL's predictions for this design (Core 4.1, with the bullet for each) and the pattern each Core 4.5 rival predicts here (uncertainty-only, arousal-only, habit-based; Exploratory 3.7 describes them). Choose the primary outcome from A–D, with a reason tied to the Core sentence it tests, and give each other outcome a status (secondary confirmatory, descriptive or exploratory).
2. **Decision rules.** For each confirmatory hypothesis, write the regions — negligible, present, reversed, inconclusive — with numerical conditions, the checks each verdict needs, a region for each rival the design can favour (with that rival's own prediction), and a sentence on any rival the design cannot favour.
3. **SESOI and sample size.** Declare the SESOI for the primary test (its scale, value and reason). Compute the participants needed, using the design effect, and show that it fits the capacity. Show what planning on the pilot's d would have given and explain why you do not.
4. **The confirmatory family.** List the tests in the family, the Holm thresholds that will apply, and what is outside the family and why.
5. **The equivalence arm.** Replace the draft rule. Declare the bounds (scale, value, reason), state the Convention 13 rule, check the arm's precision with the planned N, and say what each verdict would mean for Core 2.3 — and what none of them would settle about the second Core 2.1 table.
6. **Exclusions, stopping and deviations.** Write operational exclusion rules fixed before unblinding; a stopping rule (a fixed sample, or two planned looks under Convention 11); and a deviation policy: how deviations will be recorded, classified and reported, and what they will mean for confirmatory status.
7. **Limits.** In no more than 150 words, say what this design cannot decide.

## What to hand in

One document with sections 1–7 in order, every calculation shown in a table or worked line, and the exact wording of each decision rule.

## What is never scored

Whether you expect TFL to be supported, or agree with it. Which SESOI or bounds you choose, provided the choice is declared, on a stated scale, and justified by something other than the manuscripts or the pilot's effect estimate. Prose style beyond clarity.
