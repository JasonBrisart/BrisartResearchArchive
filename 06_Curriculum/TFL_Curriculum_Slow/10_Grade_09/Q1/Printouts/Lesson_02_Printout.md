# Lesson 2 Printout — The Missing Argument

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
```

List every symbol on the right-hand side: ______________________________

Which of the five declared variables from Lesson 1 is not there? ________

Where else might it go? ____________________________________________

## Key idea

Core 2.5 gives two separate lines:

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
Persistence of Sim(t) into the next cycle depends on E(t)
```

- **integration relation**: `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`, the Core's compact statement of how the current state is formed (Core 2.5).
- **argument (of a relation)**: a quantity written inside the brackets of a relation; the relation takes it as input.
- **persistence rule**: "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5).
- **notational summary**: the Core's own description of its compact form: a restatement of the prose that commits the framework to nothing more (Core 2.5).
- **source tension**: two passages in the manuscripts that say incompatible things about the same point.

Exact Core sentences:
- "Affective state is deliberately absent from this relation. It is not an argument of integration" (Core 2.5)
- "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting." (Core 2.3)
- "This compact form is offered only as a notational summary of what the preceding subsections already state in full." (Core 2.5)

**The two Core 2.1 table rows (a source tension)**

| Where | Exact words |
|---|---|
| Core 2.1, first table, role of `E(t)` | "Persistence control only — not an integration input" |
| Core 2.1, second table, illustrative description of the integrated current state | "The current state reflects the best available integration of input, memory, simulation, and affect." |

The course uses `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` all year and reports the tension openly.

## Worked example — reading the relation

| Symbol | Reading | What it tells us |
|---|---|---|
| `F(t)` | the integrated current state in cycle t | the output |
| `=` | "is formed as" | the left side is the result of the right side |
| `Integration[ … ]` | an operation the Core names but does not specify | no formula, no numbers |
| `Input(t)` | first argument | sensory evidence in cycle t |
| `Minfo(t)` | second argument | retrieved memory content in cycle t |
| `Sim(t)` | third argument | predictive simulation in cycle t |
| (no `E(t)`) | not an argument | "deliberately absent"; governs persistence instead |

**Non-example:** a study guide says *Core 2.5 says F(t) = Input(t) + Minfo(t) + Sim(t)*. The three arguments are right, but the Core never gives a sum. Any formula is something added, and must be labelled.

## Practice — judging Dev's study notes (with a partner)

Dev is an invented student. For each card: What does it claim about `E(t)`? Find one Core sentence that agrees or disagrees, and copy its exact words with the section.

| Card | Dev's note | What it claims | Core passage (exact words, section) | Faithful or not? |
|---|---|---|---|---|
| D1 | `F(t)` combines `Input(t)`, `Minfo(t)` and `Sim(t)`; `E(t)` only decides whether `Sim(t)` carries over into the next cycle. | | | |
| D2 | `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]` | | | |
| D3 | Affect sets the weights: when `E(t)` is high, `Sim(t)` counts for more in `F(t)`. | | | |

## On your own

1. Write the tension in three sentences.

   Core 2.1 (first table) says ______________________________________________.

   Core 2.1 (second table) says _____________________________________________.

   The course uses __________________________ because ______________________________.

2. Dev's fourth card: *Persistence of F(t) into the next cycle depends on E(t).* What is wrong, in one sentence?

   ____________________________________________________________________

## Exit ticket

1. List the arguments of the integration relation. ______________________
2. Which line of Core 2.5 does `E(t)` appear in? ______________________
3. True or false: Core 2.3 allows `E(t)` to change how strongly `Sim(t)` counts. Quote three words that decide it. ______________________
