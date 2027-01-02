# Seminar 11 Printout — Nesting, Levels and Edition Scope
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **3 hours**

Name: ______  Date: ______

## Opening problem

Preparation question: list every kind of account or level mentioned in Core 5.4 and Exploratory 5.0, and note whether each edition places TFL inside it, places it inside TFL, or leaves it unspecified. In class you will lay the two lists side by side (Table 2) and mark what one edition lists and the other drops.

## Key idea

- A **host account** is a larger account in which a nesting claim places TFL. The **nesting direction** says whether an edition places TFL inside a larger account (TFL as a component) or other phenomena inside TFL (TFL as the host).
- An **interface map** gives, for each TFL variable and parameter, the host construct it corresponds to, and, for each host construct that touches the loop, whether it enters as input, as a parameter setting, or not at all. It ends with the closure check (Card 11).
- A nesting claim whose host is only named is recorded as *asserted, interface unspecified*, with the interface requirements stated.
- A **level of description** is either functional (what the variables do) or implementation (where and in what tissue it happens).

## Table 1 — the Pellmarsh architecture

*Invented for this course; not a summary of any published theory.* A system for routine calls, shown here running a weigh-house clerk's task: X = 'the next cart is over the weight limit'.
- **Report buffer:** refreshed once per cycle with the features currently sensed (axle sag, wheel sound, load height), each on a 0–1 scale.
- **Goal register:** holds the current goals (for example 'keep the queue moving' and 'catch overloaded carts') and the points each outcome of the current task is worth (a correct over-weight call earns 8 points on market days and 2 on other days).
- **Long-term store:** keeps a record of each past episode (its features and its outcome) and returns the records whose features best match the buffer.
- **Motor selector:** chooses an action (wave the cart through; send it to the scale) from whatever state it is given.
- **Global alert level:** one number for the whole system, raised by loud or sudden events (a dropped crate, a shout) and falling in quiet; every module can read it.

## Worked example

**The Core's nesting claims as ledger entries**

| Claim (verbatim, section) | Edition | Type | Evidence needed | Evidence supplied | Status |
|---|---|---|---|---|---|
| "Its role is mechanistic and explanatory, and it may be situated within broader predictive, global workspace, temporospatial, identity-related, or social-simulation accounts." (Core 5.4) | Core | nesting (TFL inside a host), as a possibility | each host's specification; an interface map | families named, not described; no host specification supplied | *asserted, interface unspecified* |
| "TFL is therefore best understood as a constrained, falsifiable component within a broader cognitive framework." (Core 6.1) | Core | nesting (TFL as a component) | the framework's specification; an interface map | none | *asserted, interface unspecified* |

Interface requirements the Core imposes on any host: Input(t) through a feature mapping and Minfo(t) through a retrieval function (Core 4.6); output only through a readout (no output variable is declared); nothing into integration except the three arguments (K5, K7); E(t) only for persistence (K3); goals, agency and selfhood outside (Core 5.4).

**The Pellmarsh interface map — TFL side**

| TFL variable or parameter | Pellmarsh construct | How it enters |
|---|---|---|
| Input(t) | report buffer | input, through a feature mapping |
| Minfo(t) | long-term store | input, through a retrieval function; the prior constrains it under ambiguity (K4) |
| Sim(t) | none | formed within the loop |
| E(t) | not fixed: goal-register outcome values, the alert level, or neither | the Core does not say what sets E(t); the map records its choice |
| F(t) | none | passed to the motor selector by a readout (observational) |
| belief prior | a summary of the store's outcome frequencies, updated only between episodes | parameter setting (cross-cycle) |
| weights, threshold, fading, revision, degree of the belief-based constraint | host settings | parameter settings |

**Host side**

| Host construct | Enters TFL as | Note |
|---|---|---|
| report buffer | input | through Input(t) only |
| long-term store | input through Minfo(t); the prior's value between episodes | never within a cycle (K4) |
| goal register | goals: not at all; outcome values: possibly as stake values setting E(t) | goals stay outside (Core 5.4); values setting E(t) keep the content-tie premise, but the Core does not make that choice |
| motor selector | not at all | it receives the readout |
| global alert level | not at all, or as E(t) | setting E(t) costs the content-tie premise (the Neskeld case); entering integration breaks K3, K5 and K7 |

Closure check: integration receives only Input(t), Minfo(t) and Sim(t); E(t) is used only for persistence; the prior changes only between episodes; goals stay outside. Passed, with two interface choices left open by the Core.

**Not a nesting analysis:** 'TFL is a global workspace theory because Core 5.4 mentions global workspace accounts.' It turns a possibility ("may be situated within") into an identity, and it could be checked only by describing a host family from outside the manuscripts.

## Practice — tension 3: reversed nesting directions

**Table 2 — the two limit lists**

| | Core 5.4 | Exploratory 5.0 |
|---|---|---|
| Levels not specified | "exact neural circuits, anatomical substrates, neurotransmitter systems, laminar pathways, or oscillatory signatures" | "exact neural circuits, anatomical substrates, neurotransmitter systems, or oscillatory signatures" |
| Not explained on its own | "large-scale network transitions, long-term memory consolidation, identity formation, narrative construction, developmental trajectories, collective cognition, or the full richness of emotional experience" | "long-term memory consolidation, developmental trajectories, or the full richness of emotional experience" |
| Consciousness | "It does not explain what consciousness is, why awareness exists, or how subjectivity arises" | "It does not explain why awareness exists or how subjectivity arises" |
| Nesting | "it may be situated within broader predictive, global workspace, temporospatial, identity-related, or social-simulation accounts" | no host named; TFL is an account "of how that integration expresses itself across timescales, individuals, and states" |

**Nesting-direction frame**

| Edition | Direction | Sentences (with sections) | What is inside what |
|---|---|---|---|
| Core | | | |
| Exploratory | | | |

Write an edition-indexed positioning statement (about 120 words). Begin each sentence with its edition, and end with how precedence applies.

## On your own — tension 4: at which level does each edition place TFL?

**Table 3 — the sentences**
- S-a (Exploratory 2.1): "The hippocampus does not store static records; it reconstructs."
- S-b (Exploratory 2.1): "Within TFL, this reconstructive capacity is what supplies Minfo(t) — the contextually relevant memory content that grounds a given cycle's simulation in something more than raw sensory input."
- S-c (Exploratory 2.1): "Compressed, accelerated reactivation of prior sequences during quiet wakefulness and rest is the substrate through which simulations gain their specific, situationally appropriate content rather than remaining generic anticipations."
- S-d (Exploratory 2.2): "TFL locates this synthesis function at the point where distributed cortical and subcortical signals converge into a single integrated state, denoted F(t)."
- Against: Exploratory 5.0, "By itself, it does not specify exact neural circuits, anatomical substrates, neurotransmitter systems, or oscillatory signatures"; Core 5.4 (Table 2).

(a) Classify S-a to S-d as illustrative or committal. For each, give the reading that would make it illustrative and the cost of that reading.

| Sentence | Illustrative or committal | Reading that makes it illustrative | Cost of that reading |
|---|---|---|---|
| S-a | | | |
| S-b | | | |
| S-c | | | |
| S-d | | | |

(b) Are the Exploratory's sentences consistent with its own 5.0? Give two readings of 5.0's list and a verdict under Card 7.

(c) Write the edition-indexed level statement.

## Interface-map template (for Homework 11 and the project)

**TFL side**

| TFL variable or parameter | Host construct | How it enters (input, parameter setting, or not at all) | Permission or sheet statement |
|---|---|---|---|
| Input(t) | | | |
| Minfo(t) | | | |
| Sim(t) | | | |
| E(t) | | | |
| F(t) and the readout | | | |
| belief prior | | | |
| weights, threshold, fading, revision, degree of the belief-based constraint | | | |

**Host side**

| Host construct | Enters TFL as | Note (closure, content-tie, Core 5.4) |
|---|---|---|
| | | |
| | | |
| | | |

**Closure check**
- ☐ Nothing enters integration except through Input(t), Minfo(t) or Sim(t) (K5, K7).
- ☐ E(t) has no role beyond persistence (K3).
- ☐ The belief prior changes only across cycles, never as a stage within one (K1, K4).
- ☐ Goals, agency and selfhood stay outside TFL (Core 5.4).

## Exit ticket

1. In a variant Pellmarsh map, the global alert level sets E(t). Which premise from Seminar 10 fails, and which discrimination is lost?
2. Exploratory 5.0's list of what TFL does not explain on its own omits two items that Core 5.4 lists and that Exploratory 4.3 and 4.6 claim. Name them.
3. In the Pellmarsh map, is the motor selector part of TFL? Give the reason, with a section.

## Critique round

Present your tension 4 product. Answer the card a critic reads you, and name your defence move. The round is not scored.

**Challenge cards**
1. 'An interface map is impossible without the host's full theory.'
2. 'The anatomical sentences are just illustrations.'
3. 'Your Pellmarsh map lets the goal register set E(t), but Core 5.4 keeps goals outside TFL.'

**For critics — target answers (read only after the author has replied)**
1. Concede and narrow: for a named-only host the entry records the requirements, not a map; for a specified host (Pellmarsh) the map can be written completely.
2. Cite evidence: "TFL locates" and "is the substrate through which" are the framework's own committal words; the illustrative reading has a recorded cost, and tension 4 narrows but stays.
3. Hold the position with a reason, or concede and narrow: goals stay outside; only the register's outcome values touch E(t), as stake values, and the map records that as an interface choice the Core does not make.

## Cards

> **Card 11 — Interface map (Convention 15, Seminar 11).** For each TFL variable and parameter, give the host construct it corresponds to. For each host construct that touches the loop, say whether it enters as input, as a parameter setting, or not at all. Closure check: no host construct enters integration except through Input(t), Minfo(t) or Sim(t); nothing gives E(t) a role beyond persistence; nothing turns the belief prior into a stage within a cycle. The goals, agency and selfhood named in Core 5.4 stay outside TFL.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 9 — Positioning claims, evidence and the ledger (Convention 13, Seminar 9).** Types: problem claim (the question an account answers); novelty claim (what existing accounts lack, or what is distinctive); distinctness claim (what the account can be told apart from); nesting claim (what it sits inside, or contains); unification claim (which phenomena follow from one architecture). Evidence each needs: a problem claim needs the text (checkable here). A novelty claim needs a review of named accounts (not supplied, so 'asserted, unchecked'), plus, for a distinctive feature, a specification check. A distinctness claim needs a discriminating consequence under stated renderings and a stated rival specification (checkable formally). A nesting claim needs an interface map and the host's specification (hosts not supplied, so state the interface requirements). A unification claim needs derivation audits with bridge premises (checkable formally). Ledger columns: claim (verbatim, with section) · edition · type · evidence needed · evidence the manuscripts supply · status. Works the manuscripts cite were not supplied; never cite them as checked.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 7 — Consistency and precedence (Convention 11, Seminar 7).** Two passages are consistent when some reading, or some admissible rendering, satisfies both. Record the consistency witness and its reading cost (the plain sense it strains). They are inconsistent when every reading that satisfies one violates the plain sense of the other. Precedence (classroom convention): when two passages of one edition conflict, prose that defines or restricts a variable's role governs a table offered as a restatement or an illustration; for any claim made as TFL's, the Core governs the Exploratory Edition. Precedence never decides what the Exploratory Edition itself claims, and the conflict is still recorded as a finding.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 3 — Core Constraint Sheet (Convention 5, Seminar 3), the statements the closure check uses.**
> - K1 Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
> - K3 Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
> - K4 Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
> - K5 Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
> - K7 Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
> - K9 Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Its last item is a research-rendering condition (Convention 8).
> - Beside it, the permitted list the interface map draws on (Core 4.6): "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."
>
> K2, K6 and K8 are on your Seminar 10 printout. A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register.
> *Classroom convention: the manuscripts give no such rule.*

> **Defence moves (Convention 21).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.
> *Classroom convention: the manuscripts give no such rule.*
