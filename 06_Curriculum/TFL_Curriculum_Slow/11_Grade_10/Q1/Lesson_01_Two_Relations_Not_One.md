# Lesson 1 — Two Relations, Not One
**Grade 10** · The Gate and the Commitments · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | Where does E(t) appear in the Core's formal statement, and where is it absent? |
| **By the end** | Students write both Core 2.5 relations from memory, place each declared variable and the belief prior in the relation where it appears, and show with the classroom model that changing E(t) leaves F(t) unchanged inside a cycle while changing what is carried into the next one. |
| **Source** | Core 2.1 Core Variables; Core 2.5 Core Integration and Persistence Structure; Exploratory 3.1 Formal Components of the Loop |
| **Before** | [Grade 9 — The Formal System (level overview)](../../10_Grade_09/00_GRADE_OVERVIEW.md) |
| **After** | [Lesson 2 — The Table That Disagrees](Lesson_02_The_Table_That_Disagrees.md) |
| **Student material** | [Printout](Printouts/Lesson_01_Printout.md) · [Homework](Homework/Lesson_01_Homework.md) · [Q1 Project — The Gate Brief](Project/Q1_Project.md) (set today) |
| **Materials** | Printout (entry check, Harrow Quay cycle-1 table, conventions card, relation-sorting grid, exit ticket); one copy of the Q1 Project sheet each; calculators; the two Core 2.5 relations written on the board before students arrive, with the right-hand line covered |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In Grade 9 students worked with the integration relation and a weighted-sum model of it. This lesson shows that Core 2.5 writes **two** relations, and that affect lives in only one of them:

```text
F(t) = Integration[Input(t), Minfo(t), Sim(t)]
```

"Affective state is deliberately absent from this relation." (Core 2.5). The text goes on: "It is not an argument of integration; instead, it governs a separate condition" (Core 2.5):

```text
Persistence of Sim(t) into the next cycle depends on E(t)
```

- **integration relation** — `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` (Core 2.5): the rule that produces the current state from three arguments.
- **persistence relation** — "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5): the separate rule in which E(t) appears.

`Sim(t)` is the one variable that appears in both: it is an argument of integration, and it is the thing whose carry-over the persistence relation decides. `F(t)` is the output of integration. The belief prior is in neither relation: the Core 2.1 table calls it a "Cross-cycle constraint, not a momentary variable". The Exploratory Edition agrees on the split: "Of these five, only Input(t), Minfo(t), and Sim(t) enter the integration function." (Exploratory 3.1).

**What is classroom convention.** Core 2.5 names "Relative integration weights" and "A persistence threshold" but gives no numbers and no formula, and says the compact form "is offered only as a notational summary of what the preceding subsections already state in full." So to calculate we add conventions, each a **classroom convention**: a number or rule the course adds so we can calculate; not given in either edition. (Lesson 13 treats the term formally; from today it is labelled every time it is used.) This year's conventions, fixed for every case:

| Convention (classroom convention, not a manuscript value) | Rule |
|---|---|
| Weighted-sum model of integration | `F(t) = 0.5·Input(t) + 0.3·Minfo(t) + 0.2·Sim(t)`, all on 0–10 feature scales |
| Affective intensity scale | E(t) on a 0–10 scale; the value is always given in the case table |
| Persistence threshold | Sim(t) is carried into cycle t+1 if and only if E(t) ≥ 4; otherwise cycle t+1 uses a fresh simulation whose value is given in the table |

**The case for the quarter.** Harrow Quay ferry terminal is invented. Ines, the dispatcher, forms expectations about whether the 9:40 ferry will be late. All features are on a 0–10 "lateness expected" scale: Input(t) is what the harbour board and the fog report show; Minfo(t) is the retrieved record of past foggy mornings; Sim(t) is the current expectation. E(t) is given in each table; nobody is asked how intense anything feels.

**The misunderstanding this lesson prevents:** "strong feeling is one of the things mixed into the current state." Students will compute F twice with only E changed and see the same number.

## Opening Problem (7 minutes)

Entry check from Grade 9, done silently on the printout (5 minutes), then answers read out (2 minutes). Collect a show of fingers per item, not names.

1. Write the Core 2.5 integration relation and name each argument.
2. With weights 0.5/0.3/0.2, compute F for Input 2, Minfo 4, Sim 6. Is the weighted sum a manuscript value?
3. State variable closure and say why adding a sixth variable costs testability.
4. A fixed-weight model gives the same F every time for the same inputs. Is that repeatability a manuscript claim?
5. Is the belief prior a momentary variable?

**Answers and what to do with each.**
1. `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`; sensory evidence, retrieved memory content, predictive simulation. Students who add E(t) are exactly the ones today's lesson is for: say so and move on.
2. 0.5·2 + 0.3·4 + 0.2·6 = 1.0 + 1.2 + 1.2 = 3.4. No: a classroom convention. Anyone who calls the weights "the TFL weights": reteach from Grade 9 Q1 during the Workshop.
3. The Core "does not extend beyond the declared variables" (Core 3.4); the Exploratory Edition says "no additional undeclared variables are introduced" (Exploratory 3.6). Each added variable is another thing that can be adjusted to fit any result, so fewer outcomes are ruled out.
4. No. It is a property of the fixed-weight classroom model; the manuscripts make no repeatability claim.
5. No: "Cross-cycle constraint, not a momentary variable" (Core 2.1 table).

If three or more items are widely missed, point those students to the Grade 9 overview reteaching list and run the Support routine below during the Workshop.

## Mini-Lesson (11 minutes)

*Script.* "Last year you wrote one line. Here is the line under it." Uncover the persistence relation. "Read the sentence between them." Students read "Affective state is deliberately absent from this relation." "So the Core has two rules. One makes the current state. The other decides whether the expectation survives into the next cycle. E is only in the second. Today we check that with numbers — our numbers, which are classroom conventions, not manuscript values."

Put up the conventions card and say each line once.

### Worked example

Harrow Quay, cycle 1. Fog report and board: Input(1) = 4. Past foggy mornings: Minfo(1) = 6. Ines's current expectation: Sim(1) = 8. Two versions of the same cycle differ only in E(1): Version P has E(1) = 2, Version Q has E(1) = 9.

1. Integration (classroom model): F(1) = 0.5·4 + 0.3·6 + 0.2·8 = 2.0 + 1.8 + 1.6 = **5.4**.
2. E(1) is not in that line, so Version P and Version Q both give F(1) = **5.4**.
3. Persistence (threshold convention): Version P, E(1) = 2 < 4, so Sim(1) = 8 is **not** carried; cycle 2 will use a fresh simulation. Version Q, E(1) = 9 ≥ 4, so Sim(1) = 8 **is** carried into cycle 2.
4. Conclusion: changing E changed nothing in cycle 1's state; it changed only what cycle 2 starts with.

### Non-example

An invented study sheet writes `F(t) = Integration[Input(t), Minfo(t), Sim(t), E(t)]` and computes with four equal weights of 0.25: for Version Q, 0.25·(4 + 6 + 8 + 9) = 6.75, and for Version P, 0.25·(4 + 6 + 8 + 2) = 5.0. It looks like a careful calculation. It is not TFL: E(t) has been made an argument of integration, which Core 2.5 says it is not ("It is not an argument of integration"). The difference between 6.75 and 5.0 is produced by the sheet's added argument, not by anything the Core describes.

## Workshop (20 minutes)

### Guided practice

Sorting grid (on the printout). Pairs place each item in the column where it appears in Core 2.5, then write the phrase from Core 2.1 or 2.5 that justifies the placement.

| Item | Argument of the integration relation | Output of the integration relation | Appears in the persistence relation | In neither relation |
|---|---|---|---|---|
| Input(t) | | | | |
| Minfo(t) | | | | |
| Sim(t) | | | | |
| E(t) | | | | |
| F(t) | | | | |
| Belief prior | | | | |

Support written on the printout: "___ is placed here because Core ___ says '___'." Stop pairs after 6 minutes and check Sim(t): it belongs in **two** columns (argument of integration; appears in the persistence relation). Then E(t): persistence relation only ("Persistence control only — not an integration input", Core 2.1 table). F(t): output ("Output of integration", Core 2.1 table). Belief prior: neither ("Cross-cycle constraint, not a momentary variable", Core 2.1 table). Input(t), Minfo(t): arguments ("Integration input", Core 2.1 table).

### Independent application

A different Harrow Quay morning, cycle 1: Input(1) = 7, Minfo(1) = 3, Sim(1) = 5, E(1) = 5.

1. Compute F(1).
2. Is Sim(1) carried into cycle 2?
3. This F(1) equals the worked example's F(1). Does that mean the two mornings had the same inputs, or will lead to the same cycle 2?

*Expected answers.* (1) 0.5·7 + 0.3·3 + 0.2·5 = 3.5 + 0.9 + 1.0 = **5.4**. (2) E(1) = 5 ≥ 4, so yes: Sim(1) = 5 is carried. (3) No. The inputs differ (7, 3, 5 against 4, 6, 8); equal F is a coincidence of the weights. What enters cycle 2 also differs: here a carried simulation of 5; in Version Q of the worked example a carried simulation of 8; in Version P a fresh simulation. Equal states now do not imply equal states next cycle — Lesson 4 builds on this.

## Discussion (8 minutes)

1. *Which variable appears in both relations, and why does that matter for how E could ever influence a later state?*

   *Expected reasoning:* Sim(t). Because E decides whether Sim is carried, and Sim is an argument of the next integration, E can reach a later F only through Sim.

   *Common wrong answer:* E, because it controls everything.

   *Response:* Point to the sorting grid: E has one column.

2. *Our weights are 0.5, 0.3, 0.2. Would a model using 0.2, 0.3, 0.5 contradict the Core?*

   *Expected reasoning:* No. Core 2.5 names "Relative integration weights" with no values, so any values are conventions.

   *Common wrong answer:* Yes, the Core uses 0.5/0.3/0.2.

   *Response:* Ask the student to find a number in Core 2.5. There is none.

3. *Core 2.5 says the compact form "is offered only as a notational summary". Does that make it less binding?*

   *Expected reasoning:* It is a summary of commitments stated in full elsewhere (Core 2.3), so the exclusion of E from integration still holds; what the summary does not commit to is any particular formula, which is why the weighted sum is ours.

   *Common wrong answer:* It is only notation, so affect could be in integration after all.

   *Response:* Read the next sentence of Core 2.5 aloud: "affective state remains outside the integration that produces the current state".

## Exit and Close (4 minutes)

**Exit ticket**
1. Write the persistence relation exactly.
2. Input 2, Minfo 8, Sim 6. Compute F with E = 7 and with E = 1.
3. With E = 7, is Sim carried into the next cycle?

**Answers**
1. `Persistence of Sim(t) into the next cycle depends on E(t)`.
2. 1.0 + 2.4 + 1.2 = 4.6 in both cases.
3. Yes: 7 ≥ 4 (threshold is a classroom convention).

Close: "E did not touch the number. It decided what the next cycle inherits. Next lesson we find a sentence in the Core itself that seems to say the opposite." Hand out the Q1 Project sheet: the Gate Brief is set today and due after Lesson 8; students read the task tonight, nothing to compute yet.

## Support and extension

- **Support.** For students who put E in the integration line: give the worked example's numbers on a strip with E written in a separate box below a line; they compute F, then write "E decides: carried / not carried" in the box. Repeat with E = 1 and E = 9 on the same row (F stays 5.4).
- **Extension.** Show that no choice of three weights summing to 1 can make F(1) depend on E(1) in the classroom model, and explain why that is a property of the relation's argument list, not of the numbers chosen.

## Homework notes

Kestrel Hill signal box (invented): Dov expects whether a freight train will be held at the junction, 0–10 "hold expected" scale. Rows A (Monday) and B (Tuesday) are both cycle 1.
- Task 1 (2 points, 1 per row; products needed): A: 0.5·6 + 0.3·4 + 0.2·2 = 3.0 + 1.2 + 0.4 = **4.6**. B: 0.5·2 + 0.3·6 + 0.2·9 = 1.0 + 1.8 + 1.8 = **4.6**. Equal F from different inputs, as in the lesson's independent task.
- Task 2 (1 point; both days and the verdict needed): Monday: E(1) = 8 ≥ 4, so the cycle-1 Sim **2** is carried into cycle 2. Tuesday: E(1) = 3 < 4, so cycle 2 uses the fresh **5**. The classmate is wrong: F says nothing about what is carried; the persistence relation, through E, decides what cycle 2 inherits. Accept "Monday starts from 2, Tuesday from 5" with the two threshold comparisons.
- Task 3 (2 points): (1) What is wrong: the sheet makes E(t) part of the *value* of the next simulation, adding content; Core 2.5 says only that persistence of Sim(t) "depends on E(t)", so E decides *whether* Sim is carried, not what it says (accept also Core 2.3, "does not contribute representational content", if a student has read ahead). (1) `Persistence of Sim(t) into the next cycle depends on E(t)`, and Monday's cycle 2 receives Sim **2** unchanged (E(1) = 8 ≥ 4), not 5.0. The relation must be written correctly and the value 2 given for the point. Common error: correcting the weights (for example, *it should be 0.8·Sim + 0.2·E*), which keeps the sheet's mistake.
