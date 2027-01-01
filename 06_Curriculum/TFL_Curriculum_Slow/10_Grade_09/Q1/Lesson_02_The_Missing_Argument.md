# Lesson 2 — The Missing Argument

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Which variables are arguments of integration, and what do we do when two Core passages disagree? |
| **By the end** | Students read the Core 2.5 relation and persistence rule symbol by symbol, list the arguments of integration, judge three study notes against Core 2.3 and 2.5, and write a three-sentence account of the source tension about affect in the Core 2.1 tables. |
| **Source** | Core 2.1 Core Variables (both tables); Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure |
| **Before** | [Lesson 1 — Five Variables and a Prior](Lesson_01_Five_Variables_And_A_Prior.md) |
| **After** | [Lesson 3 — A Classroom Model with Weights](Lesson_03_A_Classroom_Model_With_Weights.md) |
| **Student material** | [Printout](Printouts/Lesson_02_Printout.md) · [Homework](Homework/Lesson_02_Homework.md) |
| **Materials** | Printout (the two printed relations, the two Core 2.1 table rows, Dev's three study-note cards, the judging table, the tension frame); highlighters in two colours |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

Core 2.5 states the relation between the current state and its parts in one line:

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
```

and then a second, separate line:

```text
Persistence of Sim(t) into the next cycle depends on E(t)
```

The Core spells out what is missing from the first line: "Affective state is deliberately absent from this relation. It is not an argument of integration; instead, it governs a separate condition" (Core 2.5). Core 2.3 says the same thing in other words: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting." So `E(t)` has two denials attached to it: it is not inside the bracket, and it does not change how strongly the things inside the bracket count.

The Core also says what kind of statement the compact form is: "This compact form is offered only as a notational summary of what the preceding subsections already state in full." (Core 2.5). The word `Integration[…]` names an operation without saying how it works. It is not a sum, an average or any formula with numbers. Lesson 3 builds a calculable model; today students must see that the Core itself does not supply one.

**The source tension (tension 1).** Not every Core passage agrees. The first Core 2.1 table gives `E(t)` the role "Persistence control only — not an integration input". The second Core 2.1 table, in its "Illustrative description" column, says of the integrated current state: "The current state reflects the best available integration of input, memory, simulation, and affect." That sentence puts affect into integration; Core 2.3 and Core 2.5 take it out. This course uses `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` as the declared rule all year, for three stated reasons: (1) Core 2.5 is the passage that states the relation, and says the absence of affect is deliberate; (2) Core 2.3 says affect works "exclusively" as a persistence condition; (3) the first Core 2.1 table gives the same role, while the conflicting sentence sits in a column of illustrative descriptions. Students must be able to report the tension, not hide it: name both passages, say which rule the course uses and why.

**The misunderstanding this lesson exists to prevent:** "Affect is one of the things combined into `F(t)`." It feels natural (everyday talk says feeling colours everything) and one Core sentence even says it. The fix is reading the relation exactly and handling the conflicting sentence openly.

**Terms defined in this lesson:**
- **integration relation** — `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`: the Core's compact statement of how the current state is formed (Core 2.5).
- **argument (of a relation)** — A quantity written inside the brackets of a relation; the relation takes it as input.
- **persistence rule** — "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5).
- **notational summary** — The Core's own description of its compact form: a restatement of the prose that commits the framework to nothing more (Core 2.5).
- **source tension** — Two passages in the manuscripts that say incompatible things about the same point.

## Opening Problem (7 minutes)

Write on the board, nothing else:

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
```

Ask: *Lesson 1 gave five declared variables. List every symbol on the right-hand side. Which declared variable is not there? Where else might it go?*

Pairs answer in two minutes. Likely answers:
- "`E(t)` is missing" — correct. Ask: *Is that an accident or on purpose? What would you need to check?* (The answer is in Core 2.5, read in the Mini-Lesson.)
- "`F(t)` is missing from the right" — good catch; `F(t)` is the output, on the left. An output cannot also be one of its own arguments in the same cycle.
- "The belief prior is missing" — correct and worth praising; it has no symbol and is not momentary (Lesson 1), so it would not appear in a per-cycle bracket. Its role is constraining what `Minfo(t)` and `Sim(t)` turn out to be.
- "Maybe `E(t)` is hidden inside `Integration`" — the most important answer to take seriously. Say: *That is exactly the question. Today we find out whether any Core passage allows it.*

## Mini-Lesson (11 minutes)

Script:

*A relation has a left side, an operation, and arguments. The arguments are what is inside the brackets: the relation takes them as input. Here there are three: `Input(t)`, `Minfo(t)`, `Sim(t)`. The operation is called Integration, and the Core does not tell us how it works.*

*Now the second line. It is not an equation. It says that whether `Sim(t)` is carried into the next cycle depends on `E(t)`. Two different jobs, two different lines: one forms the current state, the other decides what is carried over.*

Read Core 2.5's two sentences on affect aloud, then Core 2.3's "exclusively". Then: *The Core says this compact form is offered "only as a notational summary". That means the line adds nothing new: it squeezes the prose into symbols. It does not give us a formula we could calculate with.*

Then show the two Core 2.1 table rows side by side (on the printout). *Same section, two tables. The first says `E(t)` is not an integration input. The second says the current state reflects integration of input, memory, simulation, and affect. These cannot both be right. That is a source tension. We do not hide it; we report it and say which rule we use and why.*

### Worked example

Read the integration relation symbol by symbol and record each reading in a table (students copy the first two rows; the rest are on the printout).

| Symbol | Reading | What it tells us |
|---|---|---|
| `F(t)` | the integrated current state in cycle t | the output; Lesson 1 role "Output of integration" |
| `=` | "is formed as" | the left side is the result of the right side |
| `Integration[ … ]` | an operation the Core names but does not specify | no formula, no numbers ("notational summary", Core 2.5) |
| `Input(t)` | first argument | sensory evidence in cycle t |
| `Minfo(t)` | second argument | retrieved memory content in cycle t |
| `Sim(t)` | third argument | predictive simulation in cycle t |
| (no `E(t)`) | not an argument | "deliberately absent" (Core 2.5); governs persistence instead |

Answer to the question "Which variables are arguments of integration?": exactly three, `Input(t)`, `Minfo(t)`, `Sim(t)`. `E(t)` is not an argument; its only job is in the persistence rule.

### Non-example

A study guide writes: *"Core 2.5 says F(t) = Input(t) + Minfo(t) + Sim(t)."* It has the right three arguments and leaves `E(t)` out, so it looks faithful. It is not: it replaces the unspecified `Integration[…]` with a sum, which the Core never states, and attributes the sum to Core 2.5. The Core offers its form "only as a notational summary" (Core 2.5); any formula is something we add (Lesson 3 does exactly that, and labels it).

## Workshop (20 minutes)

### Guided practice

Dev, an invented student, wrote three study-note cards. Judge each against the Core, using the judging table on the printout. Do card 1 together, then let pairs do cards 2 and 3 with the table's prompts.

| Card | Dev's note | What it claims | Core passage to check | Verdict |
|---|---|---|---|---|
| D1 | `F(t)` combines `Input(t)`, `Minfo(t)` and `Sim(t)`; `E(t)` only decides whether `Sim(t)` carries over into the next cycle. | three arguments; `E(t)` in persistence only | Core 2.5 relation and persistence rule | Faithful |
| D2 | `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]` | `E(t)` is a fourth argument | Core 2.5: "It is not an argument of integration" | Not faithful: puts `E(t)` inside the bracket |
| D3 | Affect sets the weights: when `E(t)` is high, `Sim(t)` counts for more in `F(t)`. | `E(t)` leaves the bracket alone but changes how much each argument counts | Core 2.3: "does not alter integration weighting" | Not faithful: the subtler error, because the bracket is unchanged |

Prompts printed beside the table: *What does the card claim about `E(t)`? Find one Core sentence that agrees or disagrees. Copy its exact words with the section.*

Spend the most time on D3. Many pairs pass it because the bracket looks right. Ask: *Does Core 2.5 only talk about the bracket? What does Core 2.3 say about weighting?*

### Independent application

Each student, alone, on the printout:

1. Write the tension in three sentences using the frame: *Core 2.1 (first table) says ___. Core 2.1 (second table) says ___. The course uses ___ because ___.*
2. A fourth card from Dev reads: *Persistence of F(t) into the next cycle depends on E(t).* What is wrong, in one sentence?

Expected answers:
1. A full answer quotes or closely paraphrases both rows with the right table, then names Core 2.5's relation as the rule used, with at least one reason: Core 2.5 states the relation and says affect is "deliberately absent"; Core 2.3 says affect functions "exclusively as a persistence condition"; the conflicting sentence is an illustrative description. Example: *The first Core 2.1 table says E(t) is "Persistence control only — not an integration input". The second Core 2.1 table says the current state "reflects the best available integration of input, memory, simulation, and affect." The course uses F(t) = Integration[Input(t), Minfo(t), Sim(t)] because Core 2.5 states that relation and says affect is deliberately absent from it, and Core 2.3 agrees.*
2. The persistence rule is about `Sim(t)`, not `F(t)`: Core 2.5 says persistence "of Sim(t)" depends on `E(t)`; `F(t)` is carried forward as the prior in every cycle (Core 2.1, 2.2) whatever `E(t)` is.

## Discussion (8 minutes)

1. *If the Core contradicts itself here, should we stop trusting it?*
   *Expected reasoning:* Strong: a tension is a reason to read carefully and report both passages, not to throw the text away; here three explicit statements (first table, 2.3, 2.5) agree and one illustrative sentence differs, so the course has a well-supported rule and an honest note. Common wrong answer: "Pick whichever you like." Respond: a choice needs stated reasons from the text; ask for the reasons.

2. *Why would a framework bother to say that affect is deliberately absent? What would change if `E(t)` were inside?*
   *Expected reasoning:* Strong: if `E(t)` were an argument, intensity would change what the current state contains; the Core keeps intensity to one job — deciding whether a simulation carries over — so content and carrying-over stay separable. Common wrong answer: "Nothing would change, it's just notation." Respond: compare D1 and D2: in D2 a more intense cycle would produce a different current state from the same evidence, memory and expectation.

3. *Does "notational summary" mean the relation is unimportant?*
   *Expected reasoning:* Strong: no; it restates what the prose commits to and "commits the framework to nothing beyond what has already been described" (Core 2.5), so it is a faithful compression, not an extra theory and not a formula. Common wrong answer: "It means it's only an example." Respond: an example could be replaced by another; a summary must match the prose exactly.

## Exit and Close (4 minutes)

**Exit ticket**
1. List the arguments of the integration relation.
2. Which line of Core 2.5 does `E(t)` appear in?
3. True or false: Core 2.3 allows `E(t)` to change how strongly `Sim(t)` counts. Quote three words that decide it.

**Answers**
1. `Input(t)`, `Minfo(t)`, `Sim(t)`.
2. The persistence rule: "Persistence of Sim(t) into the next cycle depends on E(t)".
3. False: "does not alter integration weighting" (any three consecutive words of that phrase, e.g. "not alter integration").

Closing sentence: "The Core names relative integration weights but gives no numbers and no formula. Next lesson we build one — and learn to label exactly what we added."

## Support and extension

**Support.** For students who cannot see the difference between D2 and D3, give them two copies of the relation and two pens: on copy 1 they physically write `E(t)` inside the bracket (D2); on copy 2 they draw an arrow from `E(t)` to the word `Integration` (D3). Then ask which Core sentence forbids each drawing: 2.5 forbids the first ("not an argument"), 2.3 forbids the second ("does not alter integration weighting"). For the tension frame, provide the two table rows already highlighted.

**Extension.** Core 2.2 lists the steps of a cycle, including that "affective intensity is registered" before the simulation is formed and the elements are integrated. Ask: *Does this sentence support or weaken the tension? Write four sentences.* A strong answer: registering intensity within the cycle is consistent with Core 2.5, because intensity can be registered without being an argument of integration — it is registered so that it can govern persistence; the sentence lists what happens in a cycle, not what enters the bracket. It neither resolves nor deepens the conflict with the second table.

## Homework notes

The homework checks three printed relations, two study notes by an invented student, Petra, and asks for a short, fair paragraph answering Petra's case for putting `E(t)` in the bracket.

- **Task 1 (1 point).** (a) `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`: arguments `Input(t)`, `Minfo(t)`, `Sim(t)`; matches Core 2.5. (b) `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]`: adds `E(t)` as an argument; contradicts "It is not an argument of integration" (Core 2.5). (c) `F(t) = Integration[Input(t), Sim(t)]`: drops `Minfo(t)`, which the Core 2.1 table lists as an integration input. Award ½ for identifying (a) as the match with all three arguments listed and ½ for the correct fault in both (b) and (c).
- **Task 2 (2 points).** P1 "E(t) decides how much each input counts in F(t)": not faithful; Core 2.3 "does not alter integration weighting" (1 point: verdict plus quoted or closely cited reason). P2 "If E(t) is high, Sim(t) is more likely to be carried into the next cycle": faithful; it restates the persistence rule (Core 2.5; also the second Core 2.1 table, "When intensity remains elevated, a simulation is more likely to continue") (1 point).
- **Task 3 (2 points, ½ per part).** (1) Both passages reported with sections: the second Core 2.1 table ("reflects the best available integration of input, memory, simulation, and affect") and at least one of the first Core 2.1 table (`E(t)` "Persistence control only — not an integration input"), Core 2.3 or Core 2.5. (2) The relation `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`. (3) One reason: Core 2.5 is the passage that states the relation and says affect is deliberately absent; Core 2.3 says affect functions exclusively as a persistence condition; the first Core 2.1 table agrees. "Because the teacher said so" or "because 2.5 is later" earns 0 for this part. (4) Fairness: Petra quotes a real Core passage accurately; the Core does contain this tension (tension 1), so her reading has a textual basis.
