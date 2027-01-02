# Seminar 12 Printout — Do the Applications Follow?
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **3 hours**

Name: ______  Date: ______

## Opening problem

Preparation question: for Exploratory 4.6, list every quantity the paragraph uses and mark whether Exploratory 3.1 declares it. Use Card 2's classes: declared variable, parameter, derived quantity, observational term, undeclared quantity.

## Key idea

A **derivation audit** records a 'follows from' claim: the claim (verbatim, with section), the declared premises used, each **bridge premise** needed (a premise outside the declared specification, with whether the edition states it elsewhere and whether it adds an undeclared quantity), and the verdict. The verdict is *follows from declared premises*, *follows given the stated bridge premises*, or *does not follow (a redescription)*. A **redescription** restates a phenomenon in loop vocabulary without deriving it. Give one verdict per clause, not per sentence. Give the status for each edition.

## Today's material: the Ferrars lecture notes

*Invented for this course: a lecture handout by Dr Leontine Ferrars.*

> **One loop, many phenomena.** The Exploratory Abstract says it plainly: "From that single architecture, the full range of phenomena described in this edition follows directly." I take three applications and show that each is a direct consequence of the loop.
>
> **(1) Social synchronization (Exploratory 4.6).** People are inputs to one another. Put several loops in one ambiguous situation and each feeds the others, so their expectations and moods must converge. The edition's prediction is "measurable convergence of expectation or affect within groups exposed to a shared ambiguous situation, beyond what independent, uncoupled loops would produce." It is a direct consequence; nothing is added to the loop.
>
> **(2) Altered states (Exploratory 4.7).** In dreaming or absorption the senses go quiet, so the simulation dominates F(t). That is simply what integration does when one of its three arguments is weak, and the phenomenology of these states follows.
>
> **(3) Identity (Exploratory 4.3).** A self-referential simulation that keeps being confirmed keeps recurring. Recurring self-referential content is what identity is; so identity follows from persistence and reentry.
>
> **Summary.** Every application in Section 4 is a theorem of the Abstract's architecture: "The mechanism is built from five variables, one integration function, one persistence rule, and one structural prior." Readers who ask for extra premises have not understood the loop.

## Worked example — Exploratory 4.6

Claim: "This predicts measurable convergence of expectation or affect within groups exposed to a shared ambiguous situation, beyond what independent, uncoupled loops would produce." (Exploratory 4.6)

Declared premises used: D1, others' behaviour can be input (Input(t) is "Sensory information available at the current moment", Exploratory 3.1; "Humans continuously function as environmental input for one another.", Exploratory 4.6); D2, persistence depends on E(t) (3.1); D3, the belief prior constrains retrieval and simulation under ambiguity (3.1, 2.5).

| Bridge | Stated elsewhere in the Exploratory? | Adds an undeclared quantity? |
|---|---|---|
| B1 each agent's behaviour comes from a readout of its state | no rule (3.1 declares no output variable) | an output link; 4.6's "attention" is undeclared |
| B2 another agent's behaviour enters Input(t) through a stated mapping | no | no (a feature mapping) |
| B3 for convergence of affect, E(t) responds to input | only partly (4.5, for unresolved loops) | no |
| B4 the agents hold "affectively similar unresolved simulations" | stated in 4.6 as a condition, not derived | no |
| B5 a comparison model of uncoupled loops in the same situation | no | no |

**Table 2 — the two-agent check (rendering conventions).** Weights 0.5/0.3/0.2; neutral prior (Minfo 0.5); P's simulation 0.8, Q's 0.2, both persisting (revision rule m ≥ 0.5 not met); shared input 0.5. Coupling (B1, B2): each agent calls X if F > 0.5; next cycle, each agent's input is the mean of the shared input and the other's call, coded 0.7 for X and 0.3 for not-X.

| | P | Q | Difference |
|---|---|---|---|
| Simulations | 0.8 | 0.2 | 0.6 |
| Uncoupled, every cycle: F | 0.25 + 0.15 + 0.16 = 0.56 | 0.25 + 0.15 + 0.04 = 0.44 | 0.12 |
| Coupled, cycle 2: input | (0.5 + 0.3) ÷ 2 = 0.4 | (0.5 + 0.7) ÷ 2 = 0.6 | |
| Coupled, cycle 2: F | 0.20 + 0.15 + 0.16 = 0.51 | 0.30 + 0.15 + 0.04 = 0.49 | 0.02 |

Given B1 and B2, coupled agents converge beyond uncoupled ones (0.02 against 0.12). Without B5's comparison, the drop from 0.6 to 0.12, which needs no coupling, could be mistaken for coupling.

Verdict: follows given B1–B5; "attention" is a closure cost against Exploratory 3.6; B3, if affect tracks ambiguity, threatens the separability premise (Seminar 10). Core: excluded (Core 5.4, "collective cognition").

**Not a derivation:** Exploratory 6.0, "social influence is cross-system simulation coupling". It renames the phenomenon and states no premise from which it follows: *does not follow (a redescription)*.

## Practice — Exploratory 4.7

Claim, in two parts: "When this contradiction-checking input is reduced or absent — in dreaming, deep absorption, imagination, and other altered states — simulation content increasingly dominates the integrated state with comparatively little correction." and "The distinctive phenomenology of these states is a direct consequence of this shift in loop dominance, not evidence of a separate cognitive architecture." (Exploratory 4.7)

Premises to look for: Exploratory 2.2 ("it assigns relative weight to Input(t), Minfo(t), and Sim(t)"); Exploratory 3.6 ("The balance between these variables shifts across conditions — most notably, the availability of contradiction-checking sensory input varies between ordinary waking perception and states such as dreaming or absorption — and these shifts account for the differing character of experience across states.").

**Table 3 — the weight-shift check (rendering conventions).** Simulation 0.9; Minfo 0.5; contradicting input 0.2 (m = 0.7).

| Weights (Input/Minfo/Sim) | F | Call |
|---|---|---|
| ordinary 0.5/0.3/0.2 | | |
| reduced input 0.1/0.3/0.6 | | |

| Part | Declared premises | Bridges (stated elsewhere? adds a quantity?) | Verdict |
|---|---|---|---|
| Simulation dominates F(t) | | | |
| 'with comparatively little correction' | | | |
| Phenomenology as 'a direct consequence' | | | |

Core status (one line each for the structural part and the phenomenology part): ______________________________________________

## On your own — Exploratory 4.3

"Identity is the convergence of recursively reinforced self-referential simulation." The paragraph continues: a self-referential simulation that "is repeatedly closed by behavior or feedback that confirms rather than contradicts it" comes to recur far more reliably; "Behavior aligns to the role, the environment responds to the behavior, and that response closes the loop in the role's favor, further stabilizing it."; "Over time, transient self-referential simulations become durable components of self-concept." (Exploratory 4.3)

Write the full derivation audit, with a verdict for each part of the claim and the status for each edition.

| Claim (verbatim, section) | Declared premises used | Bridge premise | Stated elsewhere in the Exploratory? | Adds an undeclared quantity? | Verdict |
|---|---|---|---|---|---|
| | | | | | |
| | | | | | |
| | | | | | |

## Exit ticket

1. A study guide says: 'Because F(t) is carried forward as a prior, the loop explains how memories are consolidated over years.' Give the verdict and the reason, with sections.
2. Which two bridge premises appear in both the 4.6 audit and the 4.3 audit?
3. In the 4.7 check, which numbers made the simulation dominate, and are they manuscript values?

## Critique round

Present your 4.3 audit. Answer the card a critic reads you, and name your defence move. The round is not scored.

**Challenge cards**
1. 'A bridge premise stated elsewhere in the Exploratory is not a bridge.'
2. 'Redescription is a kind of explanation.'
3. 'Your 4.3 audit uses a coding label for self-reference; Core 4.6 permits coding labels, so nothing is bridged.'

**For critics — target answers (read only after the author has replied)**
1. Concede and narrow: for the Exploratory's own status a premise it states elsewhere counts as declared; for the Core it remains a bridge, and it may carry a closure cost.
2. Hold the position with a reason: a redescription names a hypothesis but states no premise from which the phenomenon must follow; the verdict records that.
3. Cite evidence: the permission means the label adds no undeclared quantity; it does not supply the premise that labelled content is confirmed and supported more often, so the bridge stays and the verdict is 'follows given bridges'.

## Cards

> **Card 12 — Derivation audit (Convention 16, Seminar 12).** Record: the claim (verbatim, with section); the declared premises used (the Constraint Sheet, or the edition's own mechanism sections); each bridge premise needed, with whether the edition states it elsewhere and whether it adds an undeclared quantity; and the verdict: follows from declared premises / follows given the stated bridge premises / does not follow (a redescription).
> *Classroom convention: the manuscripts give no such rule.*

> **Card 2 — Closure classes (Convention 3, Seminar 2).** Classify every quantity a passage uses as: declared variable (Input(t), Minfo(t), Sim(t), E(t), F(t), the belief prior); parameter (a dimension named in Core 2.5); derived quantity (give the rule that defines it from declared variables); observational term (something measured or done, whose link to the variables is left to observational renderings, Core 4.4, 4.6); or undeclared quantity (none of these: a finding under Core 3.4 and Exploratory 3.6).
> *Classroom convention: the manuscripts give no such rule.*

> **Card 9 — Positioning claims, evidence and the ledger (Convention 13, Seminar 9), the unification line.** A unification claim (which phenomena follow from one architecture) needs derivation audits with bridge premises (checkable formally). The full card is on your Seminar 9 printout.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 3 — Core Constraint Sheet (Convention 5, Seminar 3), the statements today's Core status lines use.**
> - K3 Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
> - K5 Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
> - K6 Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
> - K9 Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives."
>
> The full sheet (K1–K9) is on your Seminar 10 printout.
> *Classroom convention: the manuscripts give no such rule.*

> **Defence moves (Convention 21).** Concede and narrow the claim; cite evidence (here: a location, a witness or a derivation); change the analysis (reclassify an entry, replace a witness, re-file a critique); hold the position with a reason. Changing a hypothesis, Δ, outcome or decision rule after a challenge so that the claim can no longer fail is post-hoc rescue, not a defence move.
> *Classroom convention: the manuscripts give no such rule.*
