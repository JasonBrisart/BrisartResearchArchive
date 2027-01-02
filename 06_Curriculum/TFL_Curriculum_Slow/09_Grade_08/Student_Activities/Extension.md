# Extension
**Grade 8** · Contradiction and Limits · **All four quarters** · **One deeper task per quarter**

One task per quarter for students who are secure on that quarter, for example those who lost no points on the quiz items for its later lessons, or whom a key's "Use of results" sends here. Each task asks for more reasoning on ideas already taught, not more of the same exercise, and uses no words or tools from Grade 9. Each takes about 40 minutes and ends in a short written argument. It is not scored; the teacher reads it for reasoning, and a strong answer can go in the portfolio. Teacher notes follow each task.

## Quarter 1 — Why the sampling rule works

**Task.** Sampling rule (i) says that a log taken every k windows, from a window no later than window k, always catches a gap of k or more windows (classroom convention, not a manuscript value).

1. Explain why this must be true for every record, not just the ones we have tried. Write your explanation so that it works for any k.
2. Take k = 4. Build a 20-window record of one simulation A with a single gap of 3 windows, placed so that the log catches the gap from some starting windows (1, 2, 3 or 4) and misses it from another. List which starting windows catch it.
3. Explain why no log with interval 4 can be *sure* to catch a gap of 3 windows, whatever the record.
4. Why must the first sample come no later than window k? Build a short record that shows what goes wrong if it comes later.

**Teacher notes.**
1. Samples fall at windows s, s + k, s + 2k, …, so between two neighbouring samples there are exactly k − 1 windows nobody looks at, and before the first sample there are s − 1, which is at most k − 1 when s is no later than k. A gap of k or more windows is a block of at least k windows in a row, so it cannot fit into any of these unlooked-at stretches: at least one of its windows is a sample, and that sample shows no A. Strong answers add that "caught" means a sample falls inside the gap; whether the log can show it as a gap between two A samples is rules (iii) and (iv).
2. For example, A in every window except 6, 7 and 8. From window 1 the samples are 1, 5, 9, 13, 17: the gap lies wholly between 5 and 9 and is missed. From window 2 the sample at 6 catches it; from 3, the sample at 7; from 4, the sample at 8.
3. Whatever the record, some starting window puts a sample immediately before a 3-window gap and the next sample immediately after it, with the 3 gap windows in between. A rule that is *sure* must hold for every starting window and every record.
4. If s is later than k, the first s − 1 windows, at least k of them, are never looked at. With k = 4 and s = 6: A in window 1, a gap in windows 2–5 (4 windows), A from window 6. The gap has 4 windows but no sample falls in it.

## Quarter 2 — The Exploratory Edition's conditions and the rule card

**Task.** The regime rule card (classroom convention, not a manuscript value) turns Core 3.1's three regimes into steps. The Exploratory Edition gives its own lists, which the Core does not. The Exploratory Edition says that "a loop persists into further cycles when affective intensity remains elevated, when the active simulation remains unresolved or is re-triggered by context, and when reactivated memory continues to reinforce a congruent simulation" (Exploratory 3.4). It says that "a loop closes when the simulation is behaviorally enacted, when it is externally confirmed through matched sensory input or an affectively recognized equivalent event, when affective intensity decays below the level needed to sustain it, or when cognitive reinterpretation dissolves the simulation's original force" (Exploratory 3.4). Core 3.1 says the regimes "are defined by changes across windows in simulation recurrence, affective intensity, and the degree of alignment or mismatch between simulation and incoming input".

1. Take the seven conditions in the two Exploratory lists one by one. For each, say whether the rule card uses it, and in which column or step, or ignores it.
2. Record X (invented): Sim(t) A in all six windows; Match unclear, contradicts, unclear, contradicts, agrees, agrees; E(t) 5 6 6 7 7 7. Classify it with the card.
3. Write one extra card step that uses a condition the card ignores. Apply your new card to record X. Does the label change? Is your new label one of Core 3.1's three regimes?
4. Which edition is the authority for the regimes in this course, and how must any use of Exploratory 3.4 be worded?

**Teacher notes.**
1. Elevated affective intensity: used only as a change, the rise in E(t) in R5(a), not as a level. Unresolved: used, as a later window marked contradicts in R5(b), Core 3.1's "escalation under unresolved contradiction". Re-triggered by context: ignored (the record has no column for cues; cue overlap is Lesson 5's idea, not the card's). Reactivated memory reinforcing a congruent simulation: ignored (no Minfo(t) column). Behaviourally enacted: ignored. Externally confirmed through matched sensory input: ignored; the card never reads an "agrees" mark, although Core 3.1 names "alignment" as well as mismatch. Affective decay: only indirectly (a fall in E(t) gives a negative rise, which rules out escalation). Cognitive reinterpretation: ignored (a revision may show as A′, but the card never counts A′). Accept reasoned alternatives.
2. First contradiction window 2; 4 windows follow; after-count 4; rise 7 − 6 = 1; a later contradiction in window 4; sustained recurrence.
3. For example, R6: "if the last two windows are marked agrees, write 'closed by confirmation'". Record X's label changes, and "closed by confirmation" is not one of Core 3.1's regimes: the new card describes a different set of records. Strong answers say the new step is a classroom convention built from one edition's claim, and that changing the card changes the labels, not the record.
4. The Core. Each Exploratory sentence is reported as "the Exploratory Edition says", never as TFL's or the Core's.

## Quarter 3 — Too short, by whose count?

**Task.** The rule card calls a record too short to classify when fewer than 4 windows follow the first contradiction (R1, classroom convention, not a manuscript value). Lettice Kestle keeps the invented Fenby chain ferry. Her A: ‘the chain will jam before the last crossing’. Five invented records:

| Record | Sim(t) | Match | E(t) |
|---|---|---|---|
| K1 | A A A A | contradicts, unclear, unclear, unclear | 5 5 6 6 |
| K2 | A A A A A | unclear, contradicts, unclear, contradicts, unclear | 4 5 6 6 7 |
| K3 | A A — A — A | unclear, contradicts, —, unclear, —, unclear | 5 6 4 5 4 5 |
| K4 | A A — — — — — | contradicts, unclear, —, —, —, —, — | 6 6 4 3 3 2 2 |
| K5 | A A A A A A | unclear, contradicts, unclear, unclear, contradicts, unclear | 5 5 6 6 7 7 |

1. Classify each record with the card as printed (a minimum of 4 windows after the first contradiction).
2. Classify them again with a minimum of 3, and then of 5. Which labels change, and why does K4 never change?
3. Choose the minimum you would use for a class that must agree on labels. Argue for it from these records, and name the method assumption your choice makes about how many windows a change "across windows" (Core 3.1) needs.
4. Could any minimum show that Core 3.1's regimes are right or wrong for these records? Why not?

**Teacher notes.**

| Record | Minimum 3 | Minimum 4 (the card) | Minimum 5 |
|---|---|---|---|
| K1 | sustained recurrence (after-count 3, rise 1, no later contradiction) | too short (3 windows after window 1) | too short |
| K2 | escalation (after-count 3, rise 7 − 5 = 2, later contradiction in window 4) | too short (3 windows after window 2) | too short |
| K3 | unclassified (after-count 2) | unclassified | too short (4 windows after window 2) |
| K4 | rapid resolution (after-count 1) | rapid resolution | rapid resolution |
| K5 | escalation (after-count 4, rise 7 − 5 = 2, later contradiction in window 5) | escalation | too short (4 windows after window 2) |

2. Lowering the minimum labels K1 and K2; raising it removes the labels of K3 and K5. K4 has 6 windows after its first contradiction, more than any of the minimums, so it is long enough under all three, and its after-count of 1 is already fixed.
3. Any choice is acceptable if it is argued from the records. A strong answer sees the trade: a smaller minimum labels more records but lets 3 windows decide a regime (K2 becomes escalation on a rise reached only in its last window); a larger one labels fewer. The method assumption: that the chosen number of windows is enough to show a change "across windows".
4. No. The records are invented, and the minimum is a classroom convention: Core 3.1 names the regimes and what defines them but gives no numbers, so a different minimum changes how we read the records, not the records or the Core.

## Quarter 4 — Requirements and conditions in Core 3.4

**Task.** Core 3.4 says: "These boundary conditions rest on four structural requirements, restated here for direct reference". Its table names four requirements: Temporal cycle, "Processing unfolds in repeatable bounded cycles."; Simulation coding, "Active content must remain distinguishable at the conceptual level."; Affective persistence, "Intensity influences whether a simulation continues."; Contradiction handling, "Mismatch can trigger revision or release of the active simulation." It then says: "The framework remains coherent only if its defining conditions are preserved: bounded cycles, distinguishable simulation content, affective persistence, belief-constrained interpretation under ambiguity, and the possibility of contradiction-driven revision or release." The section opens: "TFL applies only where predictive content remains distinguishable, affective intensity can plausibly govern persistence, and contradiction can meaningfully alter the course of the loop."

1. Draw lines from each of the four requirements to the defining condition or conditions it supports.
2. Which defining condition has no requirement of its own in the table? Which of the three conditions in the opening sentence does the Temporal cycle row support?
3. Find where else the Core states the condition from question 2, quoting with the section.
4. Write a short paragraph on what the table does and does not do. Say exactly what each passage lists. Do not call the table wrong or complete; describe it.

**Teacher notes.**
1. Temporal cycle → bounded cycles. Simulation coding → distinguishable simulation content. Affective persistence → affective persistence. Contradiction handling → the possibility of contradiction-driven revision or release.
2. Belief-constrained interpretation under ambiguity has no row. The Temporal cycle row supports none of the opening sentence's three conditions directly; the table says the boundary conditions "rest on" the four requirements, and the cycles are what every window-by-window comparison needs.
3. For example: belief-conditioned retrieval "constrains simulation content under ambiguity" (Core 1.0, the second commitment); belief "constrains memory retrieval and simulation generation under ambiguity" (Core 2.4); the Core 4.2 bullets. Each quotation needs its section.
4. A strong paragraph says that the table restates what the opening sentence's conditions rest on; that the defining-conditions sentence lists five conditions, four of which have a row; that the belief condition is stated in the Core elsewhere (question 3) but not in this table; and that, from the text alone, we cannot say why. It does not turn the difference into a claim that the Core is mistaken.
