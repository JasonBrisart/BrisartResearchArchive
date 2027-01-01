# Grade 10 Final Examination — The Gate and the Commitments
**Grade 10** · The Gate and the Commitments · **Quarter 4** · **50 minutes** · **50 points**

Name: ______  Date: ______

Ten items on new invented cases; use the Lesson 32 cover sheet and conventions card stapled to the front, show the working for every number, name the section for every source claim, and label every invented number as a classroom convention.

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

**1.** Grindle Hill observatory (invented). Oriel, the night assistant (a model character), forms an expectation of how much cloud will cover the telescope's view at midnight, on a 0–10 scale. The simulation formed in cycle 1 has value 6. In cycle 2, Input = 9 and Minfo = 3; if nothing is carried, cycle 2 would use a fresh simulation of value 1. Condition A: E(1) = 8. Condition B: E(1) = 2. (a) Which simulation is integrated in cycle 2 under each condition, and why? (b) Compute F(2) under each condition. (c) E(1) does not appear in the integration relation. Explain, with a section, how it still changed F(2). *(6 points)*

**2.** An invented study app shows a "quote of the day": *"Affect is one of the things integrated in every cycle." — Core 2.5.* (a) Is this a quotation from Core 2.5? Say what Core 2.5 actually says about affect and integration. (b) Which Core passage comes closest to the app's sentence? Say where it is. (c) Write the line the app should show instead. *(4 points)*

**3.** Hollin Lab (invented) showed an ambiguous display three times. Volunteers were given a planted expectation about the display for the first time immediately before showing 1. Affective intensity was recorded on its own scale, and volunteers were grouped as high-E or low-E. For each showing, the lab also coded whether the planted expectation was still being carried in each condition (Y or N). The gap is the interpretation-shift score (0–10) in the high-E condition minus the score in the low-E condition; (classroom convention) a gap whose size is at least 1.0 is treated as a difference. *(5 points)*

| Pattern | Gap, showing 1 | Gap, showing 2 | Gap, showing 3 | Still carried, high E (showings 1, 2, 3) | Still carried, low E (showings 1, 2, 3) |
|---|---|---|---|---|---|
| U | 0.2 | 1.5 | 1.8 | Y, Y, Y | Y, N, N |
| V | 0.1 | 1.4 | 1.6 | Y, N, N | Y, N, N |
| W | 1.3 | 1.2 | 1.4 | Y, Y, Y | Y, Y, Y |
| X | 0.0 | 0.1 | 0.0 | Y, Y, Y | Y, N, N |

(a) Which patterns count against Core 2.3? Justify each one. (b) Which claim does Pattern X bear on, and why? (c) A classmate says Pattern U confirms Core 2.3. Answer in one sentence.

**4.** Ormesby signal tower (invented). A model signal-keeper holds the expectation *the swing bridge will jam* for eight windows under unresolved contradiction. The modeller's rule (classroom convention) raises E by 1 per window with an added bound at 10. The expectation began at E = 10, so the recorded series is 10, 10, 10, 10, 10, 10, 10, 10; without the bound it would have been 10, 11, 12, 13, 14, 15, 16, 17. The simulation recurs in every window, and the mismatch with the input is high in every window. (a) Classify the recorded series with the regime classification card printed above. (b) Does your answer to (a) show that this loop is not escalating? Explain, using the dimensions Core 3.1 says define a regime. (c) Does the bound end the simulation's persistence? Explain with the threshold. (d) Is a ceiling on E(t) a manuscript claim? *(5 points)*

**5.** The invented **Saltmarsh** variant of the classroom model keeps fixed cycles, distinguishable simulation content, a belief prior that constrains retrieval under ambiguity, and a rule by which contradiction can revise or release the active expectation. It changes two things. Change 1: E(t) is recorded on a 1–5 scale, and a simulation is carried if E(t) ≥ 2. Change 2: E(t) is no longer measured at all; at each cycle it is set to 2 more than the number of cycles the current simulation has already been carried. (a) Which Core 3.4 defining condition, and which Core 3.4 structural requirement, does Saltmarsh lose? Explain what Change 2 does to carry-over. (b) Does Change 1 remove a defining condition? (c) Does Saltmarsh still count as TFL? Give the section that decides. *(5 points)*

**6.** (a) A class adapting the classroom model for the Grindle Hill task suggests: *E(t) stays on its 0–10 scale, but the carry-over threshold is raised to E(t) ≥ 11 (it is 4 in the classroom model), so that only the very strongest expectations are ever carried.* Rule on this proposal under Core 4.6: name the category it falls under, say whether it is permitted, and give the reason. (b) An invented science-fair poster says: *TFL shows therapists how to break a worry loop.* Say what is wrong, with a section, and rewrite the sentence accurately. *(5 points)*

**7.** Ravensworth weather desk (invented). Model forecasters hold the expectation *sea fog lingers past noon*, and clear-sky readings from the coast keep arriving through the morning to contradict it. Core 4.1 states a resolution-through-contradiction prediction: "When contradiction intensifies, the model is expected to reduce the continuity of the active simulation unless belief and affective support maintain reinterpretation, in which case the loop shifts toward simulation revision rather than simple disappearance." (a) The *unless* part makes a claim of its own. Describe a weather-desk observation that would tell against that part alone: say how strong the forecasters' belief and affective support must be, which two situations you would compare, and what you would have to see. (b) An invented report offers this as a counter-observation: *Forecasters with strong belief and affective support behind the fog expectation received a rising run of clear-sky readings. By noon the sentence "fog lingers past noon" no longer appeared in their notes, so the expectation simply disappeared.* The report's coder searched the notes only for that exact sentence. Explain why the report does not count against the prediction. *(5 points)*

**8.** Team Merganser's Gate Box protocol (invented): *Start E at 7. Roll one die per step and move E by the Gate Box card. The count is the number of rolls up to and including the one on which E first falls below 4. Do eight runs. If the die lands off the table, roll it again.* (a) Name one decision a stranger running this protocol would have to guess at, and write the repaired line. (b) The eight runs took 2, 5, 3, 9, 2, 4, 3 and 6 rolls. Give the mean, the median and the range, with working. (c) Report the eight runs in one sentence that describes without explaining. *(6 points)*

**9.** Fellside trail-guide study (invented; no real walkers). Invented walkers read a trail-guide entry about a collapsed footbridge, written either in an alarming style or in a neutral style (a property of the text, not of any walker). A month later each walker planned a route on a map that either showed the same footbridge symbol (high cue overlap) or did not (low cue overlap). Outcome: the walker's route note mentions the collapsed bridge. *(5 points)*

| n = 20 per cell | High cue overlap | Low cue overlap |
|---|---|---|
| Alarming entry | 17 | 7 |
| Neutral entry | 9 | 6 |

(a) Compute the four percentages, the cue difference for each entry style, and the interaction. (b) Write a bounded conclusion. (c) A classmate plans to "check" this result in the extended Gate Box: stored E 9 for the alarming entry and stored E 5 for the neutral one, a high cue for the map with the symbol and a low cue for the map without it, and the outcome *re-entered at the first cue*. Give the model's chance of reentry in each of the four cells and the model's interaction, and say why neither a match nor a mismatch with the walkers' table would bear on the trail-guide study.

**10.** For each statement, say whether the Core makes it or only the Exploratory Edition does, with the section(s). Where only the Exploratory Edition makes it, add what Core 5.4 says that bears on it. *(4 points)*
- (a) *TFL presents itself as one constrained part of a larger account of cognition, not as a complete account of the mind.*
- (b) *TFL locates integration at the point where cortical and subcortical signals converge.*
