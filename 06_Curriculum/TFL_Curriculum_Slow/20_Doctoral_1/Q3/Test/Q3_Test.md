# Quarter 3 Test — The Fulstow Positioning Memo
**Doctoral Year 1** · Specification Audit · **Quarter 3** · **120 minutes** · **30 points**

Name: ______  Date: ______

Answer all six items; the memo and both attachments are invented for this course (not summaries of any published theory), every card you need is printed at the end, and you may use clean copies of both editions.

## The Fulstow positioning memo

*The opening of a project plan circulated by a modelling group. Sentence letters are added for reference.*

> This memo sets out where our project stands before we design any study.
>
> [A] Our project starts from the Core Edition's account of how simulations close. The Core states that "Direct participation and observational confirmation are therefore alternative pathways to the same closure." We therefore treat watching an equivalent event as one of the ways a simulation ends, as the Core intends.
>
> [B] As the literature has shown, no previous account links affect to persistence.
>
> [C] TFL's contribution is put most sharply in Core 6.1: "Its defining feature is not the presence of prediction, memory, or affect individually, but the recursive persistence of content-identifiable simulations across temporally structured integration windows."
>
> [D] To show that TFL is needed, we compare it with the Hockering replay-count sketch (Attachment 1), which we expect TFL to outperform on every design.
>
> [E] To fix the loop's inputs and outputs, we place TFL inside the Keswold host architecture (Attachment 2).
>
> [F] TFL is implemented where cortical and subcortical signals converge, and it explains how groups come to share moods.
>
> [G] Our central prediction is the Exploratory Edition's: "This predicts that vicarious exposure to an equivalent event measurably reduces recurrence of a matched simulation, in a manner distinguishable from mere forgetting or distraction." It follows directly from the loop.
>
> [H] Finally, the loop is what makes experience feel continuous, so TFL explains awareness.

## Attachment 1 — the Hockering background and the Hockering sketch

**The Hockering background** (a TFL rendering of a weather-station keeper's call; X = 'the wind veers before the next reading'; every number is a rendering convention):

| Rule | Hockering background |
|---|---|
| Integration | F(t) = 0.4·Input(t) + 0.35·Minfo(t) + 0.25·Sim(t) |
| Formation | The cue sets up the simulation being tested. A cycle that starts with no active simulation builds one: the mean of Input(t) and 0.65 (to one decimal) when a(t) is 0.6 or more, otherwise Input(t) itself (to one decimal) |
| How E(t) is set | E(t) equals the points staked on whichever outcome the active simulation expects |
| Persistence | an active simulation with E(t) of 5 or more is still active, unchanged, at cycle t + 1; below 5 it is released |
| Fading | no separate fading rule |
| Revision | a mismatch m(t) of 0.5 or more replaces the simulation's content with Input(t) |
| Store and reentry | a released simulation is kept with its last E(t); it becomes active again at a later cycle when the cue overlap with that cycle's input is at least 0.6 and its stored E is at least 5 |
| Belief prior | 0.65, leaning to X; it operates only on cycles with a(t) of 0.6 or more, where Minfo(t) is 0.65 instead of the record value 0.5 and the formation rule above uses it |
| Readout | the call is X above 0.5, not-X below 0.5, and none at exactly 0.5 |

**The Hockering sketch** = the background with two rules replaced. (1) Persistence and reentry: every stored content has a replay count. Each quiet cycle (a cycle with no task input) adds 1 to every stored content's count. A content recurs once its replay count is at least 4, and from then on at every cycle. There is no affect variable. (2) Contradiction does not reduce replay: contradicting input neither revises nor ends a recurring content, and it does not lower the count.

## Attachment 2 — the Keswold host architecture

The control system of a warehouse robot.
- **Sensory map:** refreshed once per cycle with the features around the robot (shelf edges, a pallet's lean, the sound of a lift), each on a 0–1 scale.
- **Memory archive:** stores past episodes with their features and outcomes; when queried, it returns the episodes that match the robot's current mood.
- **Mood field:** one number for the whole robot, raised by successes and by loud noises, lowered by failures and by quiet.
- **Goal list:** the robot's current goals and their priorities.
- **Action chooser:** picks an action from whatever state it is given.

---

**1.** Memo sentences [A] and [B]. (a) Sentence [A] attributes a sentence to the Core. Give the edition and section it actually comes from, and say what the Core itself says about how an active simulation ends, with sections. (b) Rewrite sentence [B] as a positioning-ledger entry (all six columns), say how it differs from Core 1.0's own gap claim, and state what a reviewer would have to collect, the criterion they would apply, and what would count against the claim. *(5 points)*

**2.** Sentence [C] quotes Core 6.1. Write the ledger entry for the quoted sentence: give its type, then the evidence and the status for each part of the claim it makes. *(4 points)*

**3.** Attachment 1. (a) Is the Hockering sketch an admissible TFL rendering? (b) Is it nested, adjacent or disjoint relative to TFL? Count the changes. (c) State a consequence that separates TFL from the sketch, say which premise (if any) it depends on, and describe a design that would show it, using the Hockering background as the TFL comparison. (d) The modelling group also plans a stakes manipulation. What would a stakes-based discrimination need that your answer to (c) does not? *(6 points)*

**4.** Attachment 2 and sentence [F]. (a) Write the interface map for Input(t), Minfo(t) and the readout. (b) The archive returns the episodes that match the current mood. Give one closure consequence of this for nesting TFL in Keswold. (c) Write the edition-indexed level and scope statement that corrects sentence [F]. *(6 points)*

**5.** Sentence [G] says the Exploratory Edition's prediction 'follows directly from the loop'. Write the derivation audit of the quoted prediction (Card 12), give the verdict, and give the prediction's status in the Core. *(6 points)*

**6.** Correct sentence [H], with sections, and state the edition-indexed position on what TFL explains here. *(3 points)*

---

**Printed cards**

> **Card 9 — Positioning claims, evidence and the ledger (Convention 13).** Types: problem claim (the question an account answers); novelty claim (what existing accounts lack, or what is distinctive); distinctness claim (what the account can be told apart from); nesting claim (what it sits inside, or contains); unification claim (which phenomena follow from one architecture). Evidence each needs: a problem claim needs the text (checkable here). A novelty claim needs a review of named accounts (not supplied, so 'asserted, unchecked'), plus, for a distinctive feature, a specification check. A distinctness claim needs a discriminating consequence under stated renderings and a stated rival specification (checkable formally). A nesting claim needs an interface map and the host's specification (hosts not supplied, so state the interface requirements). A unification claim needs derivation audits with bridge premises (checkable formally). Ledger columns: claim (verbatim, with section) · edition · type · evidence needed · evidence the manuscripts supply · status. Works the manuscripts cite were not supplied; never cite them as checked.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 10 — Positioning relations (Convention 14).** A rival specification is a TFL background rendering with its persistence or recurrence driver replaced as Exploratory 3.7 describes the family. Nested: the rival is itself an admissible TFL rendering. Adjacent: it is obtained from an admissible rendering by exactly one change the Constraint Sheet forbids. Disjoint: neither. A discriminating consequence holds in every admissible TFL rendering of a stated class and fails in the rival for a stated design. Name the premise that defines the class (e.g., the separability premise or the content-tie premise), or say that none is needed.
> *Counting note (part of Convention 14).* Count one change for each element the rival removes, reverses or adds against the Constraint Sheet: one of Core 3.4's five defining conditions removed or reversed, or any other sheet violation. Statements broken by the same change count once.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 11 — Interface map (Convention 15).** For each TFL variable and parameter, give the host construct it corresponds to. For each host construct that touches the loop, say whether it enters as input, as a parameter setting, or not at all. Closure check: no host construct enters integration except through Input(t), Minfo(t) or Sim(t); nothing gives E(t) a role beyond persistence; nothing turns the belief prior into a stage within a cycle. The goals, agency and selfhood named in Core 5.4 stay outside TFL.
> *Classroom convention: the manuscripts give no such rule.*

> **Card 12 — Derivation audit (Convention 16).** Record: the claim (verbatim, with section); the declared premises used (the Constraint Sheet, or the edition's own mechanism sections); each bridge premise needed, with whether the edition states it elsewhere and whether it adds an undeclared quantity; and the verdict: follows from declared premises / follows given the stated bridge premises / does not follow (a redescription).
> *Classroom convention: the manuscripts give no such rule.*

> **Card 7 — Consistency and precedence (Convention 11, extract).** Precedence: when two passages of one edition conflict, prose that defines or restricts a variable's role governs a table offered as a restatement or an illustration; for any claim made as TFL's, the Core governs the Exploratory Edition. Precedence never decides what the Exploratory Edition itself claims, and the conflict is still recorded as a finding.
> *Classroom convention: the manuscripts give no such rule.*

> **RR2 (reading register, Convention 4).** Core 3.4's "the possibility of contradiction-driven revision or release" and Core 4.6's "contradiction-driven updating or suppression" are kept when at least one of the named outcomes can occur. The both-possible reading is reported wherever it changes a verdict.
> *Classroom convention: the manuscripts give no such rule.*

> **The Core Constraint Sheet, K1–K9 (Convention 5).**
> - K1 Core 2.1 (first table, Role column): Input(t), Minfo(t), Sim(t): "Integration input"; E(t): "Persistence control only — not an integration input"; F(t): "Output of integration"; belief prior: "Cross-cycle constraint, not a momentary variable".
> - K2 Core 2.2: "At each cycle, sensory evidence is sampled, relevant memory is brought forward, affective intensity is registered, a predictive simulation is formed, and these elements are integrated into the current state. The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
> - K3 Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
> - K4 Core 2.4: "Belief is treated as an affectively stabilized structural prior that constrains memory retrieval and simulation generation under ambiguity. It does not function as an independent stage within each cycle, but as a directional constraint on what retrieved content is reinstated and which simulations are preferentially sustained when input remains underdetermined."
> - K5 Core 2.5: "F(t) = Integration[Input(t), Minfo(t), Sim(t)]" · "Affective state is deliberately absent from this relation." · "Persistence of Sim(t) into the next cycle depends on E(t)"
> - K6 Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation."
> - K7 Core 3.4: "It does not extend beyond the declared variables of sensory input, retrieved memory content, predictive simulation, affective intensity, integrated current state, and belief-based prior constraint."
> - K8 Core 3.4 (table and last paragraph): "Strong affective support tends to keep a simulation active across cycles." · "Mismatch can trigger revision or release of the active simulation." · "As contradiction intensifies, the active simulation becomes more likely to be revised or let go." · "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release."
> - K9 Core 4.6: "Adaptations are not permitted if they eliminate fixed temporal windows, content-identifiable simulation, affective persistence, belief-constrained retrieval, contradiction-driven updating or suppression, or meaningful comparison against uncertainty-only, arousal-only, and habit-based alternatives." Core 4.6 also permits: "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings."
>
> A rendering is admissible when it satisfies every statement on the Constraint Sheet under the reading register (Convention 5). Default scales (Convention 6): Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for outcome X; ambiguity a(t) = 1 − |2·Input(t) − 1|; mismatch m(t) = |Sim(t) − Input(t)|; readout: X if F(t) > 0.5, not-X if F(t) < 0.5, no call at 0.5.
> *Classroom convention: the manuscripts give no such rule.*
