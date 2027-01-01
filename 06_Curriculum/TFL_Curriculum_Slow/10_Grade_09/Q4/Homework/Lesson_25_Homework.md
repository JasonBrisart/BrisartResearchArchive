# Lesson 25 Homework — Anatomy of a Structural Argument
**Grade 9** · The Formal System · **Quarter 4** · **about 25 minutes** · **5 points**

Name: ______________________  Date: ______________

The **Saltmarsh boatyard** is invented. Invented boatwright **Thora** waits for the slipway winch to start (0 = "the winch is certainly not starting now", 10 = "certainly starting now"). The course's classroom model and its conventions (0–10 scale, weights adding to 1, θ = 5) apply; none of them are manuscript values.

## Task 1 — Permitted or not? (2 points)

For each proposal write *permitted* or *not permitted* and the exact Core 4.6 or Core 3.4 phrase that decides it.

(a) Code E(t) as low / medium / high instead of 0–10, with the simulation persisting only at high.

(b) Drop the persistence rule: every cycle, Sim(t+1) is replaced by F(t), whatever E(t) is.

## Task 2 — Finish the argument (3 points)

Invented student Sana has written the first three parts of a structural argument.

> **1. Change.** Add a fourth argument to the bracket: R(t), the amount of static on the boatyard radio, with its own weight w4.
> **2. Position.** Core 2.5 gives the relation with exactly three arguments, `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`, and Core 2.1 says the model is fully defined by its declared set and the belief prior.
> **3. Permitted?** Not as written: it adds an undeclared variable. But static is part of what Thora hears now, so it could be coded as part of Input(t) instead.

(a) Write part 4, cost to testability. Consider both a fixed w4 and a w4 chosen after seeing the record. *(2 points)*

(b) Write part 5, a bounded conclusion: name the conventions, give the verdict, and say what the argument does not show. *(1 point)*
