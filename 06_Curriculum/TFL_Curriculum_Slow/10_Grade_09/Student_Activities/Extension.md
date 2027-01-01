# Extension
**Grade 9** · The Formal System · **Student Activities** · **Quarters 1–4**

Name: ______________________  Date: ______________

One deeper task per quarter for students who are secure on the quarter's core (for example, 17 or more on the quiz). Each task asks for reasoning the lessons did not require; none is more of the same. All weights, thresholds and scales are classroom conventions, not manuscript values. Teacher notes follow each task.

---

## Quarter 1 — When can a record tell weights apart?

Classroom model: `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, weights at least 0, adding to 1.

1. Show algebraically that if all three inputs equal the same value v, then `F(t)` = v for every valid weight set. What does such a record tell anyone trying to find the weights?
2. Using w3 = 1 − w1 − w2, show that `F(t)` = `Sim(t)` + w1·(`Input(t)` − `Sim(t)`) + w2·(`Minfo(t)` − `Sim(t)`). Use this form to explain why a record with `Minfo(t)` = `Sim(t)` can fix w1 but never w2.
3. Two invented records, with *different* inputs: A (`Input(t)` 5, `Minfo(t)` 3, `Sim(t)` 1, `F(t)` 3.6) and B (3, 2, 1, `F(t)` 2.3). Show that (0.5, 0.3, 0.2), (0.4, 0.5, 0.1) and (0.6, 0.1, 0.3) all fit both. Using the form in task 2, explain why two different records still fail here, and write a rule for when two records *can* fix the weights.

**Teacher notes.** (1) w1·v + w2·v + w3·v = (w1 + w2 + w3)·v = v; the record fits every weight set, so it cannot distinguish any (Lesson 3 extension, Q1 Project snapshot 6). (2) Substitute and collect terms. If `Minfo(t)` − `Sim(t)` = 0, w2 has nothing to multiply, so the record carries no information about it. (3) A: 1 + 4w1 + 2w2 = 3.6 → 2w1 + w2 = 1.3; B: 1 + 2w1 + w2 = 2.3 → 2w1 + w2 = 1.3. The same equation twice: the differences (4, 2) and (2, 1) point the same way, so B adds nothing. Checks: (0.5, 0.3, 0.2) → 2.5 + 0.9 + 0.2 = 3.6 and 1.5 + 0.6 + 0.2 = 2.3; (0.4, 0.5, 0.1) → 2.0 + 1.5 + 0.1 = 3.6 and 1.2 + 1.0 + 0.1 = 2.3; (0.6, 0.1, 0.3) → 3.0 + 0.3 + 0.3 = 3.6 and 1.8 + 0.2 + 0.3 = 2.3. Rule: two records fix the weights when their difference pairs (`Input(t)` − `Sim(t)`, `Minfo(t)` − `Sim(t)`) are not multiples of each other. Strong answers add that this is a fact about the classroom model's algebra, not about TFL, which gives no weights (Core 2.5).

---

## Quarter 2 — When does the threshold matter?

Weights (0.5, 0.3, 0.2), `Sim(1)` = 4; rules T1–T3.

1. Build a four-cycle invented record in which changing θ from 5 to 6 changes the final `F(t)`, and one in which it does not. Show both traces under both thresholds.
2. Explain the difference in general terms: what has to be true of the `E(t)` values and the `F(t)` values for a threshold change to reach the final cycle?
3. Write one bounded conclusion that covers all four traces.

**Teacher notes.** One worked pair (any correct pair earns full credit). Rows (`Input(t)`, `Minfo(t)`) = (2, 6), (6, 6), (8, 6), (8, 6).
- Record P, `E(t)` = 7, 5, 4, 6. θ = 5: `F` 3.6 persist, 5.6 persist (`E` = 5), 6.6 release → 7, 7.2. θ = 6: 3.6 persist, 5.6 release → 6, 7.0 release → 7, 7.2. Final `F` **7.2 both**: the paths differ, but both release in cycle 3 into the same rounded value 7.
- Record Q, `E(t)` = 7, 5, 6, 6. θ = 5: 3.6, 5.6, 6.6, 6.6 (never released). θ = 6: 3.6, 5.6 release → 6, 7.0 persist (`E` = 6), 7.0. Final `F` **6.6 vs 7.0**.
(2) A threshold change matters only where some `E(t)` lies between the two thresholds (here `E(t)` = 5); and it reaches the end only if the different release decision changes the `Sim(t)` that is in place at the last cycle — a later release can wipe out the difference when both paths round to the same value. (3) For example: ‘In these runs of the classroom model (weights 0.5, 0.3, 0.2; release with rounding — classroom conventions), moving θ from 5 to 6 changed the final F only when a cycle with E(t) = 5 was followed by no later release; this shows how the model's conventions interact, not anything about TFL's threshold, which the Core names without a value (Core 2.5).’

---

## Quarter 3 — Weights without the sum rule

Drop the convention that the weights add to 1 (keep them at least 0).

1. How many records are needed now to fix w1, w2, w3? Why?
2. Invented records: A (`Input(t)` 4, `Minfo(t)` 2, `Sim(t)` 6, `F(t)` 4.6), B (2, 7, 4, `F(t)` 5.0), C (6, 6, 2, `F(t)` 6.0). Find the weights and check one record.
3. Record D (4, 4, 4, `F(t)` 4.8) fits no weights in the course's classroom model (as with Lesson 24's record D, equal inputs force `F(t)` to equal them). Does it fit yours? What does that show about what record D was evidence against?
4. Which model would you rather test, the one with the sum rule or without? Give one reason for each side.

**Teacher notes.** (1) Three unknowns need three records whose inputs are independent (no record a combination of the others); with two, a whole line of weight sets fits. (2) Solving gives w1 = 0.5, w2 = 0.4, w3 = 0.3 (they add to 1.2). Check A: 2.0 + 0.8 + 1.8 = 4.6; B: 1.0 + 2.8 + 1.2 = 5.0; C: 3.0 + 2.4 + 0.6 = 6.0. (3) With the sum rule, equal inputs of 4 force `F(t)` = 4.0, so 4.8 cannot fit. Without it: D: 2.0 + 1.6 + 1.2 = 4.8 — it fits. So D was evidence against the sum-rule convention (or the coding), not against weighted sums as such; which assumption a misfit counts against depends on the model you state. (4) With the sum rule: fewer unknowns, so fewer records fix the weights, and more records can contradict it (D does). Without it: fits more records but rules out less. Strong answers connect this to Lesson 11's testable claim and say that neither version is a TFL value (Core 2.5, 4.6).

---

## Quarter 4 — A classroom rule for revision

Core 2.5 names "conditions of revision", which "determine how strongly contradiction redirects the active simulation", and the course's model has none (Lesson 17). Invented proposal: **‘Contradiction rule: if `Input(t)` and `Sim(t)` differ by 5 or more, the simulation is revised: `Sim(t+1)` = `F(t)` rounded, whatever `E(t)` is.’**

1. Write a structural argument in five parts about adding this rule to the classroom model. In part 1 list every convention the rule adds.
2. In part 2, deal with this difficulty: Core 2.3 says affect's "role is restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay", while Core 3.4 says "Mismatch can trigger revision or release of the active simulation." Does a rule that revises *whatever `E(t)` is* conflict with either passage?
3. Run the rule on one invented cycle of your own and show a case where it changes `Sim(t+1)` compared with T2 alone.

**Teacher notes.** (1) Conventions added: measuring contradiction as the difference between `Input(t)` and `Sim(t)`; the cut-off 5; the choice that revision sets `Sim(t+1)` = `F(t)` rounded (rather than, say, moving part of the way); and that revision overrides persistence. Permitted? Not as "parameter values": the rule is a new rule form, not a number set for a run (Lesson 25). The defensible route is that Core 2.5 names conditions of revision, which "determine how strongly contradiction redirects the active simulation", and is silent on their form; so the rule may be argued as a labelled classroom specification of that named dimension. It removes nothing on Core 4.6's not-permitted list, and it gives the model a route for the Core 3.4 defining condition "the possibility of contradiction-driven revision or release", which the classroom model lacked (Lesson 17). A strong argument therefore finds the rule consistent with the Core as a labelled classroom choice, and closer to TFL than the model without it. Testability: the cut-off must be fixed before the records are seen, or it becomes a free value. (2) A strong answer notices that Core 2.3 restricts what *affect* does, not what contradiction does, so revision driven by mismatch does not give affect a new role; and that the Core does not say which wins when strong affect meets strong contradiction — that ordering is silence, so the "whatever `E(t)` is" clause is a classroom choice, to be labelled. (3) For example, weights (0.5, 0.3, 0.2), `Sim(t)` = 2, `Input(t)` = 8, `Minfo(t)` = 6, `E(t)` = 7: `F` = 4.0 + 1.8 + 0.4 = 6.2; T2 alone persists (`Sim(t+1)` = 2); the contradiction rule revises (`Sim(t+1)` = 6).
