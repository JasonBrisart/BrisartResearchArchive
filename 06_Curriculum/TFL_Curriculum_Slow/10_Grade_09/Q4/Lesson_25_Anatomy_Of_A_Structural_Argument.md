# Lesson 25 — Anatomy of a Structural Argument
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | How do we argue about a proposed change to the model, step by step? |
| **By the end** | Students write all five parts of a structural argument about a proposed change, decide whether it is a permitted adaptation by quoting the matching Core 4.6 phrase or Core 3.4 condition, and state what the change does to testability. |
| **Source** | Core 1.0 Introduction; Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 4.6 Scope of Empirical Specification |
| **Before** | [Lesson 24 — Two Records Fix the Weights](../Q3/Lesson_24_Two_Records_Fix_The_Weights.md) |
| **After** | [Lesson 26 — The Strongest Other Side](Lesson_26_The_Strongest_Other_Side.md) |
| **Student material** | [Printout](Printouts/Lesson_25_Printout.md) · [Homework](Homework/Lesson_25_Homework.md) · [Q4 Project](Project/Q4_Project.md) (set today) |
| **Materials** | Printout 25 (three proposal cards, the five-part argument frame, the Core 4.6 and Core 3.4 quote strip, Dev's worked table); one copy of the Q4 Project sheet per student; board space for two columns headed "about the world" and "about the model's structure" |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

All year students have kept three things apart: what the Core commits to, what the classroom model adds, and what neither says. This quarter turns that habit into one argumentative form. A **structural argument** is an argument about a proposed modification with five parts: the change, the manuscript's position, permitted-or-not (Core 4.6, 3.4), cost to testability, bounded conclusion.

1. **The change.** Say exactly what is added, removed or altered, and where: inside the integration bracket, in the persistence rule, in a classroom convention (scale, weights, threshold, rounding, fading), or in the framework's commitments.
2. **The manuscript's position.** Quote what the Core says on that point, with the section — or say that it is silent.
3. **Permitted or not.** The Core states the test itself: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings" (Core 4.6). A **permitted adaptation** is a change the Core allows "at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings" (Core 4.6). The same section lists what may not be removed: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives" (Core 4.6). (The last item, comparison with simpler accounts, is studied in Grade 11.) Core 3.4 adds the five defining conditions: "bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release", and warns: "If these conditions are removed, the resulting account no longer preserves TFL as described here." (Core 3.4)
4. **Cost to testability.** Recall Lesson 11's **testable claim**: a claim that some possible record could contradict. Ask: does the change add a value that can be chosen after seeing the record? Does it remove a rule that a record could break? Or does it only re-express the same model?
5. **Bounded conclusion.** Say what the argument shows, under which conventions, and what it does not show (Lesson 16).

A change can sit at two levels. Some proposals change only the classroom model's conventions — the 0–10 scale, the weights (0.5, 0.3, 0.2), θ = 5 (each a classroom convention, not a manuscript value). Others change what the Core itself commits to, such as what enters integration. The permitted-adaptation test is what tells the levels apart.

**Tension 1, recalled.** A proposal to let affect shape integration can point to the second Core 2.1 table, where the current state "reflects the best available integration of input, memory, simulation, and affect." The first Core 2.1 table marks `E(t)` "Persistence control only — not an integration input", Core 2.3 says affect "does not alter integration weighting", and Core 2.5 says "Affective state is deliberately absent from this relation." The course has used `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` as the declared rule since Lesson 2, because three passages state it directly and one table row conflicts with them. A structural argument must disclose the conflict, not hide it.

**The misunderstanding this lesson prevents:** ‘If the Core never mentions a change, the change is forbidden.’ The Core never mentions a 0–100 scale, yet coding labels are explicitly permitted. Silence is not prohibition; the test is the *level* at which the change operates and whether it removes a defining condition.

## Opening Problem (7 minutes)

Project the three proposal cards from the invented Harbour Town Model Club:

- **Card A.** Code Input(t), Minfo(t), Sim(t) and F(t) on 0–100 instead of 0–10.
- **Card B** (from invented student Dev). Let E(t) scale the weights: the stronger the moment registers, the more Sim(t) counts.
- **Card C.** Add a "luck" term to F(t) for cycles where the trace does not match the record.

Students write *keep* or *reject* for each card in one minute, then one sentence of reason for one card. Collect reasons aloud and sort them on the board into two columns: **about the world** and **about the model's structure**.

Likely answers and what to do:
- ‘Reject C — luck isn’t real.’ Goes in *about the world*. Ask: ‘Suppose luck were real. Would the model still have a problem?’ This sets up the testability step.
- ‘Keep B — emotions obviously change what we pay attention to.’ *About the world.* Say: ‘Maybe. Today we ask what the Core says about it, which is a different question.’
- ‘Keep A — 0–100 is more precise.’ *About the model's structure* (a coding choice). Keep it for the guided practice.
- ‘Reject A — the Core uses 0–10.’ Correct this gently: the Core gives no scale at all; 0–10 is our classroom convention (C1). Leave the card up; it returns in the Workshop.

Close the opening: ‘Today only the right-hand column counts. We will build an argument that someone who likes the proposal and someone who dislikes it could both check.’

## Mini-Lesson (11 minutes)

Script (teacher's voice, short):

"A structural argument does not ask whether a proposal is realistic. It asks five questions in order. What exactly changes? What does the Core say about that spot? Is the change at a level the Core permits? What happens to our ability to be contradicted by a record? And what, exactly, have we shown?

Part three has a test written into the Core itself — Core 4.6 lists the permitted levels and the features that may not be eliminated. Read the strip with me." Read the two Core 4.6 sentences and the Core 3.4 defining conditions aloud from the quote strip.

One warning: ‘parameter values’ means a number set for a run — like changing w1 from 0.5 to 0.4. It does not cover a new rule that makes the weights move with something else.

### Worked example

Dev's Card B, made precise and argued in five parts. Write each part on the board as you go.

**1. The change.** In the classroom model, the weight on Sim(t) becomes w3 = 0.2 × E(t) ÷ 5, then all three weights are rescaled to add to 1. (The 0.2 and the divisor 5 are Dev's choices — classroom conventions, not manuscript values.)

Work it on Tamsin's Lesson 3 cycle, Input 2, Minfo 8, Sim 6, base weights (0.5, 0.3, 0.2) (classroom convention, not a manuscript value):

| E(t) | w3 before rescaling | Sum of weights | F(t) |
|---|---|---|---|
| 5 | 0.2 | 1.00 | (1.0 + 2.4 + 1.2) ÷ 1.00 = **4.6** |
| 7 | 0.28 | 1.08 | (1.0 + 2.4 + 1.68) ÷ 1.08 = 5.08 ÷ 1.08 = **4.7** (4.7037…) |
| 3 | 0.12 | 0.92 | (1.0 + 2.4 + 0.72) ÷ 0.92 = 4.12 ÷ 0.92 = **4.5** (4.4783…) |

Same Input, Minfo and Sim; three different F(t). Under Dev's rule E(t) now changes the integrated state.

**2. The manuscript's position.** Core 2.3: "Affective intensity functions exclusively as a persistence condition." It "does not alter integration weighting" (Core 2.3). Core 2.5: "Affective state is deliberately absent from this relation." Disclose tension 1: the second Core 2.1 table says the current state reflects integration of "input, memory, simulation, and affect", but three passages, including the relation itself, exclude affect; the course follows the relation.

**3. Permitted or not.** Dev may say ‘it’s only parameter values.’ It is not: a parameter value is a fixed number for a run, while Dev's rule makes the weights a function of E(t). That gives affect a second role, which Core 2.3 rules out with the word "exclusively". No defining condition in Core 3.4 is eliminated — affective persistence still operates — but the change contradicts an explicit Core statement, so it is a change to the framework, not an adaptation.

**4. Cost to testability.** The rule brings a new adjustable constant (how strongly E scales w3: Dev picked ÷ 5, but nothing fixes it). An extra constant lets more records be fitted, so fewer records could contradict the model. It also mixes the two roles the Core keeps apart, so a record could no longer tell whether a change in F(t) came from the inputs or from E(t).

**5. Bounded conclusion.** Under the Core as written (Core 2.3, 2.5), Dev's rule is not a permitted adaptation; it alters what TFL says about affect. This argument does not show whether affect influences weighting in any real system — only that the Core excludes it and that adopting it would mean describing a different account.

### Non-example

Invented student Kit writes:

> Card A is not allowed. The Core never mentions a 0–100 scale, and it never mentions 0–10 either, so we cannot change scales. Rejected.

It looks careful because it checks the Core, but it treats silence as prohibition. The Core's permitted list includes "coding labels" (Core 4.6); a scale is a coding choice. Kit also skips parts 4 and 5 entirely, so even a correct verdict would not be a structural argument.

## Workshop (20 minutes)

### Guided practice

Card A (re-code on 0–100), together, on the printout's five-part frame. Fill one row at a time; students write, then you show the model row.

| Part | Sentence starter | Model answer |
|---|---|---|
| 1. Change | ‘The proposal changes … from … to …, and leaves … unchanged.’ | Input(t), Minfo(t), Sim(t) and F(t) are coded 0–100 instead of 0–10; E(t) keeps its own 0–10 scale, so θ = 5 is unchanged (classroom conventions). |
| 2. Position | ‘On this point the Core says … / is silent.’ | The Core gives no scale; Core 2.5 names "relative integration weights" with no values, and says its compact form "is offered only as a notational summary". |
| 3. Permitted? | ‘This is / is not at the level of … (Core 4.6), and it does / does not remove … (Core 3.4).’ | Permitted: "coding labels" (Core 4.6). No defining condition is touched. |
| 4. Testability | ‘A record that contradicts the old version would / would not …’ | No loss: every value is ten times larger, so any record that contradicts the 0–10 run contradicts the 0–100 run once converted. One detail must be re-stated: rounding to whole numbers on 0–100 is finer than on 0–10, so the rounding rule has to change with the scale. |
| 5. Bounded conclusion | ‘Under …, this shows …; it does not show …’ | Under the course conventions, re-coding on 0–100 is a permitted adaptation that leaves the model's testability unchanged, provided the rounding convention is re-stated; it does not make the model more accurate about anyone. |

Support while circulating: if a student writes ‘permitted because it’s more precise’, ask ‘which Core 4.6 phrase?’ and point at the strip.

### Independent application

Card C (luck term), alone, on the second frame. Expected answer for the teacher:

1. **Change:** F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t) + L, where L is chosen for each cycle (classroom convention for the weighted sum; L is new).
2. **Position:** Core 2.1: "The model is fully defined by this declared variable set together with a belief-based prior constraint". Core 3.4: "It does not extend beyond the declared variables". Core 1.0: the dynamics arise "from the structured interaction of the declared variables rather than from unspecified latent stages".
3. **Permitted?** No. L is not a value of any named dimension; it is a new component, and Core 2.5 says its dimensions are defined "without introducing new components". Closure (Lesson 9) is broken.
4. **Testability:** Tamsin's cycle gives 4.6 with weights (0.5, 0.3, 0.2) (classroom convention, not a manuscript value). Record 7.0 → L = 2.4; record 1.0 → L = −3.6. Any record fits, so the extended model can no longer be contradicted (Lesson 11; Core 6.1 calls TFL "falsifiable").
5. **Bounded conclusion:** Under the classroom model, adding a free L removes testability and breaks closure, so it is not a permitted adaptation; this does not show that nothing outside the declared set ever matters — Core 3.4 says that where conditions fall away "the framework's explanatory reach becomes limited".

## Discussion (8 minutes)

1. Dev replies: "The second Core 2.1 table says the state reflects input, memory, simulation, and affect. So my rule *is* in the Core."
   *Expected reasoning:* Strong answer: that row is a real source tension (tension 1); Core 2.3 and 2.5 state the opposite directly and the relation itself has no E(t); the argument must mention the row and explain why the course follows the relation. Common wrong answer: ‘The table is just wrong, ignore it.’ Respond: we do not get to delete a passage; we report it and give the reason for our choice.
2. Is a change that makes the model harder to contradict always a bad change?
   *Expected reasoning:* Strong answer: cost to testability is one part of the argument, not the whole verdict; but a term that can take any value after seeing the record makes the model impossible to contradict, which is a large cost. Common wrong answer: ‘Yes, always.’ Respond with Card A: it costs nothing, and a fixed new rule could even add a way to be contradicted.
3. Can a permitted adaptation still be done badly?
   *Expected reasoning:* Yes — re-coding E(t) on 0–100 while keeping θ = 5 would change most persistence decisions: every cycle whose old E(t) was between 0.5 and 5 (on whole-number codes, 1 to 4) would now persist instead of being released, while old values of 5 or more, and 0, would keep their decisions. Permitted describes the level of a change, not its care. Common wrong answer: ‘Permitted means correct.’ Respond: the argument's part 4 is where careless adaptations show up.

## Exit and Close (4 minutes)

**Exit ticket**
1. Which Core 4.6 level covers changing the weights from (0.5, 0.3, 0.2) to (0.4, 0.4, 0.2)?
2. An argument says: ‘Adding a ’tide height’ term changes F(t); the Core says the model is fully defined by its declared set; so it is not permitted.’ Which two parts are missing?
3. True or false: a change the Core never mentions cannot be a permitted adaptation. Give one example.

**Answers**
1. "parameter values" (Core 4.6).
2. Cost to testability and the bounded conclusion.
3. False — for example, re-coding on 0–100 is never mentioned but is permitted as "coding labels" (Core 4.6).

Close: ‘A proposal is judged by where it acts and what it costs, not by whether we like it. Next lesson we do the hardest version of that: write the best case for a proposal we would reject.’

Set the Q4 Project now (two minutes inside the close, or at the start of Lesson 26): students choose one of its three proposals by Lesson 27.

## Support and extension

**Support.** Give the quote strip with the seven Core 4.6 permitted levels boxed separately so students can point to one. For part 1, provide the fill-in ‘The proposal changes ___ (where: bracket / persistence rule / a classroom convention) from ___ to ___.’ Students who freeze on part 4 answer one question only: ‘Could a record still contradict the changed model? Which one?’

**Extension.** Core 4.6 permits changes to "retrieval functions". Invented proposal: ‘Minfo(t) is coded from the most recent timetable only, ignoring older ones.’ Is that a retrieval function or a change to belief-constrained retrieval, which may not be eliminated? Write part 3 both ways and decide which reading the Core's wording supports better.

## Homework notes

[Homework 25](Homework/Lesson_25_Homework.md) uses a new invented case at the **Saltmarsh boatyard**.

- **Task 1 (2 points).** (a) ‘Code E(t) as low / medium / high instead of 0–10, with persistence only at high’ — permitted, "coding labels" (Core 4.6); 1 point (verdict with phrase). (b) ‘Drop the persistence rule; every simulation is replaced by F(t) each cycle’ — not permitted: eliminates "affective persistence" (Core 4.6, Core 3.4); 1 point.
- **Task 2 (3 points).** Parts 1–3 of an argument on ‘add a term for the boatyard radio’s static’ are given (change: a fourth bracket argument R with weight w4; position: Core 2.5 relation has three arguments; not permitted as written — but static is part of what is heard, so it can be absorbed into Input(t)). Students write part 4 (2 points: 1 for the fixed case — if w4 is fixed and R is coded from the record, a record can still contradict it, but a fourth weight is one more unknown, so more records are needed to fix the weights, Lesson 24; 1 for the free case — if w4 is chosen after seeing the record, any record fits, so the claim is no longer testable, Lesson 11) and part 5 (1 point: names the conventions, states the verdict and says what it does not show — for example nothing about how anyone hears radio static; ½ point if one of the three is missing). Accept "absorb into Input(t) instead" as part of a strong conclusion.
