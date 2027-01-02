# Seminar 2 Homework — Vellacombe Rendering Glossary
**Doctoral Year 1** · Specification Audit · **Quarter 1** · **about 2 hours** · **10 points**

Name: ______  Date: ______

Work from clean copies of both editions. Give a reason with a section for every classification.

**The Vellacombe rendering** (invented; not a summary of any published model). A modelling group has written a rendering of TFL for a parcel-sorting call: at each cycle a sorter sees a parcel with a partly smudged label and calls whether X = 'the next parcel goes to bay 2'. The rendering's integration rule combines the input, retrieved memory and the simulation on the default 0–1 scales. Its glossary defines six further terms:

| Term | The glossary's definition |
|---|---|
| mismatch score | 'the absolute difference, at a cycle, between the simulation's value and the input's value' |
| salience bonus added to the current state | 'a bonus of 0.01 × E(t), added to the current state after integration' |
| fatigue level that raises the persistence threshold | 'the number of parcels sorted so far in the shift, divided by 50, added to the persistence threshold' |
| key press | 'the sorter's press of key 1 (bay 1) or key 2 (bay 2), recorded at the end of each cycle' |
| belief weight | 'how strongly the sorter's standing expectation that parcels go to bay 2 pulls retrieval and new simulations when the label is smudged' |
| context match | 'how far the features of the current parcel (size, tape colour, sender code) overlap with the features stored with an earlier simulation, at the moment that simulation is reactivated' |

> **Card 2 — Closure classes (Convention 3)**
> *Classroom convention: the manuscripts give no such rule.*
>
> Classify every quantity a passage uses as: declared variable (Input(t), Minfo(t), Sim(t), E(t), F(t), the belief prior); parameter (a dimension named in Core 2.5); derived quantity (give the rule that defines it from declared variables); observational term (something measured or done, whose link to the variables is left to observational renderings, Core 4.4, 4.6); or undeclared quantity (none of these: a finding under Core 3.4 and Exploratory 3.6).
>
> **Default scales** (classroom convention). Input(t), Minfo(t), Sim(t) and F(t) run from 0 to 1 as evidence or expectation for an outcome X (1 = X certain, 0 = not-X certain, 0.5 = no lean). Mismatch m(t) = \|Sim(t) − Input(t)\|. Ambiguity a(t) = 1 − \|2·Input(t) − 1\|. Recurrence count = the number of cycles in which a content label is active.

## Task 1 — Classify the six terms (6 points)

Give each term's closure class and the reason, with the section your reason rests on. One term is built from a declared variable but is used in a way the Core forbids: say so when you classify it.

## Task 2 — Two rules (2 points)

Write the rule, on the default scales, for two of the terms you classified as derived. Name the declared variables each rule is computed from.

## Task 3 — Conflicts with the Core (2 points)

Two terms put the Vellacombe rendering in conflict with the Core. For each, name the term, quote the passage it conflicts with (with section), and say whether the conflict is a closure finding or a conflict of another kind.

## Optional, not scored — your project cluster

Start the closure table for your project cluster: list the quantities its passages use, with a first class for each. Bring it to Seminar 3; it is read for format only.
