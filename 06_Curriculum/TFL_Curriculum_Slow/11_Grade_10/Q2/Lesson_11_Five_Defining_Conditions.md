# Lesson 11 — Five Defining Conditions
**Grade 10** · The Gate and the Commitments · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | Which changes to the loop would mean it is no longer TFL? |
| **By the end** | Students match Core 3.4's five defining conditions to its four structural requirements, judge invented model variants as still TFL or not, name the condition (and, where there is one, the structural requirement) a variant loses, and show with a short calculation that changing a parameter changes behaviour without removing a condition. |
| **Source** | Core 3.4 Variable Closure and Boundary Conditions; Core 2.5 Core Integration and Persistence Structure; Core 1.0 Introduction; Exploratory 3.6 Variable Closure and Boundary Conditions |
| **Before** | [Lesson 10 — Four or Five?](Lesson_10_Four_Or_Five.md) |
| **After** | [Lesson 12 — Permitted Adaptations](Lesson_12_Permitted_Adaptations.md) |
| **Student material** | [Printout](Printouts/Lesson_11_Printout.md) · [Homework](Homework/Lesson_11_Homework.md) |
| **Materials** | Printout (Core 3.4 text and structural-requirements table, the matching table, variant cards P, Q, R, S, T, U, the threshold table); one set of the six variant cards per group of three, cut out |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Lesson 9 asked what the Core is committed to. Core 3.4 asks a sharper question: what can be taken away before the account is no longer TFL?

> "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release. If these conditions are removed, the resulting account no longer preserves TFL as described here." (Core 3.4)

**Defining condition** (course definition): one of the five conditions in Core 3.4 without which "the resulting account no longer preserves TFL".

Core 3.4 also gives four structural requirements in a table (Temporal cycle, Simulation coding, Affective persistence, Contradiction handling). Four of the five defining conditions line up with them; one does not:

| Defining condition (Core 3.4) | Structural requirement (Core 3.4 table) | Requirement wording |
|---|---|---|
| bounded cycles | Temporal cycle | "Processing unfolds in repeatable bounded cycles." |
| distinguishable simulation content | Simulation coding | "Active content must remain distinguishable at the conceptual level." |
| affective persistence | Affective persistence | "Intensity influences whether a simulation continues." |
| belief-constrained interpretation under ambiguity | *no row* | the belief prior (Core 2.1, 2.4) |
| the possibility of contradiction-driven revision or release | Contradiction handling | "Mismatch can trigger revision or release of the active simulation." |

Two reading points:

1. The belief condition has no structural-requirement row. A model that loses it still fails Core 3.4's defining conditions; students should say so and cite the condition, not hunt for a missing row.
2. Core 1.0 says contradiction works "through revision or suppression"; Core 3.4 says "revision or release". The course treats these as the same condition in different words (suppression and release both end the simulation's recurrence without a revised version), and quotes each section's own word.

What is *not* on the list matters as much. A change of threshold, weights or fading rate changes a parameter that Core 2.5 names without a value ("A persistence threshold determines whether a simulation remains active into the next cycle."). Such a change can change every output and still leave all five conditions in place.

Variable closure is the companion idea: TFL "does not extend beyond the declared variables" (Core 3.4); the Exploratory Edition says that where the loop degrades, "no additional undeclared variables are introduced to cover such cases" (Exploratory 3.6).

**The misunderstanding this lesson prevents:** judging "is it still TFL?" by how different the outputs look. A variant can produce very different numbers and still be TFL; a variant can produce familiar-looking numbers and not be TFL.

## Opening Problem (7 minutes)

Board:

> A recipe for bread lists: flour, water, yeast, salt, an oven.
> Baker 1 uses rye flour instead of wheat. Baker 2 leaves out the yeast. Baker 3 bakes for 40 minutes instead of 30.
> Which baker has stopped making the bread in the recipe?

Most say Baker 2. Push: Baker 3's loaf might look more different than Baker 2's flatbread. Ask: *Is "looks different" the test?* Draw out the idea that some parts are defining and others are settings. Bridge: *Core 3.4 gives TFL's defining list. Today we test model variants against it.*

## Mini-Lesson (11 minutes)

Read the Core 3.4 defining-conditions sentence aloud. Students number the five conditions on the printout. Then show the structural-requirements table and ask pairs to draw lines between conditions and rows (2 minutes). Take answers; reveal the matching table above and point out the condition with no row.

Script: *For each variant we ask three questions. Which defining condition is gone? Which structural requirement goes with it, if any? And then the verdict: still TFL or not. A changed number is never, on its own, a missing condition.*

### Worked example

**Variant P.** *The dispatcher's expectation is updated as one continuous flow. There are no cycles: the expectation is adjusted smoothly from moment to moment.*

1. Condition lost: **bounded cycles**. There are no cycles to bound.
2. Structural requirement lost: **Temporal cycle** ("Processing unfolds in repeatable bounded cycles.").
3. Knock-on: persistence "into the next cycle" (Core 2.5) has no meaning without cycles, so the gate cannot be stated either.
4. Verdict: **not TFL** (Core 3.4: removing a defining condition means the account "no longer preserves TFL as described here").

### Non-example

**Variant S.** *Same as the classroom model, but a simulation is carried forward only if E(t) ≥ 6 instead of E(t) ≥ 4.* Both thresholds are classroom conventions.

It looks like a large change. Run one E series through both rules (cycles 1–5, E = 6, 5, 4, 3, 2; "carried" means carried out of that cycle into the next):

| Cycle | E(t) | Carried at threshold 4? | Carried at threshold 6? |
|---|---|---|---|
| 1 | 6 | yes | yes |
| 2 | 5 | yes | no |
| 3 | 4 | yes | no |
| 4 | 3 | no | no |
| 5 | 2 | no | no |

Threshold 4 carries the simulation out of cycles 1, 2 and 3; threshold 6 carries it out of cycle 1 only. The behaviour differs, but every defining condition is still there: cycles, an identifiable simulation, E(t) deciding persistence, the belief prior, contradiction. Core 2.5 names "a persistence threshold" with no value. **Still TFL.**

## Workshop (20 minutes)

### Guided practice

Groups of three take cards Q and R. For each, fill the printout row: *Condition lost · Structural requirement · Still TFL? · Reason (with section).*

- **Variant Q.** *Each simulation is recorded only as a readiness level from 0 to 10; what the simulation expects is not kept.* Expected: loses distinguishable simulation content; Simulation coding ("The active simulation must remain identifiable so later cycles can be compared against it."); not TFL. Support question: *Could a later cycle tell whether the same expectation came back?*
- **Variant R.** *There is no contradiction step: simulations only fade as E(t) falls, whatever the harbour board shows.* Expected: loses the possibility of contradiction-driven revision or release; Contradiction handling; not TFL. Note that R still has persistence and fading; it loses one condition, and one is enough.

### Independent application

Cards T and U, alone.

- **Variant T.** *The belief prior is replaced by a fixed rule: when input is unclear, always retrieve the most recent morning.*
  Expected: loses belief-constrained interpretation under ambiguity; no structural-requirement row (cite the condition and Core 2.4); not TFL. A strong answer notes that T still *has* a retrieval rule; what it lacks is the constraint by a stabilized prior.
- **Variant U.** *A simulation is carried for exactly three cycles and then dropped; E(t) is still recorded but plays no part in carry-over.*
  Expected: loses affective persistence; Affective persistence ("Intensity influences whether a simulation continues."); not TFL. Students who say "E(t) is still in the model, so it is fine" have missed that the condition is about E(t)'s role, not its presence.

## Discussion (8 minutes)

1. *Variant S changed which cycles the simulation is carried out of. Variant U also changed that. Why is S still TFL and U not?*

   *Expected reasoning:* In S, E(t) still decides carry-over; only the cut-off moved. In U, a timer decides and E(t) has no role, so affective persistence is gone.

   *Common wrong answer:* Comparing outputs: "both changed the pattern".

   *Response:* Ask who or what decides carry-over in each.

2. *A team adds a seventh quantity, a fatigue level, that lowers Sim(t) late in the day. Which defining condition does that remove?*

   *Expected reasoning:* None of the five directly; it breaks variable closure: TFL "does not extend beyond the declared variables" (Core 3.4), and it breaks Core 1.0's fourth commitment (Lesson 9). A strong answer says the five conditions are not the only constraint in the Core.

   *Common wrong answer:* It removes affective persistence, or another of the five, forced to fit.

   *Response:* Run the condition-finder strip; every box stays ticked, so point to Core 3.4's closure sentence instead.

3. *Why might Core 1.0 say "suppression" and Core 3.4 say "release"? Does the difference matter for judging a variant?*

   *Expected reasoning:* Both name a way the active simulation stops without being revised. For judging variants it does not matter: a variant with no contradiction route at all fails either wording. A careful writer quotes each section's own word.

   *Common wrong answer:* The two sections describe different conditions, so a variant could pass one and fail the other.

   *Response:* Ask for a variant that keeps release but loses suppression, or the reverse; none of the class's variants does.

## Exit and Close (4 minutes)

**Exit ticket**
1. Variant: *simulations are stored as one number, "how worried", with no record of what was expected.* Which defining condition is lost, and is it still TFL?
2. E(t) over four cycles is 8, 6, 4, 2. Out of which cycles is the simulation carried at threshold 4? At threshold 5? (Both thresholds are classroom conventions.)

**Answers**
1. Distinguishable simulation content (Simulation coding); not TFL.
2. Threshold 4: out of cycles 1, 2 and 3 (8, 6 and 4 are all ≥ 4). Threshold 5: out of cycles 1 and 2 only. Both are still TFL.

Close: *A defining condition is something a model cannot drop. Next lesson Core 4.6 tells us which changes a model is allowed to make.*

## Support and extension

- **Support:** give a "condition finder" strip with the five conditions as tick boxes; students tick each condition the variant still has and look at the unticked one. For the threshold table, let students colour each E value that is at or above the threshold.
- **Extension:** write a variant that keeps all five conditions but would make the gate claim of Core 2.3 false (for example, E(t) added as a fourth integration input). Explain why Core 3.4's list alone does not exclude it, and which Core section does.

## Homework notes

The homework uses the invented Marlow Signal Box model (a signal operator's expectation that the 7:15 goods train will be held).

- **Task 1 (3 points, 1 each):** Variant M1 (*worked out once at 6:30 and held unchanged; only one cycle*) → bounded cycles lost: there are no "repeatable bounded cycles" (Core 3.4, Temporal cycle), and with no next cycle the persistence relation has nothing to act on; not TFL. (It is the opposite extreme from Variant P's continuous flow: too few cycles rather than none at all.) Variant M2 (*only a running monthly total is kept*) → distinguishable simulation content lost: no single expectation is stored, so a later cycle cannot be compared against it (Core 3.4, Simulation coding); not TFL. Variant M3 (*fading rate changed from 1 per cycle to 2 per cycle*) → no condition lost, still TFL (a condition of fading, Core 2.5, with a convention value). Each point needs verdict and reason. Accept for M1 "affective persistence cannot operate" as a second reason, but the condition named must be bounded cycles.
- **Task 2 (1 point):** E(t) = 9, 7, 5 with threshold 7 (convention): carried out of cycles 1 and 2 (9 ≥ 7 and 7 ≥ 7), not out of cycle 3. At threshold 4 it would be carried out of all three cycles.
- **Task 3 (1 point):** the defining condition with no structural-requirement row is belief-constrained interpretation under ambiguity.
