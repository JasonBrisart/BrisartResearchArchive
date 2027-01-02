# Grade 10 Final Examination — The Gate and the Commitments
**Grade 10** · The Gate and the Commitments · **Quarter 4** · **50 minutes** · **50 points**

Name: ______  Date: ______

Ten items on new invented cases. Show all working, give a section for each source claim, and label invented numbers as conventions.

## Conventions for this paper (classroom conventions, not manuscript values)

These are the conventions on the Lesson 32 card: the classroom model, the Gate Box, the extended Gate Box rule from Lessons 27–28 (for Item 9) and the Lesson 7 regime classification card (for Item 4).

- **Integration model:** F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t), all on 0–10 scales.
- **Threshold:** Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4; otherwise cycle t+1 uses the fresh simulation given in the item.
- **Fading and escalation in traces:** as stated in each item.
- **Gate Box:** each roll of one die: 1–3, E falls by 1; 4–5, E falls by 2; 6, E rises by 1 (never above 10). Outcome: rolls until E first falls below 4, counting the roll that crosses.
- **Extended Gate Box (reentry):** stored E = start E; after release, at a cue roll one die; reentry if **stored E + overlap + die ≥ 13**; low overlap = 2, high overlap = 5.
- **Regime classification card (Lesson 7):**

| Regime | Simulation recurrence | E(t) across the record | Mismatch with input |
|---|---|---|---|
| Rapid resolution | stops within the first half of the record and does not return | falls below the threshold of 4 | contradiction present before the simulation stops |
| Sustained recurrence | recurs in every window | roughly steady: last value within 1 of the first | low throughout |
| Escalation | recurs in every window | rises: last value at least 3 above the first | high and unresolved |
| Too short to classify | fewer than 6 windows recorded | — | — |

"—" means no active simulation, so no mismatch to record. The cut-offs (first half, within 1, at least 3, 6 windows) are classroom conventions.
- **The Core's own relations** (Core 2.5): `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` and "Persistence of Sim(t) into the next cycle depends on E(t)".

---

**1.** Grindle Hill observatory (invented): Oriel, a model night assistant, expects the midnight cloud cover (0–10). The cycle-1 simulation is 6. Cycle 2: Input 9, Minfo 3; fresh simulation 1 if nothing is carried. Condition A: E(1) = 8. Condition B: E(1) = 2. (a) Which simulation enters cycle 2 in each condition, and why? (b) Compute F(2) in each. (c) E(1) is not in the integration relation. Explain, with a section, how it still changed F(2). *(6 points)*

**2.** A study app (invented) shows a quote of the day: *"Affect is one of the things integrated in every cycle." — Core 2.5.* (a) Is this a Core 2.5 quotation? Say what Core 2.5 says about affect and integration. (b) Which Core passage comes closest to it, and where is it? (c) Write the line the app should show instead. *(4 points)*

**3.** Hollin Lab (invented) showed an ambiguous display three times; volunteers first met a planted expectation just before showing 1. They were grouped by recorded affective intensity (high-E, low-E); the lab coded whether each group still carried the expectation (Y/N). Gap = high-E minus low-E interpretation-shift score; a gap of 1.0 or more in size counts as a difference (classroom convention). *(5 points)*

| Pattern | Gap at showing 1 | at 2 | at 3 | Carried, high E (at 1, 2, 3) | Carried, low E (at 1, 2, 3) |
|---|---|---|---|---|---|
| U | 0.2 | 1.5 | 1.8 | Y, Y, Y | Y, N, N |
| V | 0.1 | 1.4 | 1.6 | Y, N, N | Y, N, N |
| W | 1.3 | 1.2 | 1.4 | Y, Y, Y | Y, Y, Y |
| X | 0.0 | 0.1 | 0.0 | Y, Y, Y | Y, N, N |

(a) Which patterns count against Core 2.3? Justify each. (b) Which claim does Pattern X bear on, and why? (c) Does Pattern U confirm Core 2.3? One sentence.

**4.** Ormesby signal tower (invented): a model signal-keeper holds *the swing bridge will jam* for eight windows under unresolved contradiction. E rises by 1 per window under an added bound of 10 (classroom conventions); it began at 10, so all eight windows show E = 10. The simulation recurs and mismatch is high in every window. (a) Classify the record with the regime card above. (b) Does (a) show that the loop is not escalating? Use the dimensions Core 3.1 says define a regime. (c) Does the bound end persistence? Use the threshold. (d) Is a ceiling on E(t) a manuscript claim? *(5 points)*

**5.** The invented **Saltmarsh** variant of the classroom model changes two things. Change 1: E(t) is on a 1–5 scale, and a simulation is carried if E(t) ≥ 2. Change 2: E(t) is no longer measured; each cycle it is set to 2 more than the number of cycles the current simulation has been carried. (a) Which Core 3.4 defining condition and structural requirement does Saltmarsh lose? What does Change 2 do to carry-over? (b) Does Change 1 remove a defining condition? (c) Is Saltmarsh still TFL? Give the deciding section. *(5 points)*

**6.** (a) A class adapting the model proposes: *keep E(t) on its 0–10 scale but raise the carry-over threshold from 4 to E(t) ≥ 11, so only the strongest expectations are carried.* Rule on it under Core 4.6: its category, permitted or not, and the reason. (b) A science-fair poster (invented) says: *TFL shows therapists how to break a worry loop.* Say what is wrong, with a section, and rewrite it. *(5 points)*

**7.** Ravensworth weather desk (invented): model forecasters expect *sea fog lingers past noon*; clear-sky readings keep contradicting it. Core 4.1 predicts: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance." (a) Describe an observation that would tell against the *unless* part alone: the level of belief and affective support, the two situations compared, and what you would have to see. (b) An invented report: *with strong belief and affective support, a rising run of clear-sky readings arrived; by noon "fog lingers past noon" no longer appeared in the notes, so the expectation simply disappeared.* The coder searched only for that exact sentence. Why does it not count against the prediction? *(5 points)*

**8.** Team Merganser's Gate Box protocol (invented): *Start E at 7. Roll one die per step and move E by the card. Count the rolls up to and including the one on which E first falls below 4. Do eight runs. If the die lands off the table, roll it again.* (a) Name one decision a stranger would have to guess at, and write the repaired line. (b) The runs took 2, 5, 3, 9, 2, 4, 3 and 6 rolls. Give the mean, median and range, with working. (c) Report the runs in one sentence that describes without explaining. *(6 points)*

**9.** Fellside trail-guide study (invented walkers): an entry about a collapsed footbridge was written in an alarming or a neutral style (a property of the text). A month later each walker planned a route on a map with the same footbridge symbol (high cue overlap) or without it (low). Outcome: the route note mentions the bridge. *(5 points)*

| n = 20 per cell | High overlap | Low overlap |
|---|---|---|
| Alarming entry | 17 | 7 |
| Neutral entry | 9 | 6 |

(a) Compute the four percentages, the cue difference for each style, and the interaction. (b) Write a bounded conclusion. (c) A classmate will "check" this in the extended Gate Box: stored E 9 (alarming) or 5 (neutral), a high cue (symbol) or a low cue (no symbol), outcome *re-entered at the first cue*. Give the model's four reentry chances and its interaction; why would neither a match nor a mismatch bear on the trail-guide study?

**10.** Is each statement the Core's, or only the Exploratory Edition's? Give sections; for an Exploratory-only one, add what Core 5.4 says that bears on it. *(4 points)*
- (a) *TFL presents itself as one constrained part of a larger account of cognition, not a complete account of the mind.*
- (b) *TFL locates integration where cortical and subcortical signals converge.*
