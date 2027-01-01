# Lesson 30 — A New Harbour
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Can we carry the whole method to a case we have not seen, with little support? |
| **By the end** | On a new invented case, with only step headings as support, students assign the declared variables, trace three cycles with T1–T3, write a five-part structural argument about a proposed fourth argument, and finish with a bounded conclusion. |
| **Source** | Core 2.1 Core Variables; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 4.6 Scope of Empirical Specification |
| **Before** | [Lesson 29 — The Whole Structure on One Page](Lesson_29_The_Whole_Structure_On_One_Page.md) |
| **After** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) |
| **Student material** | [Printout](Printouts/Lesson_30_Printout.md) · [Homework](Homework/Lesson_30_Homework.md) |
| **Materials** | Printout 30 (the Gull Point case sheet with seven cards and the record table, the tracing rules card, four step headings and blank space — no frames); students' one-page maps from Lesson 29 |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Everything this year has been practised on Harbour Town with frames and starters. Today the frames come off. The test of a method is whether it travels: a new setting, new numbers, a new proposal, and only four headings — **Variables · Trace · Argument · Bounded conclusion**.

The case (invented): **Gull Point**, a mountain hut. Invented warden **Ash** watches cloud on the pass. Scale (classroom convention C1): 0 = "the pass stays clear", 10 = "cloud arrives now". Weights (0.6, 0.2, 0.2), Sim(1) = 4, θ = 5 — all classroom conventions, not manuscript values.

| Cycle | Input(t) | Minfo(t) | E(t) |
|---|---|---|---|
| 1 | 3 | 5 | 7 |
| 2 | 8 | 5 | 3 |
| 3 | 9 | 6 | 6 |

Reference trace (T1–T3):

| Cycle | Sim(t) | Contributions (0.6·Input, 0.2·Minfo, 0.2·Sim) | F(t) | E(t) vs θ = 5 | Sim(t+1) |
|---|---|---|---|---|---|
| 1 | 4 | 1.8, 1.0, 0.8 | **3.6** | 7 ≥ 5 → persist | 4 |
| 2 | 4 | 4.8, 1.0, 0.8 | **6.6** | 3 < 5 → release | 7 (6.6 rounded) |
| 3 | 7 | 5.4, 1.2, 1.4 | **8.0** | 6 ≥ 5 → persist | 7 |

Proposal to argue: **add "wind speed" as a fourth argument of integration.** It is absorbable: the Core 2.1 table defines `Input(t)` as "Current sensory information available within a temporal cycle, including whatever environmental features constrain the system's present state." Wind on the pass is an environmental feature present now, so it can be coded into Input(t) — a "feature mappings" adaptation (Core 4.6) — without adding a variable. As a separate argument it would break closure (Core 2.1, 3.4) and add a fourth weight.

**The misunderstanding this lesson prevents:** "A new case needs new rules." Nothing about Gull Point needs anything beyond the declared set, T1–T3 and the five-part argument. Students who reach for a new rule (a "wind term", a "mountain factor") are repeating Lesson 11's free-term mistake in a new setting.

## Opening Problem (7 minutes)

Hand out the case sheet. No frame. Students assign each card a role in writing (integration input / persistence control / output / cross-cycle constraint / not a declared variable):

1. The cloud edge visible on the ridge this minute.
2. The hut logbook: cloud reached the pass within an hour on three of the last five afternoons.
3. Expecting cloud to cover the pass within the next few minutes.
4. How intensely the moment registers.
5. The combined current state.
6. A long-held expectation that afternoon cloud always reaches the pass.
7. The colour of the hut's front door.

Answers: 1 Input(t) — integration input; 2 Minfo(t) — integration input; 3 Sim(t) — integration input; 4 E(t) — persistence control; 5 F(t) — output; 6 belief prior — cross-cycle constraint; 7 not a declared variable and not information about the pass — not coded.

Likely errors and responses:
- Card 6 coded as Minfo(t). Ask: is it a specific stored record brought forward this cycle, or a stabilized expectation operating across cycles? (Card 2 is the record; card 6 is the belief prior, Core 2.1, 2.4.)
- Card 7 coded as Input(t) ‘because Ash can see it’. Ask: does it bear on whether cloud arrives? Input(t) is coded on the case's scale; the door says nothing on it.

## Mini-Lesson (11 minutes)

Script: "Four headings, nothing else. Before you start each one, look at your Lesson 29 map and say which box you are using. If you find yourself inventing a rule, stop: that is a sign you've left the map."

Show the four headings and, beside each, the map box it uses: Variables → declared set and roles; Trace → Band 2 (C1–C4) and T1–T3; Argument → closure, Core 4.6 levels, Core 3.4 conditions; Bounded conclusion → Band 3.

### Worked example

A complete, compressed write-up on a familiar case, as a model of length and order: Tamsin's first two cycles from Lesson 13 (weights (0.5, 0.3, 0.2), Sim(1) = 6, θ = 5, classroom conventions) and the proposal ‘add fog thickness as a fourth argument’.

> **Variables.** Input(t): the faint horn and the fog now; Minfo(t): the remembered timetable; Sim(t): expecting departure within a minute; E(t): intensity, persistence only; belief prior: ferries are punctual — not in the bracket.
> **Trace.** c1: 1.0 + 2.4 + 1.2 = 4.6; E = 7 ≥ 5, persist, Sim(2) = 6. c2: 1.5 + 2.4 + 1.2 = 5.1; E = 6 ≥ 5, persist, Sim(3) = 6.
> **Argument.** (1) A fourth argument, fog thickness, with weight w4. (2) Core 2.5 has three arguments; the Core 2.1 table's Input(t) includes "whatever environmental features constrain the system's present state". (3) As a fourth argument: not permitted (closure, Core 3.4). As part of Input(t): permitted, "feature mappings" (Core 4.6). (4) Absorbed, no new weight, testability unchanged; as a fourth argument, one more unknown weight. (5) see below.
> **Bounded conclusion.** Under weights (0.5, 0.3, 0.2) and θ = 5 (classroom conventions), fog thickness belongs inside Input(t), not beside it; the trace says nothing about what Tamsin actually expects.

### Non-example

> Trace correct: 3.6, 6.6, 8.0. Conclusion: Ash will see cloud at 8.0 out of 10, which proves the Core's weights work for mountains.

Correct arithmetic, two overclaims: a model number is read as a fact about a person (Lesson 16), and the weights are called "the Core's" (they are classroom conventions; Core 2.5 names weights with no values).

## Workshop (20 minutes)

### Guided practice

**Variables and Trace** on Gull Point (10 minutes). Support is light by design: the headings, the tracing rules card, and one reminder on the board — *E(t) never enters F(t)*. Circulate with three questions only: "Which rule?", "Which box on your map?", "Persist or release — what is E(t)?" After 7 minutes, check cycle 2 with the class: 4.8 + 1.0 + 0.8 = 6.6; E = 3 < 5, so release; Sim(3) = 7.

Common errors to watch for:
- Keeping Sim = 4 in cycle 3 (forgetting the release) → F(3) would be 5.4 + 1.2 + 0.8 = 7.4, not 8.0. Ask: what does T2 say when E(t) < 5?
- Writing Sim(3) = 6.6 (no rounding) → F(3) = 7.92. Ask: what does C4 say about rounding?
- Adding 0.2·E(t) anywhere → T1.

### Independent application

**Argument and Bounded conclusion** on the wind-speed proposal (10 minutes), alone. Expected answer for the teacher:

1. **Change:** a fourth argument, wind speed W(t), with weight w4, inside the bracket.
2. **Position:** Core 2.5 relation has three arguments; Core 2.1: "The model is fully defined by this declared variable set together with a belief-based prior constraint"; the Core 2.1 table's Input(t) includes "whatever environmental features constrain the system's present state".
3. **Permitted?** As a fourth argument, no — it adds an undeclared variable (Core 3.4 "It does not extend beyond the declared variables"). As part of Input(t), yes — "feature mappings" (Core 4.6). (Lesson 10's word: absorbed.)
4. **Testability:** absorbed, nothing new to fit, a record can contradict a run as before; as a fourth argument, one more unknown weight, so even more weight sets fit the records (Lessons 8, 24); if w4 were chosen after the record, any record would fit (Lesson 11).
5. **Bounded conclusion:** under the Gull Point conventions (weights (0.6, 0.2, 0.2), θ = 5), wind speed should be coded inside Input(t); this shows how to place the factor in the model, not whether wind affects any real warden.

Accept: absorbing a *remembered* wind forecast into Minfo(t) instead, if the student says it is remembered context rather than current evidence.

## Discussion (8 minutes)

1. In cycle 2, Sim jumps from 4 to 7. What does that show, and what does it not show?
   *Expected reasoning:* Under these conventions, once E(t) fell below θ the simulation was replaced by the rounded F(t), so the expectation tracked the new evidence. It does not show anything about Ash or real cloud; with θ = 3 the simulation would have persisted (E = 3 ≥ 3). Common wrong answer: ‘Ash changed their mind.’ Respond: the model has no Ash in it — only coded values under conventions (Lesson 16).
2. Which box on your Lesson 29 map did you use most, and where did you have to leave the map?
   *Expected reasoning:* Most use the T1–T3 card and the Core 4.6 levels. A strong answer notices that nothing outside the map was needed. Common wrong answer: ‘I needed a wind rule the map doesn't have.’ Respond: name the rule they invented and trace it back to closure — wind was absorbed into Input(t), so no new rule was needed.
3. Is wind speed Input(t) or Minfo(t)?
   *Expected reasoning:* Current wind = Input(t) (present evidence); a remembered forecast = Minfo(t) (stored context brought forward). The coding depends on what the case says, which is why part 1 must state the change exactly. Common wrong answer: "Either, it doesn't matter." Respond: it changes which weight multiplies it, so it changes F(t).

## Exit and Close (4 minutes)

**Exit ticket**
1. Suppose E(2) had been 5 instead of 3. What is Sim(3), and what is F(3)?
2. Which Core 2.1 phrase lets wind speed be coded into Input(t)?
3. Write one bounded sentence about the Gull Point trace.

**Answers**
1. E = 5 ≥ 5 → persist, Sim(3) = 4; F(3) = 5.4 + 1.2 + 0.8 = **7.4**.
2. Input(t) includes "whatever environmental features constrain the system's present state" (Core 2.1 table).
3. For example: ‘Under weights (0.6, 0.2, 0.2), θ = 5 and the release rule (classroom conventions), the model's F(t) rises from 3.6 to 8.0 and the simulation is replaced once, after cycle 2; this says nothing about any real warden or cloud.’

Close: "The project is due now, and the quarter test comes next, in its own period. After that: the practice final, where we find our gaps by item type, and then the final."

## Support and extension

**Support.** For students who stall on the blank page, give only the first row of the trace table (headings and cycle 1) and the five argument part names — no starters. If a student cannot begin the argument, ask them to write part 1 only and check it against their map's closure box.

**Extension.** Find the largest whole-number θ for which the Gull Point simulation is never released in cycles 1–3, and the smallest for which it is already released after cycle 1. (Answers: θ = 3 — with θ ≤ 3 it persists in all three cycles, since the lowest E is 3; θ = 8 — from θ = 8 up it is released after cycle 1, since E(1) = 7.) Then state, for each, which part of the bounded conclusion has to change.

## Homework notes

[Homework 30](Homework/Lesson_30_Homework.md), invented **Brackenridge orchard**; invented keeper **Agnes** watching for frost (0 = "no frost tonight", 10 = "frost certain"). Weights (0.4, 0.4, 0.2), Sim(1) = 3, θ = 5 (classroom conventions); rows (Input, Minfo, E): (5, 3, 8), (7, 6, 4), (8, 6, 2).

- **Task 1 (1 point).** Card ‘the thermometer at the orchard gate reads near freezing now’ → Input(t) (current evidence), not Minfo(t). Card ‘last winter's frost dates in the orchard book’ → Minfo(t). Both needed for the point.
- **Task 2 (2 points).** c1: 2.0 + 1.2 + 0.6 = **3.8**, E = 8 → persist, Sim(2) = 3 (½). c2: 2.8 + 2.4 + 0.6 = **5.8**, E = 4 → release, Sim(3) = 6 (1: the release and the rounding are the step this task checks). c3: 3.2 + 2.4 + 1.2 = **6.8**, E = 2 → release, Sim(4) = 7 (½). Carry errors forward: a student who keeps Sim(3) = 3 gets F(3) = 6.2 and loses only the cycle-2 point.
- **Task 3 (1 point).** With Sim(1) = 6: F(1) = 2.0 + 1.2 + 1.2 = **4.4** (persist, Sim(2) = 6); F(2) = 2.8 + 2.4 + 1.2 = **6.4** (release, Sim(3) = 6); F(3) = 3.2 + 2.4 + 1.2 = **6.8**, the same as in Task 2 (½ for the three values). Explanation (½): E(2) = 4 is below 5 in both runs, so after cycle 2 the simulation is replaced by F(2) rounded; 5.8 and 6.4 both round to 6, so from cycle 3 on the two runs carry the same Sim and the starting value no longer matters. Strong answers add that this holds for these codes and conventions only: had F(2) rounded differently, or had there been no release, the starting value would still show in F(3).
- **Task 4 (1 point).** A bounded conclusion naming the conventions (weights, θ = 5, release with rounding) and saying the traces show nothing about any real orchard or keeper.
