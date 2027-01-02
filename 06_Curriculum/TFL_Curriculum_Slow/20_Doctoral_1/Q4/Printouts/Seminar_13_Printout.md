# Seminar 13 Printout — From Finding to Formal Critique
**Doctoral Year 1** · Specification Audit · **Quarter 4** · **3 hours**

Name: ______  Date: ______

## Opening problem

**Preparation question.** Write one sentence a critic could say about TFL's evidential status and one about what its text specifies. Name the section each would cite.

| | Sentence | Section cited |
|---|---|---|
| About evidential status | | |
| About what the text specifies | | |

Test each sentence: could a closer reading or a rendering settle it?

## The Brannagh critique draft

*Invented for this course; by Dr Severin Brannagh; circulated to a reading group as 'a critique of TFL'. Paragraphs are numbered for reference. In the margin, mark each paragraph S (status objection), C (complaint) or F (formal point).*

**¶1.** Readers of the Temporal Feedback Loop should begin with an uncomfortable fact: no one has shown that it is true. Neither edition reports a result, and the Core's last section calls the framework “falsifiable” without pointing to a single test it has passed. TFL has never been validated, so its closure claims are empty. A loop that no one has observed cannot be said to close, to reopen or to do anything else, and a reader should treat every mechanism sentence in both editions as a hope rather than a finding. Until someone runs a study, words such as “persist”, “recur” and “resolve” describe nothing that anyone has seen.

**¶2.** It is also one author's framework. Both editions carry the same name and come from the same archive, and neither describes any outside check of its reasoning, any colleague who tried to break it, or any change made in answer to criticism. We are asked to accept an architecture of cognition on one person's say-so. That alone should make a careful reader wary of every section, whatever it claims.

**¶3.** The prose does not help. The Core stacks abstractions such as “persistence-gated updating” and “belief-constrained interpretation under ambiguity” into sentences that take several readings to parse, and its tables restate the prose in a cramped layout. The Exploratory Edition is longer and more ornate still, and it leans on images where a definition is wanted: belief works “in the same way a lens does not appear inside a photograph but determines what the photograph can show”. A specification ought to be readable by the people who are asked to test it. Our reading group lost half its members before Section 3.

**¶4.** There is also something odd in the way the Exploratory Edition says loops end. Its Section 3.2 states: “The loop closes when the simulation is behaviorally enacted, when the environment confirms it — directly or through an observed equivalent event — when its affective charge decays below the threshold needed to sustain it, or when accumulating contradiction pushes the loop toward revision or suppression.” Section 3.4 repeats the first route: “a loop closes when the simulation is behaviorally enacted”. Yet the table in Section 3.1 lists the loop's elements as Input(t), Minfo(t), Sim(t), E(t), F(t) and the belief prior, and none of these is an action. I cannot find what in the loop registers that a simulation has been enacted, and Section 3.6 promises that “no additional undeclared variables are introduced to cover such cases.” Perhaps this is only a detail.

**¶5.** More generally, TFL claims a great deal. The Exploratory Edition reaches for identity, social life and dreaming, and even the cautious Core presents itself as an account of cognition. Large claims need large evidence, and there are no data of any kind: no sample, no effect, no interval, nothing. A framework this ambitious should have arrived with at least one worked dataset.

**¶6.** Nor has anyone tried to replicate anything, because there is nothing to replicate. A framework with no data has no findings to defend, and a framework with no findings has, for now, no claim on our attention. I would rather read one modest experiment than two long manuscripts, and I suspect most of the reading group would agree.

**¶7.** In sum, TFL is unvalidated, it is the work of one author, it is written in dense prose, and it has no data. Until these problems are fixed it should not be taken seriously as a specification, and the reading group should return to it only when someone has tested it. I offer these points in the spirit of a first review.

## Key idea

A **formal critique** is a located argument that a specification fails a stated standard, with a demonstration and a scope line (Convention 17). The **critique standard** is the standard it applies: consistency, determinacy for a named purpose, closure, or derivability. The **scope line** names the edition and the claims the critique affects and does not affect.

| Kind of critique | Standard | Demonstration |
|---|---|---|
| inconsistency critique | consistency | an inconsistency analysis: both readings, any consistency witness, its reading cost (Card 7) |
| underdetermination critique | determinacy for a named purpose | a witness with its consequence for the named purpose |
| closure critique | closure | a closure row (Card 2) |
| derivation critique | derivability | a derivation audit with bridge premises (Card 12) |

A **status objection** is an objection about TFL's evidential standing (unvalidated, no results, one author) rather than about what the specification says. A **complaint** is an objection about style or presentation. Neither is a formal critique. A status fact may appear as one line of context; it is never a demonstration.

> **Card 13 (Convention 17) — Formal critique.** A formal critique gives, in this order: Standard (consistency, determinacy for a named purpose, closure, or derivability) · Located premises (sections with verbatim anchors) · Demonstration (an inconsistency analysis, a witness with its consequence for the named purpose, a closure row, or a derivation audit) · Conclusion · Scope line (the edition, the claims affected and not affected, and any register reading used). An objection about TFL's evidential standing is a status objection; an objection about style is a complaint. Neither is a formal critique. *Classroom convention: the manuscripts give no such rule.*

## Worked example — the closure critique in Brannagh ¶4

**Standard.** Closure. Exploratory 3.6: “It is built entirely from the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, the integrated current state, and belief-based prior constraint.” and “no additional undeclared variables are introduced to cover such cases.”

**Located premises.** Exploratory 3.2: “The loop closes when the simulation is behaviorally enacted, when the environment confirms it — directly or through an observed equivalent event — when its affective charge decays below the threshold needed to sustain it, or when accumulating contradiction pushes the loop toward revision or suppression.” Exploratory 3.4: “a loop closes when the simulation is behaviorally enacted”. Exploratory 3.1: the table declares Input(t), Minfo(t), Sim(t), E(t), F(t) and the belief prior; “Of these five, only Input(t), Minfo(t), and Sim(t) enter the integration function.”

**Demonstration (closure row).**

| Quantity | Where used | Class | Reason |
|---|---|---|---|
| whether the simulation has been “behaviorally enacted” | Exploratory 3.2, 3.4, as a condition that closes the loop | undeclared quantity | Not one of the six declared elements and not a parameter. It cannot be derived without an output variable and a path from the action back into Input(t), and neither is declared. Not an observational term: here enactment is a cause inside the mechanism, not something measured about it. |

Reading (a): enactment closes the loop directly, so the loop must register an action, and the row stands. Reading (b): enactment closes the loop only through its sensory consequences (the action changes the world, and the change arrives as Input(t) and confirms the simulation). That needs a bridge premise the edition does not state, and it costs the edition a separate closure route: enactment becomes a case of “when the environment confirms it”.

**Conclusion.** As written, the Exploratory Edition's enactment route to closure needs either an undeclared action variable, against its own Exploratory 3.6, or an unstated bridge premise under which enactment is no longer a distinct closure condition.

**Scope line.** Edition: Exploratory. Affected: 3.2, 3.4, 4.3 (“is repeatedly closed by behavior or feedback that confirms rather than contradicts it”), the Abstract (“Loops resolve through the agent's own action”) and 4.5 (“no enactment”). Not affected: the Core, which makes no enactment claim (Core 2.3 names only “released, replaced, or allowed to decay”), and the Exploratory's routes through matched input, decay and contradiction. The “observed equivalent event” route raises a separate question this critique does not cover. Register reading: none.

**Non-example.** Brannagh ¶1: 'TFL has never been validated, so its closure claims are empty.' This is a status objection. Its premise is true, but closure is a property of the text, shown or refuted by a closure row; the sentence names no standard, locates no premise and demonstrates nothing.

## Practice — an inconsistency critique across editions

The reading group's point: 'Exploratory 4.2 lets belief take over even against the evidence, and the Core does not.' Write it as a formal critique.

- Exploratory 4.2: “belief shapes perception, and perception reaffirms belief, cycle after cycle, until belief-congruent simulations come to dominate the loop's ongoing content almost entirely, regardless of how proportionate that dominance is to the evidence actually available.”
- Exploratory 4.2, the sentence before: the belief “filters ambiguous incoming information so that confirmatory readings are favored”.
- Core 4.2: “Stronger priors are expected to preserve interpretation against mild contradiction, while stronger contradiction redirects the loop toward revision or suppression depending on the remaining affective support behind the active simulation.”
- Core 2.4 (K4): the prior constrains retrieval and simulation “when input remains underdetermined”.

| Template line | Sentence starter | Your text |
|---|---|---|
| Standard | 'The critique applies the standard of …' | |
| Located premises | 'Passage 1 (section): [exact words]. Passage 2 (section): [exact words].' | |
| Demonstration: reading (a) | 'Under reading (a), “regardless” means …, so both passages hold; the cost is …' | |
| Demonstration: reading (b) | 'Under reading (b), … which conflicts with …' | |
| Conclusion | 'The passages are consistent only if …' | |
| Scope line | 'Edition … Affected … Not affected … Reading used …' | |

**Scope box** (fill both columns for every critique you write today).

| Core: affected / not affected | Exploratory: affected / not affected |
|---|---|
| | |

## On your own — a derivation critique of Core 3.1

> Core 3.1: “System behavior may take the form of rapid resolution, sustained recurrence, or escalation under unresolved contradiction. These regimes are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input.”

Write a complete Card 13 critique of the *escalation* part of this claim. Your demonstration must include two admissible renderings that differ only in what sets E(t), traced for three cycles, and a derivation audit (Card 12).

**Background (every number is a rendering convention).** Weights 0.5/0.3/0.2. Belief value 0.5 (no lean), so Minfo(t) = 0.5 each cycle. Readout: X if F(t) > 0.5. Persistence into t + 1 iff E(t) ≥ 4. Revision when m(t) ≥ 0.5 (revised content = Input(t)). An active simulation anticipating X at 0.8 at t = 1. Input(t) = 0.45 at t = 1, 2, 3. The simulated outcome carries a stake of 5 points.

**Reading of “escalation” for this task** (state it in your scope line): a rise across cycles in affective intensity or recurrence while a contradiction stays unresolved (mismatch present but below the revision condition).

| t | Input(t) | a(t) | m(t) | F(t) | call | E(t), rendering 1 | E(t), rendering 2 | persists into t + 1? |
|---|---|---|---|---|---|---|---|---|
| 1 | 0.45 | 0.9 | 0.35 | | | | | |
| 2 | 0.45 | | | | | | | |
| 3 | 0.45 | | | | | | | |

Rendering 1, what sets E(t): ________________________________

Rendering 2, what sets E(t): ________________________________

Derivation audit: claim · declared premises used · bridge premise (stated elsewhere? adds an undeclared quantity?) · verdict.

## Exit ticket

1. Brannagh ¶2 says the framework is 'one author's framework'. Which kind of objection is this, and which line of Card 13 can it never fill?
2. In your escalation critique, which of Core 3.1's other two regimes follows without any bridge premise, and from which Constraint Sheet statements?
3. Brannagh ¶4 ends 'Perhaps this is only a detail.' Which line of a formal critique does the job that sentence was trying to do?

## Cards for this seminar

> **Card 2 (Convention 3) — Closure classes.** Classify every quantity a passage uses as: declared variable (Input(t), Minfo(t), Sim(t), E(t), F(t), the belief prior); parameter (a dimension named in Core 2.5); derived quantity (give the rule that defines it from declared variables); observational term (something measured or done, whose link to the variables is left to observational renderings, Core 4.4, 4.6); or undeclared quantity (none of these: a finding under Core 3.4 and Exploratory 3.6). *Classroom convention: the manuscripts give no such rule.*

> **Card 3 (Conventions 5 and 6) — Core Constraint Sheet, admissibility, rendering format.**
> - K1 Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): “Integration input”; E(t): “Persistence control only — not an integration input”; F(t): “Output of integration”; belief prior: “Cross-cycle constraint, not a momentary variable”.
> - K2 Core 2.2: “At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating.”
> - K3 Core 2.3: “Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting.”
> - K4 Core 2.4: “Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined.”
> - K5 Core 2.5: “F(t) = Integration[Input(t), Minfo(t), Sim(t)]” · “Affective state is deliberately absent from this relation.” · “Persistence of Sim(t) into the next cycle depends on E(t)”
> - K6 Core 2.5: “Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation.”
> - K7 Core 3.4: “It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint.”
> - K8 Core 3.4 (table and last paragraph): “Strong affective support tends to keep a simulation active across cycles.” · “Mismatch can trigger revision or release of the active simulation.” · “As contradiction intensifies, the active simulation becomes more likely to be revised or let go.” · “The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release.”
> - K9 Core 4.6: “Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives.” Its last item is a research-rendering condition.
>
> A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register. The sheet is a classroom selection of the Core's mechanism statements. The predictions of Core 3.2, 4.1 and 4.2 are not on it: they are consequences, checked in Seminar 6. Renderings satisfy “bounded cycles” and “fixed temporal windows” by numbering their cycles.
>
> Rendering format: a rendering states, for cycles t = 1, 2, 3, …: the integration rule; how a simulation is formed; how E(t) is set; the persistence rule (the threshold and what it is compared with); the fading rule; the revision rule; the belief-prior rule; the readout. Every number in it is a rendering convention, not a manuscript value: neither edition gives one. Cycles are numbered only; no rendering gives them a length or a duration. Default scales: Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean); ambiguity a(t) = 1 − |2·Input(t) − 1|; mismatch m(t) = |Sim(t) − Input(t)|; E(t) is a non-negative number; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5. *Classroom convention: the manuscripts give no such rule.*

> **Reading register (Convention 4).**
> - RR1: Core 2.5's “depends on E(t)” says persistence varies with E(t) but not in which direction. The direction comes from the Core 3.4 table (“Strong affective support tends to keep a simulation active across cycles.”): no admissible persistence rule makes a simulation less likely to persist when affective support rises.
> - RR2: Core 3.4's “the possibility of contradiction-driven revision or release” and Core 4.6's “contradiction-driven updating or suppression” are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
> - RR3: Core 2.5's “how strongly … contribute” allows any weight value, including zero. The positive-weight reading is reported wherever it changes a verdict.
> - RR4: In the Core, “simulation strength” is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
> - RR5: Where a consequence names ambiguous input, “ambiguous” means input the rendering's own rule treats as underdetermined (Core 2.4). Where a consequence names no input condition, it is checked for all inputs.
>
> An answer that argues the alternative reading earns full credit when it states the reading and follows it correctly. *Classroom convention: the manuscripts give no such rule.*

> **Card 7 (Convention 11) — Consistency and precedence.** Two passages are consistent when some reading, or some admissible rendering, satisfies both. Record the consistency witness and its reading cost (the plain sense it strains). They are inconsistent when every reading that satisfies one violates the plain sense of the other. Precedence (classroom convention): when two passages of one edition conflict, prose that defines or restricts a variable's role governs a table offered as a restatement or an illustration; for any claim made as TFL's, the Core governs the Exploratory Edition. Precedence never decides what the Exploratory Edition itself claims, and the conflict is still recorded as a finding. The manuscripts give no precedence rule, only hints: “The table below restates each element's operational definition and functional role for reference” (Core 2.1); the column heading “Illustrative description” (Core 2.1, second table); “These boundary conditions rest on four structural requirements, restated here for direct reference” (Core 3.4); “This compact form is offered only as a notational summary of what the preceding subsections already state in full.” (Core 2.5). *Classroom convention: the manuscripts give no such rule.*

> **Card 12 (Convention 16) — Derivation audit.** Record: the claim (verbatim, with section); the declared premises used (the Constraint Sheet, or the edition's own mechanism sections); each bridge premise needed, with whether the edition states it elsewhere and whether it adds an undeclared quantity; and the verdict: follows from declared premises / follows given the stated bridge premises / does not follow (a redescription). *Classroom convention: the manuscripts give no such rule.*

> **Arithmetic and rounding (Convention 22).** Carry unrounded values through a calculation. Report F(t), SE and interval limits to two decimals, giving a terminating third decimal where it decides a comparison (e.g. 0.075). Round a newly formed simulation to one decimal where a rendering says so. Always round n up. *Classroom convention: the manuscripts give no such rule.*

## Critique round — challenge cards

> **Defence moves (recalled from Master's 2).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move. *Classroom convention: the manuscripts give no such rule.*

**Round 1 (whole group): the worked closure critique.**
- **Card 1.** 'Your closure critique is just a complaint that the Exploratory Edition is vague.' *Target answer:* a complaint objects to style; this critique names a standard (the edition's own Exploratory 3.6), locates its premises verbatim and demonstrates with a closure row. Move: hold the position with a reason.
- **Card 2.** 'Citing Exploratory 3.6 against the Exploratory Edition is unfair.' *Target answer:* a closure critique holds an edition to its own stated commitment, and Exploratory 3.6 is that commitment; the Core makes no enactment claim to cite. Move: hold the position with a reason.

**Round 2 (trios): your Core 3.1 derivation critique.**
- **Card 3.** 'Your rising-intensity rendering is inadmissible: affect rising under contradiction runs against K8.' *Target answer:* K8 concerns contradiction that intensifies; in the trace the mismatch stays at 0.35, and a mismatch of 0.5 or more still revises. Move: cite evidence (the trace and K8's wording).
- **Card 4.** 'Your two renderings differ in more than what sets E(t).' *Target answer:* compare the rule lists line by line. If only the E(t) rule differs, hold the position with a reason; if not, change the analysis (replace the witness).
- **Card 5.** 'The Exploratory Edition is also TFL, so it supplies the premise and there is no critique.' *Target answer:* the scope line records the premise as Exploratory 4.5's; for a claim made as TFL's the Core governs (Card 7), and the Core states no such premise. Move: hold the position with a reason, or concede and narrow if your scope line left out the Exploratory.
