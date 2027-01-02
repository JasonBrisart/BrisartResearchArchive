# Seminar 13 Homework — The Maddersfield Objections
**Doctoral Year 1** · Specification Audit · **Quarter 4** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Use Card 13 (printed below) and clean copies of both editions. Quote the manuscripts exactly, with section numbers. Every number you add to a rendering is a rendering convention; label it so.

**The Maddersfield objections** (invented for this course). A discussion group at Maddersfield sent four objections about TFL to a seminar convenor:

1. 'TFL is one author's idea and has never been tested, so nothing in it can be relied on.'
2. 'The Core's tables are hard to read: the same ideas appear once in prose and again in tables, and the layout is cramped.'
3. 'The Core's delayed-reentry claim needs somewhere to keep the simulation while it is inactive, and the Core never says where.'
4. 'The Exploratory Edition's altered states need integration weights that shift when contradiction-checking input is reduced. Does the Core allow weights to change like that?'

## Task 1 — Sort the objections (4 points)

For each objection, say whether it is a status objection, a complaint or a formal point, with one sentence of reason. For each formal point, name the kind of formal critique it would become (inconsistency, underdetermination, closure or derivation) and the point or claim it would target. (1 point each.)

## Task 2 — Objection 3 as a formal critique (6 points)

Rewrite objection 3 as a formal critique in the Card 13 format:
- **Standard** (1 point): name it, and for determinacy name the purpose.
- **Located premises** (1 point): sections with verbatim anchors.
- **Demonstration** (2 points): two admissible renderings that differ only in whether a released simulation is kept, with the intensity it carried, for later reentry. Use the background below, give each rendering's rule for keeping (or not keeping) a released simulation, trace both to t = 6, and state the consequence on which they differ.
- **Conclusion** (1 point).
- **Scope line** (1 point): the edition, the claims affected and not affected, any register reading used.

**Background for the demonstration (invented; every number is a rendering convention).**
- Weights 0.5/0.3/0.2; readout X if F(t) > 0.5, not-X if F(t) < 0.5.
- Belief value 0.5 (no lean), so Minfo(t) = 0.5 every cycle.
- The stake on the expected outcome sets E(t), and persistence into t + 1 requires E(t) ≥ 4. Revision when m(t) ≥ 0.5 (revised content = Input(t)).
- A newly formed simulation is F(t − 1) under clear input (a(t) < 0.6) and (F(t − 1) + 0.5) ÷ 2 under ambiguous input (a(t) ≥ 0.6), rounded to one decimal. Simulations formed in the interval carry a stake of 1 point.
- When a simulation is active (persisting or re-entering), no new simulation is formed.
- Sequence: a simulation anticipating X at 0.9 is active at t = 1. Stakes 7, 7, 2 at t = 1–3; Input(t) = 0.6 at t = 1–3. Input(t) = 0.2 at t = 4 and 5. At t = 6, Input(t) = 0.5, and the cue overlap between cycle 6 and cycles 1–3 is 0.8.

| t | Input(t) | a(t) | active simulation | Sim(t) | F(t) | call |
|---|---|---|---|---|---|---|
| 1 | 0.6 | | | 0.9 | | |
| 2 | 0.6 | | | | | |
| 3 | 0.6 | | | | | |
| 4 | 0.2 | | | | | |
| 5 | 0.2 | | | | | |
| 6, rendering with a store | 0.5 | | | | | |
| 6, rendering without a store | 0.5 | | | | | |

> **Card 13 (Convention 17) — Formal critique.** A formal critique gives, in this order: Standard (consistency, determinacy for a named purpose, closure, or derivability) · Located premises (sections with verbatim anchors) · Demonstration (an inconsistency analysis, a witness with its consequence for the named purpose, a closure row, or a derivation audit) · Conclusion · Scope line (the edition, the claims affected and not affected, and any register reading used). An objection about TFL's evidential standing is a status objection; an objection about style is a complaint. Neither is a formal critique. *Classroom convention: the manuscripts give no such rule.*

> **Card 4 (Convention 7) — Witness.** A witness for a point: two admissible renderings that differ only in their setting of that point; one input sequence; the trace of each, cycle by cycle; the consequence on which they differ; and the Constraint Sheet statements both satisfy. A witness shows that the specification leaves a point undecided. It does not show that the point matters (Seminar 8), or that either setting is true. *Classroom convention: the manuscripts give no such rule.*

*Optional and unscored:* note which step of today's seminar you will apply to your Q4 project topic.
