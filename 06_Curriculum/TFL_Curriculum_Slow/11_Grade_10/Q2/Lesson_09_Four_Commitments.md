# Lesson 9 — Four Commitments
**Grade 10** · The Gate and the Commitments · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | What does the Core say it is committed to, and what does each commitment rule out? |
| **By the end** | Students name the four central commitments of Core 1.0, write for each one a kind of model it forbids, and find the lines of an invented model specification that break a commitment. |
| **Source** | Core 1.0 Introduction; Core 2.1 Core Variables (belief prior row); Core 2.4 Belief as Structural Prior |
| **Before** | [Lesson 8 — Other Ways to Wire Affect](../Q1/Lesson_08_Other_Ways_To_Wire_Affect.md) |
| **After** | [Lesson 10 — Four or Five?](Lesson_10_Four_Or_Five.md) |
| **Student material** | [Printout](Printouts/Lesson_09_Printout.md) · [Homework](Homework/Lesson_09_Homework.md) |
| **Materials** | Printout (the Core 1.0 sentence, the commitment table, the six-line Quayside Model specification); the Q2 project sheet [The Adaptation Ruling](Project/Q2_Project.md), set today; board space for a four-column table |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Quarter 1 studied one claim closely: the gate (Core 2.3). Quarter 2 steps back and asks what the Core as a whole commits to. The Core answers in one sentence of its introduction:

> "Its central commitments are fourfold: affective intensity governs whether simulations persist across windows, belief-conditioned retrieval constrains simulation content under ambiguity, contradiction redirects the loop through revision or suppression, and these dynamics arise from the structured interaction of the declared variables rather than from unspecified latent stages." (Core 1.0)

**Central commitment** (the course definition): one of the four statements Core 1.0 introduces with "Its central commitments are fourfold". We number them C1 to C4 in the order Core 1.0 gives them:

| | Commitment (Core 1.0) | What it forbids |
|---|---|---|
| C1 | affective intensity governs whether simulations persist across windows | a model in which something other than affective intensity (elapsed time alone, recency, a fixed count) decides whether a simulation is carried forward |
| C2 | belief-conditioned retrieval constrains simulation content under ambiguity | a model in which unclear input is turned into a simulation with no part played by the belief prior |
| C3 | contradiction redirects the loop through revision or suppression | a model in which contradicting input never changes or ends the active simulation |
| C4 | these dynamics arise from the structured interaction of the declared variables rather than from unspecified latent stages | a model that needs an extra hidden stage or undeclared variable to produce its behaviour |

The "forbids" column is the course's reading, not manuscript text. It is the point of the lesson: a statement that rules nothing out cannot be used to check anything. Students who can only recite the four commitments have not yet learned them; students who can say which model each one excludes have.

C2 needs the belief prior from Core 2.1 and 2.4. The Core 2.1 table describes it as a "Cross-cycle constraint, not a momentary variable", and Core 2.4 says belief "does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined." So a model that keeps a belief prior which changes slowly across many cycles and shapes retrieval under ambiguity is *keeping* C2, not adding a stage that breaks C4.

**The misunderstanding this lesson prevents:** that the commitments are a loose description any model "roughly like TFL" satisfies. Each one excludes a definite kind of model. The second trap, met in the non-example, is reading the slowly changing belief prior as a hidden stage.

Conventions in today's model (weights 0.5/0.3/0.2, threshold E(t) ≥ 4) are the Quarter 1 classroom conventions, not manuscript values. A specification can use them without breaking any commitment, because no commitment states a number.

## Opening Problem (7 minutes)

Put on the board:

> A harbour rule says: *Every ferry must carry one life jacket per passenger.*
> 1. Describe a ferry this rule rules out.
> 2. A second rule says: *Ferries should be safe.* Describe a ferry this rule rules out.

Give 2 minutes in pairs.

- Question 1 is easy: a ferry with 40 passengers and 30 life jackets. Write one answer on the board.
- Question 2 produces disagreement or silence. Likely answers: an unsafe one (circular); one with a hole in it (the rule does not say so). Ask: could two inspectors disagree about whether a ferry breaks rule 2? Yes. So rule 2 does little work.

Bridge: *Today we read four statements the Core says it is committed to. For each one we will ask the life-jacket question: what model does it rule out?*

## Mini-Lesson (11 minutes)

Read the Core 1.0 sentence aloud from the printout. Ask students to put a vertical stroke at each comma that separates commitments; there should be three strokes and four pieces.

Script: *The Core calls these its central commitments. A commitment is something the account will not give up. If a model drops one, it is no longer the model the Core describes. So for each commitment we write two things: the claim, and a model it forbids.*

Build the C1 row with the class (worked example below). Then point to C2 and read Core 2.4 aloud. Ask: *Is the belief prior a step that happens inside every cycle?* Take answers, then show the Core 2.1 table cell "Cross-cycle constraint, not a momentary variable". It works across cycles, shaping which memories are brought back and which simulations are kept when input is unclear.

### Worked example

**Commitment C1:** "affective intensity governs whether simulations persist across windows" (Core 1.0).

1. *Claim in plain words.* Whether a simulation is carried into the next window is decided by affective intensity, E(t).
2. *What it forbids.* A model where carry-over is decided by something else, with E(t) playing no part.
3. *A specification line that breaks it:* a simulation formed in either of the last two cycles is always kept; any older one is dropped. Here recency alone decides persistence. Two simulations with E = 1 and E = 9 would be treated the same.
4. *A specification line that keeps it:* a simulation is carried into cycle t+1 if E(t) ≥ 4. E(t) decides. (The number 4 is a classroom convention; C1 states no number.)
5. *Verdict for the breaking line:* breaks C1, because persistence is governed by recency, not by affective intensity.

### Non-example

Specification line: *The belief prior (foggy mornings mean delays) is strengthened a little each time a foggy morning brings a delay; it is not recalculated inside each cycle, and it shapes which past mornings are retrieved when the fog report is unclear.*

It looks like an extra stage, so some students will say it breaks C4. It does not. The belief prior is one of the elements the Core itself declares (Core 2.1: the model is defined by the declared variable set "together with a belief-based prior constraint"), and Core 2.4 describes exactly this cross-cycle role. The line keeps C2. A line breaks C4 only if it brings in something the Core does not declare.

## Workshop (20 minutes)

### Guided practice

Together, fill the remaining rows of the printout's commitment table (C2, C3, C4). Support on the board:

| Commitment | Claim in plain words | It forbids a model in which … | A line that would break it |
|---|---|---|---|
| C2 | When input is unclear, the belief prior steers which memories come back and so which simulation forms. | … unclear input becomes a simulation with no part for the belief prior. | *When the fog report is unclear, the expectation is picked at random.* |
| C3 | Contradicting input pushes the active simulation to be revised or suppressed. | … contradiction never changes or ends the active simulation. | *Expectations only fade with time; the harbour board showing the ferry on time has no effect.* |
| C4 | The behaviour comes from the declared variables interacting, not from hidden stages. | … an extra hidden stage or undeclared variable is needed. | *A "stress stage" adds up the last five cycles and changes the expectation directly.* |

Sentence starter for the "forbids" column: *This commitment would be broken by a model in which …*

Accept any breaking line that removes the commitment's working part; reject lines that only change a number.

### Independent application

Students rule on each line of the invented **Quayside Model** specification (printout), written by an invented harbour modelling club for Ines, the Harrow Quay dispatcher. For each line: *consistent* or *breaks C1/C2/C3/C4*, with one sentence of reason.

| Line | Quayside Model specification | Expected ruling |
|---|---|---|
| Q1 | Each cycle combines Input(t), Minfo(t) and Sim(t) into F(t) with weights 0.5, 0.3 and 0.2 (classroom convention). | Consistent. The weights are a convention; integration uses the three declared arguments. |
| Q2 | A simulation is carried into the next cycle if E(t) ≥ 4 (classroom convention); otherwise a fresh simulation is formed. | Consistent with C1: E(t) decides carry-over. |
| Q3 | Between integration and carry-over, a *mood stage* computes M(t), the dispatcher's overall mood over the last three cycles, and passes it to the next cycle. | Breaks C4: M(t) is an undeclared variable produced by an extra stage. |
| Q4 | When the fog report is unclear, Sim(t) is set to the average of all past mornings, the same whatever belief prior has been stabilized. | Breaks C2: under ambiguity the belief prior plays no part. |
| Q5 | When the harbour board contradicts the active simulation, the simulation is revised or dropped depending on how much affective support it still has. | Consistent with C3 (and with Core 4.2's wording about remaining affective support). |
| Q6 | The belief prior is not recalculated inside each cycle; it shapes which past mornings are retrieved when the fog report is unclear. | Consistent with C2 and Core 2.4. |

## Discussion (8 minutes)

1. *Line Q2 uses a threshold of 4, and the Core never gives a number. Does Q2 break a commitment?*

   *Expected reasoning:* No. C1 says affective intensity governs persistence; it does not say how. A model must pick some rule to run, and a labelled convention is such a rule.

   *Common wrong answer:* Yes, it breaks a commitment, because the number is invented.

   *Response:* Invented numbers are a problem only if presented as the Core's numbers; Q1 and Q2 label theirs.

2. *Someone says the belief prior is just a sixth variable. Is the Quayside line Q6 adding a variable?*

   *Expected reasoning:* The Core 2.1 table calls the belief prior a "Cross-cycle constraint, not a momentary variable", and Core 2.1 counts it in the model's definition. Q6 keeps that role. A strong answer adds that M(t) in Q3 is different because the Core never declares it.

   *Common wrong answer:* Anything that carries over between cycles is a stage.

   *Response:* Ask whether the belief prior is recalculated inside each cycle (Core 2.4 says it is not an independent stage) and whether M(t) appears anywhere in the Core's declared list (it does not). Lesson 16 returns to this objection.

3. *Which commitment can a specification break without any single line openly saying so, and why?*

   *Expected reasoning:* C4, because breaking it can be hidden in how a line is worded, and checking it means listing every quantity the specification uses and comparing the list with the declared set. C2 is the other candidate, because it applies only under ambiguity; a specification that never says what happens when input is unclear leaves C2 unchecked rather than broken.

   *Common wrong answer:* C1, because persistence is easy to see in a table.

   *Response:* Ask the student to find a line that hides a recency rule inside wording about E(t), and to say how they would spot it without listing every quantity.

## Exit and Close (4 minutes)

**Exit ticket**
1. Write the four commitments in key words (C1–C4).
2. A specification line says: *After each cycle a worry counter adds up how many ferries were late this week and raises Sim(t) directly.* Which commitment does it break? Why?
3. True or false: the Core describes the belief prior as a step performed inside every cycle.

**Answers**
1. Affect governs persistence; belief-conditioned retrieval constrains simulation under ambiguity; contradiction redirects through revision or suppression; dynamics come from declared variables, not latent stages.
2. C4: the worry counter is an undeclared variable acting as an extra stage. (Accept a second mention of C1 only if the student says the counter, not E(t), now keeps the simulation going; the main answer is C4.)
3. False. Core 2.4: it "does not function as an independent stage within each cycle".

Close: *Four commitments, each with something it forbids. Next lesson we find that the Exploratory Edition lists five, and one of the five says something the Core does not say.* Set the Q2 project today: students read the project sheet and the ten proposed changes; they rule on them from Lesson 12 onward.

## Support and extension

- **Support:** give students who stall the "forbids" column with one word missing in each row (*… with no part for the ______*). For the Quayside lines, let them first highlight every variable name in a line and compare it with the declared list printed under the table; this finds Q3 mechanically.
- **Extension:** write a seventh Quayside line that breaks C3 in a way that is hard to spot (for example, contradiction changes only the *label* of the simulation while its content and persistence stay the same). Explain why it still breaks C3.

## Homework notes

The homework uses a new invented case, the Lantern Hill weather-station model (a keeper's expectation of rain).

- **Task 1 (2 points):** four lines; two break commitments. Line A (*the expectation of rain is kept for exactly three cycles, whatever its affective intensity*) breaks C1 (1 point). Line C (*when the sky reading is unclear, the expectation copies yesterday's forecast, ignoring any belief prior*) breaks C2 (1 point). Lines B and D are consistent. No point for a commitment named without the matching line.
- **Task 2 (2 points):** "forbids" sentences for C3 and C4, 1 point each. C3: forbids a model in which contradicting readings never change or end the active expectation. C4: forbids a model that needs a hidden stage or undeclared variable.
- **Task 3 (1 point):** line D changes the threshold from 4 to 6. It is not a breach because no commitment states a number; E(t) still decides carry-over. Award the point only if the answer refers to C1 or to the absence of numbers in the commitments.
