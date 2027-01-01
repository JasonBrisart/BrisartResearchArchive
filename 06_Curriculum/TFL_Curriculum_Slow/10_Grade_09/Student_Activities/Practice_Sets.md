# Practice Sets
**Grade 9** · The Formal System · **Student Activities** · **Quarters 1–4**

Name: ______________________  Date: ______________

One set per quarter, each on a new invented case. Use a set after the quarter's quiz, or when a key's "Use of results" sends you here. Each set takes about 30 minutes. Sets are for practice and are not scored.

In every set, all weights, thresholds, fading rates and scales are **classroom conventions, not manuscript values**. Tracing rules: **T1** `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, weights at least 0 and adding to 1, `E(t)` never appears; **T2** if `E(t)` ≥ θ the simulation persists, `Sim(t+1)` = `Sim(t)`, otherwise it is released and `Sim(t+1)` = `F(t)` rounded (halves round up); **T3** no other term may be added. F is shown to one decimal.

---

## Quarter 1 set — The Corrie Hut weather board

Invented warden **Ilse** keeps the weather board at Corrie Hut, a mountain refuge, and must decide whether snow is starting. Scale: 0 = ‘snow is certainly not starting now’, 10 = ‘snow is certainly starting now’.

**Q1.1 Roles.** Give each card its Core 2.1 role: integration input; persistence control only — not an integration input; output of integration; cross-cycle constraint, not a momentary variable.

| Card | Variable | Role |
|---|---|---|
| (a) A few flakes drift past the lamp outside the window. | | |
| (b) Ilse recalls that yesterday evening, under this same kind of cloud, snow began within the hour. | | |
| (c) Ilse's working expectation that steady snow will begin within a minute. | | |
| (d) How intensely this moment at the window registers. | | |
| (e) The combined current state about whether snow is starting. | | |
| (f) A view built over many winters that Corrie Hut forecasts always overstate snow. | | |

**Q1.2 Two calculations.** `Input(t)` = 3, `Minfo(t)` = 7, `Sim(t)` = 6. Find `F(t)` with weights (0.5, 0.3, 0.2) and with weights (0.2, 0.4, 0.4). Show each contribution.

**Q1.3 Contribution table.** `Input(t)` = 2, `Minfo(t)` = 5, `Sim(t)` = 9, weights (0.5, 0.2, 0.3).

| Input | Weight | Value | Contribution |
|---|---|---|---|
| `Input(t)` | 0.5 | 2 | |
| `Minfo(t)` | 0.2 | 5 | |
| `Sim(t)` | 0.3 | 9 | |
| `F(t)` | | | |

Name the dominant contribution. Explain in one sentence why the largest weight did not decide it.

**Q1.4 Sort.** For each statement write *Core says*, *classroom model adds* or *neither says*.
(a) ‘`F(t)` is formed from `Input(t)`, `Minfo(t)` and `Sim(t)`.’
(b) ‘For Ilse's case, w1 = 0.6.’
(c) ‘Two groups that code Ilse's cycle the same way and use the same weights get the same `F(t)`.’
(d) ‘The hut's cycles each last 200 milliseconds.’

**Q1.5 One record.** An invented record for Ilse: `Input(t)` = 2, `Minfo(t)` = 6, `Sim(t)` = 6, coded `F(t)` = 5.2.
(a) Check whether weights (0.2, 0.4, 0.4), (0.2, 0.8, 0) and (0.5, 0.3, 0.2) fit.
(b) What does this record fix about the weights, and what does it leave open? (Hint: compare `Minfo(t)` and `Sim(t)`.)

---

## Quarter 2 set — The village bakery

Invented baker **Hamza** is waiting for the oven timer while a queue builds at the counter. Scale: 0 = ‘the timer is certainly not ringing now’, 10 = ‘the timer is certainly ringing now’.

**Q2.1 Closure.** For each explanation of why Hamza kept expecting the timer, say whether it stays inside the declared set and the belief prior, adds a variable, or adds a latent stage. Name the element.
(a) The smell of the crust browning reached him.
(b) ‘A baking-instinct module that switches on at dawn, separate from memory and expectation.’
(c) ‘Oven luck, which comes and goes.’

**Q2.2 Absorption.** Verdict (absorbed / partly absorbed / not absorbed — reach limited) and mapping:
(a) The clatter of the queue drowning out kitchen sounds.
(b) Severe food poisoning that leaves the baker barely able to follow what is happening.

**Q2.3 Trace.** Weights (0.4, 0.4, 0.2), `Sim(1)` = 5, θ = 5.

| Cycle | `Input(t)` | `Minfo(t)` | `Sim(t)` | `E(t)` | `F(t)` | Persist / release | `Sim(t+1)` |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 6 | 5 | 7 | | | |
| 2 | 6 | 6 | | 4 | | | |
| 3 | 8 | 7 | | 6 | | | |
| 4 | 9 | 7 | | 3 | | | |

**Q2.4 Find and repair.** Invented student **Bea** traced the same rows and got `F` = 4.6, 5.8, 7.2, 7.8. She wrote ‘release’ in cycle 3 and set `Sim(4)` = 7.
(a) Which rule did she break, and in which cycle? Cite the rule and the Core passage behind it.
(b) Which of her values are carried errors?
(c) Write the corrected `F(4)`.

---

## Quarter 3 set — The library bell

Invented librarian **Esme** expects the closing bell at the town library. Scale: 0 = ‘the bell is certainly not ringing now’, 10 = ‘the bell is certainly ringing now’.

**Q3.1 Fading.** Esme's expectation gets no reinforcement. `E(1)` = 8, fading rate d = 1.5.
(a) With θ = 5, list `E(t)` cycle by cycle and say after which cycle the simulation is released.
(b) Repeat with θ = 6.
(c) Which Core 2.5 dimension does d stand in for, and what does the Core give for it?

**Q3.2 Observable signs.** An invented *Closing Bell card game*: players hear short chimes and tap ‘closing’ or ‘not yet’. Sort each proposed sign as *recordable and tied to a Core 4.4 tendency* (name the tendency), *recordable but tied to something else*, or *not recordable*.
(a) How often ambiguous chimes are tapped ‘closing’ after players are told the library sometimes closes early.
(b) How many ‘closing’ taps a player keeps making after a clearly ‘not yet’ chime.
(c) The brightness of the room lights during the game.
(d) The exact persistence threshold inside a player.

**Q3.3 Route the question.** Send each question to the integration relation, the persistence rule, the belief prior, or *silent*.
(a) What is `F(t)` formed from?
(b) Why did Esme's expectation of the bell hang on after the clock showed ten to five?
(c) Why was an ambiguous chime heard as the closing bell?
(d) How many milliseconds is one cycle?

**Q3.4 Two records.** Same fixed weights adding to 1: record A (`Input(t)` 7, `Minfo(t)` 5, `Sim(t)` 1, `F(t)` 4.6) and record B (2, 6, 9, `F(t)` 5.3). Find w1, w2, w3, check one record, and write one sentence on what the estimate does not show.

---

## Quarter 4 set — The ticket machine

Invented traveller **Tobi** waits at a station ticket machine with a slow queue behind, expecting the machine to print the ticket (0 = ‘certainly not printing now’, 10 = ‘certainly printing now’). Proposal: **‘add queue length as a fourth argument of integration, with its own weight w4’.**

**Q4.1 Structural argument.** Write the five parts: the change; the manuscript's position (with an exact Core quote and section); permitted or not (Core 4.6, Core 3.4); cost to testability; bounded conclusion.

**Q4.2 Steelman.** Write the strongest case *for* the proposal, one its supporters would sign, in four or five sentences.

**Q4.3 Challenge.** A challenger says: ‘Your argument only works because you assume queue length is sensed. What if Tobi only remembers how long the queue was?’ Write an engaging response.

---

## Teacher answers (teacher only)

### Quarter 1 set

- **Q1.1** (a) `Input(t)`, integration input; (b) `Minfo(t)`, integration input; (c) `Sim(t)`, integration input; (d) `E(t)`, persistence control only — not an integration input; (e) `F(t)`, output of integration; (f) belief prior, cross-cycle constraint, not a momentary variable. Watch for (b) and (f) swapped: (b) is one remembered evening brought forward now; (f) is a constraint built over many winters.
- **Q1.2** (0.5, 0.3, 0.2): 1.5 + 2.1 + 1.2 = **4.8**. (0.2, 0.4, 0.4): 0.6 + 2.8 + 2.4 = **5.8**.
- **Q1.3** 1.0, 1.0, 2.7; `F(t)` = **4.7**. Dominant: `Sim(t)` (2.7). The largest weight (0.5) multiplies the smallest value (2), and dominance is weight × value.
- **Q1.4** (a) Core says (Core 2.5); (b) classroom model adds; (c) classroom model adds (conditional determinism); (d) neither says (no edition gives a cycle length; source tension 2).
- **Q1.5** (a) (0.2, 0.4, 0.4): 0.4 + 2.4 + 2.4 = 5.2, fits. (0.2, 0.8, 0): 0.4 + 4.8 + 0 = 5.2, fits. (0.5, 0.3, 0.2): 1.0 + 1.8 + 1.2 = 4.0, does not fit. (b) Because `Minfo(t)` = `Sim(t)` = 6, F = 2·w1 + 6·(1 − w1) = 6 − 4·w1, so the record fixes w1 = 0.2 but leaves w2 and w3 open (any pair adding to 0.8): the weights are underdetermined. This holds only under the classroom model and says nothing about Ilse.

### Quarter 2 set

- **Q2.1** (a) inside, `Input(t)`; (b) adds a latent stage (an unnamed extra processing step; Core 1.0 "unspecified latent stages"); (c) adds a variable.
- **Q2.2** (a) absorbed: `Input(t)` — it is sound available in the current cycle (Core 2.1 definition of sensory evidence). (b) not absorbed — reach limited: Core 3.4 names "extreme physiological disruption"; no variable is added. Accept "partly absorbed" for (a) only if the masking of kitchen sounds is described as part of what `Input(t)` contains.
- **Q2.3** c1 1.2 + 2.4 + 1.0 = **4.6**, `E` = 7, persist, `Sim(2)` = 5. c2 2.4 + 2.4 + 1.0 = **5.8**, `E` = 4, release, `Sim(3)` = 6. c3 3.2 + 2.8 + 1.2 = **7.2**, `E` = 6, persist, `Sim(4)` = 6. c4 3.6 + 2.8 + 1.2 = **7.6**, `E` = 3, release, `Sim(5)` = 8.
- **Q2.4** (a) T2 in cycle 3: `E(3)` = 6 is at least 5, so the simulation must persist (Core 2.5, "Persistence of Sim(t) into the next cycle depends on E(t)"; threshold 5 is a classroom convention). (b) `Sim(4)` = 7 and therefore `F(4)` = 3.6 + 2.8 + 1.4 = 7.8 are carried errors; her `F(1)`–`F(3)` are correct. (c) `F(4)` = **7.6**.

### Quarter 3 set

- **Q3.1** (a) 8, 6.5, 5, 3.5: `E(3)` = 5 still persists; released after cycle 4. (b) 8, 6.5, 5: released after cycle 3. (c) "Conditions of fading" (Core 2.5); the Core names the dimension and gives no rate, so d is a classroom convention.
- **Q3.2** (a) recordable, tendency (ii) "the biasing force of prior interpretation" (Core 4.4); (b) recordable, tendency (iii) "the role of contradiction in redirecting an active simulation" — or recurrence of content; (c) recordable but tied to something else; (d) not recordable — and the Core does not ask for it (Core 4.6 fixes no scheme).
- **Q3.3** (a) integration relation; (b) persistence rule; (c) belief prior (Core 2.4); (d) silent (source tension 2).
- **Q3.4** With w3 = 1 − w1 − w2: A gives 6w1 + 4w2 = 3.6, so 3w1 + 2w2 = 1.8; B gives −7w1 − 3w2 = −3.7. From A, w2 = 0.9 − 1.5w1; substituting: −7w1 − 2.7 + 4.5w1 = −3.7, so 2.5w1 = 1.0 and w1 = 0.4; w2 = 0.3; w3 = 0.3. Check A: 2.8 + 1.5 + 0.3 = 4.6; B: 0.8 + 1.8 + 2.7 = 5.3. The estimate holds only under the classroom model and its coding; it is not a TFL value (Core 2.5 gives none) and says nothing about Esme.

### Quarter 4 set

- **Q4.1** Model answer. *Change:* `F(t) = Integration[Input(t), Minfo(t), Sim(t), queue]` with weight w4 (a classroom convention, like w1–w3). *Position:* Core 2.5 gives three arguments; Core 3.4: TFL "does not extend beyond the declared variables". *Permitted or not:* a new argument is not one of the Core 4.6 levels ("task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings"), so as stated it is not permitted; but the queue Tobi sees can be absorbed into `Input(t)` (sensory evidence of the "environmental features" constraining the present state, Core 2.1), which needs no change at all. *Testability:* a free w4 or a queue value chosen after seeing the record lets the model fit more records; absorption costs nothing. *Bounded conclusion:* under the Core as written, queue length belongs inside `Input(t)` (or `Minfo(t)` if remembered), not as a fourth argument; this is about the model's structure and says nothing about Tobi.
- **Q4.2** A strong steelman: the queue is a stable, easily recorded feature, so giving it its own weight makes its influence visible in a run; Core 4.6 permits "feature mappings", and naming a feature separately can be read as a mapping; a separate term makes the model easier to check against records where the queue changes and nothing else does. A supporter would sign it if it does not claim the Core already includes queues.
- **Q4.3** Engaging: ‘If Tobi only remembers the queue, it is not in `Input(t)` but in `Minfo(t)` — "previously stored context that becomes relevant again in the present cycle" (Core 2.1). It is still absorbed, so my conclusion that no fourth argument is needed stands; only the mapping changes.’ A reply that repeats the original argument without addressing *remembered* is restating.
