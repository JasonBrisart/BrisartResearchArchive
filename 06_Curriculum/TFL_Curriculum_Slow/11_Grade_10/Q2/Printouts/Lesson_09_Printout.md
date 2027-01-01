# Lesson 9 Printout — Four Commitments
**Grade 10** · The Gate and the Commitments · **Quarter 2** · **50 minutes**

Name: ______  Date: ______

## Opening problem

A harbour rule says: *Every ferry must carry one life jacket per passenger.*

1. Describe a ferry this rule rules out. ______________________________
2. A second rule says: *Ferries should be safe.* Describe a ferry this rule rules out. ______________________________

## Key idea

The Core states what it is committed to in one sentence:

> "Its central commitments are fourfold: affective intensity governs whether simulations persist across windows, belief-conditioned retrieval constrains simulation content under ambiguity, contradiction redirects the loop through revision or suppression, and these dynamics arise from the structured interaction of the declared variables rather than from unspecified latent stages." (Core 1.0)

A **central commitment** is one of the four statements Core 1.0 introduces with "Its central commitments are fourfold". We call them C1 to C4, in that order. A commitment is useful because it rules out some models.

The belief prior is a "Cross-cycle constraint, not a momentary variable" (Core 2.1 table). Belief "does not function as an independent stage within each cycle" (Core 2.4).

**Declared elements (Core 2.1):** Input(t), Minfo(t), Sim(t), E(t), F(t), and the belief prior. Anything else a model uses is undeclared.

## Worked example

**C1:** "affective intensity governs whether simulations persist across windows" (Core 1.0)

| Step | |
|---|---|
| Claim in plain words | Whether a simulation is carried into the next window is decided by E(t). |
| It forbids a model in which … | … something else (recency, elapsed time, a fixed count) decides carry-over and E(t) plays no part. |
| A line that breaks it | A simulation formed in either of the last two cycles is always kept; any older one is dropped. |
| A line that keeps it | A simulation is carried into cycle t+1 if E(t) ≥ 4 (classroom convention). |
| Verdict on the breaking line | Breaks C1: recency, not affective intensity, governs persistence. |

**Not a breach:** *The belief prior is strengthened a little each time a foggy morning brings a delay; it is not recalculated inside each cycle, and it shapes which past mornings are retrieved when the fog report is unclear.* This keeps C2. The belief prior is declared (Core 2.1) and this is its cross-cycle role (Core 2.4).

## Practice

Complete the table. Starter: *This commitment would be broken by a model in which …*

| Commitment | Claim in plain words | It forbids a model in which … | A line that would break it |
|---|---|---|---|
| C2 | | | |
| C3 | | | |
| C4 | | | |

## On your own

The invented **Quayside Model** was written by a harbour modelling club for Ines, the dispatcher at Harrow Quay, who forms expectations about whether the 9:40 ferry will be late. Weights and threshold are classroom conventions, not manuscript values.

For each line write **consistent** or **breaks C1 / C2 / C3 / C4**, and one sentence of reason.

| Line | Quayside Model specification | Ruling | Reason |
|---|---|---|---|
| Q1 | Each cycle combines Input(t), Minfo(t) and Sim(t) into F(t) with weights 0.5, 0.3 and 0.2 (classroom convention). | | |
| Q2 | A simulation is carried into the next cycle if E(t) ≥ 4 (classroom convention); otherwise a fresh simulation is formed. | | |
| Q3 | Between integration and carry-over, a mood stage computes M(t), the dispatcher's overall mood over the last three cycles, and passes it to the next cycle. | | |
| Q4 | When the fog report is unclear, Sim(t) is set to the average of all past mornings, the same whatever belief prior has been stabilized. | | |
| Q5 | When the harbour board contradicts the active simulation, the simulation is revised or dropped depending on how much affective support it still has. | | |
| Q6 | The belief prior is not recalculated inside each cycle; it shapes which past mornings are retrieved when the fog report is unclear. | | |

## Exit ticket

1. Write the four commitments in key words.
   C1 ______________ C2 ______________ C3 ______________ C4 ______________
2. A specification line says: *After each cycle a worry counter adds up how many ferries were late this week and raises Sim(t) directly.* Which commitment does it break? Why? ______________________________
3. True or false: the Core describes the belief prior as a step performed inside every cycle. ______
