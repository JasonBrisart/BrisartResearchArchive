# Q1 Project Rubric — A Model Card for the Kestrel Valley Model

**Grade 9** · The Formal System · **Quarter 1** · **Set in Lesson 1, due after Lesson 8** · **25 points**

Teacher only.

## Task summary

Students write a model card for the classroom model run on six invented Kestrel Valley snapshots under two weight sets, X (0.6, 0.2, 0.2) and Y (0.2, 0.2, 0.6). The card states the Core 2.5 relation and persistence rule, computes `F(t)` with contributions and dominant terms, separates what the Core says from what the model adds and what neither says, discloses source tension 1, and explains what the data cannot show (no recorded `F(t)`; snapshot 6 cannot distinguish any weights). It assesses Lessons 1–8. Agreement with TFL and preference between X and Y earn nothing.

| Criterion | Points | Full | Partial | Substantive error | Missing |
|---|---|---|---|---|---|
| Calculations correct | 6 | All 12 `F(t)` values correct with products shown (6). Error carried forward within a row: a wrong product followed by a correct sum counts as one wrong value. | 9–11 values correct with products shown (11 → 5, 10 → 4, 9 → 3), or all 12 correct with no products shown (4) | 8 or fewer values correct, weights paired with the wrong inputs throughout, or `E(t)` included in the sum (1–2) | No calculation table (0) |
| Dominant contributions identified and explained | 4 | Dominant term correct for all 12 rows, and X snapshot 4 (or another row where the largest weight is not dominant) explained with its numbers (4) | Dominant terms mostly correct (at least 10 of 12) but the explanation is general, without numbers (2–3) | Dominance read from weights (every X row "Input", every Y row "Sim" with no products checked) (1) | No dominant-contribution column (0) |
| Manuscript–model–silence table accurate with sections | 5 | At least four accurate entries per column; every Core entry has a correct section (e.g. Core 2.5 relation, Core 2.3 weighting, Core 2.1 roles); every model entry names its convention (scale, weighted sum, weight values, fixed weights, conditional determinism); "neither" includes e.g. window length or what `F(t)` says about the weather (5) | Entries accurate but fewer than four in a column, or sections missing for one or two Core entries (3–4) | A model addition placed under the Core (e.g. "Core 2.5 gives weights X"; "TFL guarantees same inputs give the same output") (1–2) | No table (0) |
| Tension 1 disclosed accurately | 4 | Both Core 2.1 table passages reported and located; the Core 2.5 relation stated as the model's rule; at least one Core-based reason (Core 2.5 "deliberately absent", Core 2.3 "exclusively as a persistence condition", or illustrative status of the second table) (4) | Both passages reported but one reason missing or one location missing (2–3) | Tension reported but the model then places `E(t)` in the sum, or the tension resolved by deleting one passage without saying so (1) | No tension paragraph (0) |
| What the data cannot show | 3 | States that no `F(t)` was recorded, so the snapshots cannot choose between X and Y (or any weights); shows snapshot 6 gives 6.0 under every valid weight set (w1·6 + w2·6 + w3·6 = 6) and explains that it carries no information about weights; uses "underdetermined" correctly; makes no claim about Bram or real hikers (all four points: 3) | Two or three of these four points (2); exactly one of them, with no false claim (1) | Claims the data show which weight set is right, or draws a conclusion about hikers or weather (1) | No paragraph (0) |
| Quotations exact and attributed | 3 | Every quotation word for word with the correct section; paraphrase not in quotation marks (3) | One quotation slightly altered or one section missing (2) | Two or more altered quotations, or a quotation attributed to the wrong edition or section (1) | No quotations used where the card requires them (relation, persistence rule) (0) |

## Reference values

Weight set X = (0.6, 0.2, 0.2); weight set Y = (0.2, 0.2, 0.6). Contributions listed as `Input(t)` / `Minfo(t)` / `Sim(t)`.

| Snapshot | Codes | X contributions | X `F(t)` | X dominant | Y contributions | Y `F(t)` | Y dominant |
|---|---|---|---|---|---|---|---|
| 1 | (7, 3, 5) | 4.2 / 0.6 / 1.0 | 5.8 | `Input(t)` | 1.4 / 0.6 / 3.0 | 5.0 | `Sim(t)` |
| 2 | (8, 3, 5) | 4.8 / 0.6 / 1.0 | 6.4 | `Input(t)` | 1.6 / 0.6 / 3.0 | 5.2 | `Sim(t)` |
| 3 | (4, 6, 6) | 2.4 / 1.2 / 1.2 | 4.8 | `Input(t)` | 0.8 / 1.2 / 3.6 | 5.6 | `Sim(t)` |
| 4 | (2, 6, 8) | 1.2 / 1.2 / 1.6 | 4.0 | `Sim(t)` | 0.4 / 1.2 / 4.8 | 6.4 | `Sim(t)` |
| 5 | (9, 5, 4) | 5.4 / 1.0 / 0.8 | 7.2 | `Input(t)` | 1.8 / 1.0 / 2.4 | 5.2 | `Sim(t)` |
| 6 | (6, 6, 6) | 3.6 / 1.2 / 1.2 | 6.0 | `Input(t)` | 1.2 / 1.2 / 3.6 | 6.0 | `Sim(t)` |

- **Planted case 1.** X snapshot 4: the largest weight (w1 = 0.6) is on `Input(t)`, but `Sim(t)` dominates (1.6 against 1.2 and 1.2) because `Input(t)` is coded 2 and `Sim(t)` 8.
- **Planted case 2.** Snapshot 6: all inputs equal 6, so `F(t)` = 6·(w1 + w2 + w3) = 6.0 for every valid weight set. A student's "third weight set" must also give 6.0.
- Y snapshot 5 is close (`Sim(t)` 2.4 against `Input(t)` 1.8); students who name `Input(t)` lose the row.
- Exact Core wording for the card: `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`; "Persistence of Sim(t) into the next cycle depends on E(t)"; "Affective state is deliberately absent from this relation." (Core 2.5); first Core 2.1 table, `E(t)`: "Persistence control only — not an integration input"; second Core 2.1 table: "The current state reflects the best available integration of input, memory, simulation, and affect."

## Use of results

| Weak criterion | Next step |
|---|---|
| Calculations | Lesson 3 calculation grid with a fresh Practice_Sets (Q1) case before Lesson 13's traces |
| Dominant contributions | Student_Activities, Reteaching, M3 routine |
| Manuscript–model–silence table | Reteaching, M2 routine; revisit Lesson 5's sort before Lesson 9 |
| Tension 1 | Reteaching, M1 routine; the tension reappears in Lessons 25 and 29 |
| What the data cannot show | Reteaching, M6 routine; Extension (Q1) proof that equal inputs give the same `F(t)` for all weights; Lesson 24 returns to estimation |
| Quotations | Check-the-quote pairing: partner reads the Core passage aloud while the writer checks each word |

The card goes into the Portfolio as the Quarter 1 entry; it is reviewed again for reasoning only in Quarter 4.
