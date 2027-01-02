# Seminar 2 Printout — Closure: What the Dynamics Talk About
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **3 hours**

Name: ______  Date: ______

## Opening problem

*Preparation question (bring your answer):* List every noun phrase in Core 4.1 and 4.2 that names something that can be greater or smaller.

Core 4.1: ____________________________________________

Core 4.2: ____________________________________________

## Key idea

- Both editions claim closure. Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint." Exploratory 3.6: "It is built entirely from the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, the integrated current state, and belief-based prior constraint."
- A **closure audit** is an inventory of every quantity a set of passages uses, each classified as declared variable, parameter, derived quantity, observational term or undeclared quantity (Card 2). Only an undeclared quantity is a finding.
- "Derived" carries a duty: write the rule that computes the quantity from declared variables.
- The **reading register** is the course's list of adopted readings for passages that have two plain readings (RR1–RR5). Its first entry, RR4, is adopted today.

> **Card 2 — Closure classes (Convention 3)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Classify every quantity a passage uses as: declared variable (Input(t), Minfo(t), Sim(t), E(t), F(t), the belief prior); parameter (a dimension named in Core 2.5); derived quantity (give the rule that defines it from declared variables); observational term (something measured or done, whose link to the variables is left to observational renderings, Core 4.4, 4.6); or undeclared quantity (none of these: a finding under Core 3.4 and Exploratory 3.6).
>
> **Default scales** (classroom convention; printed again on Card 3). Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for an outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean). Mismatch m(t) = \|Sim(t) − Input(t)\|. Ambiguity a(t) = 1 − \|2·Input(t) − 1\|. Recurrence count = the number of cycles in which a content label is active.

> **Reading register (Convention 4)** — grows as readings are adopted
> *Classroom convention: the manuscripts give no such rule.*
>
> - **RR4** (Seminar 2): In the Core, 'simulation strength' is a description defined through persistence and influence (Core 5.1), not a separate state variable. A rendering may compute it, but may not use it as an extra quantity that drives persistence.
>
> Keys apply the register. An answer that argues the alternative reading earns full credit when it states the reading and follows it correctly.

## Worked example

**Simulation strength** (the Dunnerholme draft says *declared variable*).

| | Core | Exploratory |
|---|---|---|
| Wording | Core 5.1: "Simulation strength is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior." | Exploratory 5.0: "Simulation strength is, at present, inferred from recurrence and its influence on ambiguity-sensitive behavior rather than directly observed" |
| Declared? | No (not in Core 2.1 or Core 3.4) | No (not in Exploratory 3.1) |
| Parameter? | No: Core 2.5 names the conditions of fading, not strength | No |
| Derived? | Yes under RR4: a description built from the persistence record and from influence on behaviour (observational) | Either an attribute of Sim(t) (closure kept) or an extra quantity (against Exploratory 3.6); the edition does not say |
| Verdict | derived description; closure kept; reading cost: Core 2.5 speaks of strength as something that can *diminish* | underdetermined |

This is source tension 3, second half: "described only through" (Core 5.1) against "inferred from ... rather than directly observed" (Exploratory 5.0).

**Non-example.** A note in the draft: 'Core 4.1 uses "ambiguity", which is not declared, so the Core breaks closure.' It never tried to derive the term. Ambiguity is a property of Input(t): a(t) = 1 − |2·Input(t) − 1|. Derived, not undeclared.

## Practice

**The Dunnerholme term inventory** (invented; a reading group's closure table; four draft classes are wrong).

| # | Term | Where | Draft class |
|---|---|---|---|
| 1 | simulation strength | Core 2.5 | declared variable |
| 2 | persistence threshold | Core 2.5 | parameter |
| 3 | affective support | Core 2.5 | declared variable (E(t)) |
| 4 | contradiction | Core 3.1 | derived quantity |
| 5 | recurrence | Core 3.1 | derived quantity |
| 6 | cue overlap | Core 3.2 | derived quantity |
| 7 | affective intensity attached to the earlier simulation | Core 3.2 | declared variable (E(t)) |
| 8 | ambiguity | Core 4.1 | undeclared quantity |
| 9 | behavioral selection | Core 4.1 | declared variable |
| 10 | prior strength (Core 4.2's stronger priors) | Core 4.2 | undeclared quantity |

**Guided (in pairs): rows 4, 8 and 5.** Write the class, the rule on the default scales, and the check values.

| Term (section) | Class | Rule from declared variables (default scales) | Check values | What the Core leaves open |
|---|---|---|---|---|
| contradiction (Core 3.1) | | | Sim 0.8, Input 0.3: m = ____ ; Sim 0.8, Input 0.7: m = ____ | |
| ambiguity (Core 4.1; Core 2.4) | | | Input 0.5: a = ____ ; 0.3: a = ____ ; 0.9: a = ____ | |
| recurrence (Core 3.1) | | | label L active at cycles 1, 2 and 5 of six: count = ____ | |

*Frame for a derived row:* '[Term] is derived: at cycle t it equals [rule], computed from [declared variables]; what the Core leaves open is [measure or label], which Core 4.6 permits as [adaptation].'

## On your own

Give the class, the reason and (for derived terms) the rule. Term 2 is from the Exploratory Edition: give its class for that edition.

1. behavioral selection — Core 4.1: "interpretation and behavioral selection are expected to drift more strongly toward outcomes that remain congruent with the active simulation" (inventory row 9)
2. behavioral pull — Exploratory 3.4: "A loop escalates when recurrence, affective intensity, or behavioral pull increases across successive cycles"
3. cue overlap — Core 3.2: "the degree of cue overlap at reactivation" (inventory row 6)
4. stronger priors — Core 4.2: "Stronger priors are expected to channel retrieval toward memory content that remains consistent with the established belief structure." (inventory row 10)

| Term | Class | Reason (with section) | Rule, if derived |
|---|---|---|---|
| behavioral selection | | | |
| behavioral pull (Exploratory) | | | |
| cue overlap | | | |
| stronger priors | | | |

## Critique round

Each author presents the On your own rows. Critics choose from these cards; the author answers with a named defence move.

- 'Behaviour is undeclared, so closure fails.'
- 'The phrase "Stronger priors" names a quantity the Core never declares.'
- 'Cue overlap needs a stored context the Core never mentions.'

> **Defence moves (Convention 21; recalled from Master's 2)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.

## Exit ticket

1. Row 7, *affective intensity attached to the earlier simulation* (Core 3.2), draft class *declared variable (E(t))*. Is the draft right? What must a rendering keep for the term to have a value at reactivation?
2. Classify *faster decay* (Core 2.5, second paragraph: "they specify the conditions under which the same loop yields stronger continuity, faster decay, or more rapid redirection").
