# Lesson 12 — Permitted Adaptations
**Grade 10** · The Gate and the Commitments · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | Which changes does Core 4.6 allow, and which does it forbid? |
| **By the end** | Students rule on proposed changes to the classroom model using the two Core 4.6 lists, name the permitted category or the element a forbidden change eliminates, and recognise a change that sits in a permitted category but still eliminates a protected element. |
| **Source** | Core 4.6 Scope of Empirical Specification; Core 3.4 Variable Closure and Boundary Conditions; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 11 — Five Defining Conditions](Lesson_11_Five_Defining_Conditions.md) |
| **After** | [Lesson 13 — Commitment, Prediction or Convention?](Lesson_13_Commitment_Prediction_Or_Convention.md) |
| **Student material** | [Printout](Printouts/Lesson_12_Printout.md) · [Homework](Homework/Lesson_12_Homework.md) |
| **Materials** | Printout (the Core 4.6 passage, the two-list ruling card, eight proposals from the invented Northgate bus-timetable teams); the Q2 project proposal sheet (students begin their ruling table today) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Core 4.6 is the Core's own answer to the question *what may someone change when they build a version of TFL?*

> "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings. Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." (Core 4.6)

**Permitted adaptation** (course definition): a change Core 4.6 allows (task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, signal-processing settings).

The ruling card:

| Permitted (7 categories) | In the classroom model, for example | Not permitted if it eliminates … (6 elements) |
|---|---|---|
| task materials | ferry cards replaced by bus cards | fixed temporal windows |
| feature mappings | "minutes late" turned into the 0–10 scale | content-identifiable simulation |
| retrieval functions | which past days are looked up for a given weather | affective persistence |
| parameter values | threshold 4, weights 0.5/0.3/0.2 | belief-constrained retrieval |
| coding labels | calling Sim(t) a "forecast card" | contradiction-driven updating or suppression |
| equivalent measurement channels | a stopwatch instead of a bell and tally sheet | meaningful comparison against simpler alternatives |
| signal-processing settings | smoothing a recorded trace |  |

The six protected elements are close to Core 3.4's five defining conditions (Lesson 11), with one addition: the comparison with simpler accounts. Core 4.6 names those accounts (uncertainty-only, arousal-only, habit-based); Grade 11 studies them. Today students need only that a version which drops all comparison is not permitted.

The key move, and **the misunderstanding this lesson prevents**: the two lists are not alternatives where finding a category ends the job. A change can sit in a permitted category and still eliminate a protected element. A new retrieval function is permitted; a new retrieval function that ignores the belief prior eliminates belief-constrained retrieval and is not permitted. Every ruling therefore checks both lists.

Two more points to make in passing:
- Core 4.6 says "fixed temporal windows" but neither edition gives a window length. A rendering must fix its windows; the length it picks is a parameter value and a classroom convention. The course uses one rule for cycles of varying length in every key and rubric: under Core 4.6 a length not fixed in advance always eliminates fixed temporal windows (Proposal 5 below); whether it also loses Core 3.4's "bounded cycles" is arguable (the cycles still end, but their end is not set in advance), and either reading is credited when argued. A model with no cycles at all loses bounded cycles on every reading (Lesson 11, Variant P).
- A permitted adaptation is still only a rendering: "Any public rendering of the loop should therefore be read only as one illustrative expression of the framework rather than as the framework itself." (Core 4.6)

## Opening Problem (7 minutes)

Board:

> A football league's rule book allows clubs to choose their kit colours, their ball brand and their pitch length (within limits). It forbids removing the goalkeeper or the offside rule.
> A club proposes: *Our goalkeeper will wear a red shirt and will be allowed to stand anywhere, including up front, with no goalkeeper rules at all.*
> Allowed?

Pairs answer in 2 minutes. Likely answers:
- "Allowed: kit colour is on the permitted list." Ask what else the proposal changes.
- "Forbidden: it removes the goalkeeper's role." This is the strong answer: one part (kit colour) is permitted; another part eliminates a protected element.

Bridge: *Core 4.6 has the same two lists. Today you rule on proposals using both of them.*

## Mini-Lesson (11 minutes)

Read Core 4.6 aloud while students tick the seven permitted categories and circle the six protected elements on the printout.

Script: *Every ruling has three steps. First, which permitted category does the change belong to? Second, does it eliminate any protected element? Third, the ruling: permitted with its category, or not permitted with the element it eliminates. If step two finds an eliminated element, the ruling is "not permitted" even if step one found a category.*

### Worked example

**Proposal 1 (Northgate Team Amber).** *Change the persistence threshold from E(t) ≥ 4 to E(t) ≥ 5.*

1. Category: **parameter values**. Core 2.5 names "A persistence threshold" without a value; 4 and 5 are both classroom conventions.
2. Protected elements: E(t) still decides carry-over, so affective persistence remains; nothing else is touched.
3. Ruling: **permitted (parameter values).**

### Non-example

**Team Silver's proposal.** *New retrieval rule: whatever the weather, look up only the most recent weekday, ignoring any belief prior.*

Step 1 finds a category, retrieval functions, and many students stop there and write "permitted". Step 2 shows the rule removes the belief prior's role when input is unclear: it eliminates **belief-constrained retrieval**. Ruling: **not permitted**. Compare Proposal 7 below, which changes the retrieval function and keeps the belief prior.

## Workshop (20 minutes)

### Guided practice

Context (printout): the invented Northgate school teams are adapting the classroom model so that it describes a bus-stop announcer's expectation of whether the number 12 bus will be late. Rule on Proposals 2–5 together. Table headings: *Proposal · Permitted category (if any) · Protected element eliminated (if any) · Ruling.*

| Proposal | Expected ruling |
|---|---|
| 2. Rename Sim(t) the "forecast card" on all worksheets. | Permitted: coding labels. |
| 3. Drop the contradiction step: when the arrival board shows the bus is on time, nothing happens to the active forecast; it only fades. | Not permitted: eliminates contradiction-driven updating or suppression. |
| 4. Mark the end of each window with a stopwatch instead of a bell and a tally sheet; windows stay the same length. | Permitted: equivalent measurement channels. |
| 5. Let each trial use windows of any length, decided on the spot by whoever is running it. | Not permitted: eliminates fixed temporal windows. |

Support: for Proposal 5 ask, *after this change, is there still a fixed window?* For Proposal 4 ask, *does the stopwatch measure the same thing the bell marked?*

### Independent application

Proposals 6–8 alone, same table.

| Proposal | Expected ruling |
|---|---|
| 6. Report only how closely the model's forecasts match the timetable data; do not compare it with any simpler account. | Not permitted: eliminates meaningful comparison against simpler alternatives. |
| 7. Replace the memory lookup table: retrieve the three past days with the most similar weather; when the weather reading is unclear, the belief prior (*rain means lateness*) decides which of the three counts most. | Permitted: retrieval functions (belief-constrained retrieval kept). |
| 8. Smooth the recorded forecast values with a three-window moving average before plotting them. | Permitted: signal-processing settings. |

Worked check for Proposal 8, if students ask what smoothing does: forecast values 4, 6, 5, 9, 7, 3 give three-window averages 5.0, 6.67 (to 2 d.p.), 7.0, 6.33 (to 2 d.p.). The averages describe the recorded trace; the model's own Sim(t) values are unchanged.

## Discussion (8 minutes)

1. *Core 4.6 requires fixed temporal windows, but the Core never says how long a window is. Is that a contradiction?*

   *Expected reasoning:* No. *Fixed* means a rendering must commit to its windows; the length is left open (no numbers: tension 2 from Quarter 1). Picking a length is a parameter value and must be labelled as a convention.

   *Common wrong answer:* The Core forgot to give a length.

   *Response:* Leaving values open is what Core 4.6 says it does ("leaving specific empirical renderings open").

2. *If a team's adaptation is fully permitted and its model fits the bus data well, has it shown that TFL is right?*

   *Expected reasoning:* No. A permitted adaptation is "one illustrative expression of the framework rather than as the framework itself" (Core 4.6), and a good fit says nothing until it is compared with simpler accounts, which Core 4.6 requires.

   *Common wrong answer:* Yes, because it followed the rules.

   *Response:* Ask what a simpler account would have predicted on the same data; until that is checked, the fit shows only that the rendering is permitted.

3. *Proposal 7 and Team Silver's proposal both change the retrieval function. What decides that one is permitted and the other is not?*

   *Expected reasoning:* Both sit in the retrieval-functions category, so step 1 cannot separate them. Step 2 does: Proposal 7 still lets the belief prior decide when input is unclear, so belief-constrained retrieval survives; Team Silver's rule ignores the belief prior whatever the weather, so it eliminates belief-constrained retrieval (Core 4.6, second list).

   *Common wrong answer:* "Proposal 7 is permitted because it uses more past days, so it is more realistic."

   *Response:* Realism is not the test. Ask: in each proposal, when the input is unclear, does the belief prior still constrain what is retrieved? The answer to that question decides the ruling.

## Exit and Close (4 minutes)

**Exit ticket**
1. *Feature mapping: count each 2 minutes of lateness as 1 point on the 0–10 scale, capped at 10.* Ruling and category?
2. *Store the forecast only as "worried" or "not worried"; which bus outcome was expected is not recorded.* Ruling and reason?

**Answers**
1. Permitted: feature mappings (the cap and the 2-minute step are classroom conventions).
2. Not permitted: eliminates content-identifiable simulation.

Close: *Quiz next period on Lessons 9 to 12. Then we sort the Core's statements into kinds: some are commitments, some are predictions, and some numbers on our cards are not the Core's at all.* Project: students should now complete the ruling column of their Adaptation Ruling table.

## Support and extension

- **Support:** give students the ruling card as a cut-out with the seven categories on green and the six protected elements on red; for each proposal they place it on a green card first, then check every red card one by one.
- **Extension:** Core 4.6 lists "parameter values" as permitted. Write a proposal that only changes a parameter value but leaves affective persistence with no practical effect (for example, a persistence threshold of E(t) ≥ 0, so every simulation is carried whatever E(t) is). Argue whether it is permitted, citing both lists.

## Homework notes

The homework uses invented proposals for adapting the classroom model to a canteen-queue task. None of them repeats a proposal ruled in the lesson.

- **Task 1 (3 points, 1 each; ruling and category or eliminated element both needed):** (a) *photographs of the canteen instead of drawn cards* → permitted, task materials. (b) *compare the model only with itself at thresholds 4 and 6* → not permitted, eliminates meaningful comparison against simpler alternatives: two settings of the same model are not a simpler account, so no comparison of the kind Core 4.6 requires remains (accept *no uncertainty-only, arousal-only or habit-based alternative is compared*). (c) *E(t) entered with a slider instead of written on the sheet* → permitted, equivalent measurement channels (accept coding labels only with a reason that the value recorded is unchanged).
- **Task 2 (2 points):** the change sits in a permitted category, coding labels (1 point). It is still not permitted because it eliminates content-identifiable simulation: Monday's two forecasts, "door" and "tills", become the same card, "QUEUE", so a later cycle cannot tell whether the same forecast came back or a different one replaced it (1 point; the Monday example or an equivalent argument is needed). A student who calls it a feature mapping and then finds the same eliminated element earns both points.
