# Lesson 26 — The Strongest Other Side
**Grade 9** · The Formal System · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Can we write the best case for a proposal we would reject? |
| **By the end** | Students write a steelman for a proposal they reject, using the supporters' best sourced reasons, test it with the question ‘would a supporter sign it?’, and then state the strongest objection without weakening the case first. |
| **Source** | Core 2.1 Core Variables; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions; Core 4.6 Scope of Empirical Specification; Core 5.4 Scope and Interpretive Limits |
| **Before** | [Lesson 25 — Anatomy of a Structural Argument](Lesson_25_Anatomy_Of_A_Structural_Argument.md) |
| **After** | [Lesson 27 — Judging with Conclusions Hidden](Lesson_27_Judging_With_Conclusions_Hidden.md) |
| **Student material** | [Printout](Printouts/Lesson_26_Printout.md) · [Homework](Homework/Lesson_26_Homework.md) |
| **Materials** | Printout 26 (the two opening versions, the steelman checklist, the window-count table, the guided and independent proposal cards with their quote boxes); a timer for the partner test |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

A **steelman** is the strongest version of the opposing case, one its supporters would sign. Writing one is not agreeing. It is the only way to know that our objection beats the real case rather than a weak copy of it — and the Q4 Project and Test both ask for one.

Three checks make a steelman strong:
1. **Most defensible form.** State the proposal the way a careful supporter would — for example, labelled as a classroom convention rather than claimed as a manuscript value.
2. **Best reasons, sourced.** Use the supporters' strongest reasons, quoting the Core exactly where it helps them.
3. **The obvious objection, anticipated.** Say how a supporter would answer the first objection everyone raises.

The partner test is one question: *would a supporter sign it?* If a supporter would say ‘that's not what we think’, it is a strawman.

Today's main proposal is C6 in the course's list of conventions: **fix every window at 200 ms**. It is a *proposal under evaluation*, not a value the course uses. Tension 2 is the reason: neither edition gives a window length, and Core 2.5 says its compact form "is offered only as a notational summary of what the preceding subsections already state in full." The Core describes TFL only as "a local mechanistic framework describing short-timescale recursive integration" (Core 5.4).

What makes this a good steelman exercise is that the supporters have real textual support. Core 2.1 says TFL "operates across discrete temporal windows that may be understood as bounded cycles of updating." Core 4.6 lists "fixed temporal windows" among the features an adaptation may not eliminate, and it permits adaptations at the level of "parameter values". A fixed length also turns durations into window counts, which allows arithmetic.

The strongest objection is equally textual: no edition gives a length; Core 2.5's list of controllable dimensions does not include window length, so calling it a "parameter value" is a reading, not a statement; and any result expressed in windows depends on the chosen length.

**The misunderstanding this lesson prevents:** "A steelman is a fair summary" or "a steelman means I've changed my mind." A summary can be fair and weak; a steelman is deliberately the *best* case, written by someone who may still reject it.

## Opening Problem (7 minutes)

Project two invented paragraphs, both written ‘for’ the 200 ms proposal.

> **Version 1.** 200 ms is a nice round number, and computers measure in milliseconds, so it makes sense. Anyway, the Core probably means something like that.

> **Version 2.** The Core treats windows as real units — "discrete temporal windows that may be understood as bounded cycles of updating" (Core 2.1) — and lists "fixed temporal windows" among what adaptations must not eliminate (Core 4.6). Fixing a length, labelled as a classroom convention, makes window-count arithmetic possible and claims nothing about the manuscript.

Ask: ‘Imagine you support the proposal. Which paragraph would you want printed with your name on it? Why?’

Likely answers and what to do:
- "Version 2 — it has quotes." Push: "Quotes alone don't make it strong. What else does it do?" (It states the proposal in a defensible form: labelled, not attributed.)
- "Version 1 — it's simpler." Ask what an opponent would say to ‘the Core probably means something like that’. (That no edition gives any length — tension 2.) A supporter would not want to defend that sentence.
- "Neither, I don't support it." Good: "Exactly. Today you write the best case for it anyway."

## Mini-Lesson (11 minutes)

Script: "When we reject a proposal, the temptation is to reject the weakest version of it. That proves nothing. Today we build the strongest version first, check that a supporter would sign it, and only then answer it."

Put up the three checks and the partner test. Then the window-count arithmetic, labelled every time: *practice convention, not a manuscript value*.

| Signal duration | Windows at 200 ms (convention) | Windows at 100 ms (alternative convention) |
|---|---|---|
| 1.2 s (the Pier 3 horn) | 1200 ÷ 200 = **6** | 1200 ÷ 100 = **12** |
| 3.0 s | 3000 ÷ 200 = **15** | 3000 ÷ 100 = **30** |

### Worked example

**Steelman: ‘Fix every window at 200 ms.’**

1. *Most defensible form:* ‘For classroom tracing, treat each window as 200 ms, labelled as a practice convention, not a manuscript value; claim nothing about real timing.’
2. *Best reasons, sourced:* the Core makes windows real units — TFL "operates across discrete temporal windows that may be understood as bounded cycles of updating" (Core 2.1); adaptations may not eliminate "fixed temporal windows" (Core 4.6), so a fixed window is something the Core wants kept; adaptations are permitted at the level of "parameter values" (Core 4.6), and a length can be treated as one; a length lets us say that the 1.2-second horn spans 6 windows, so persistence can be compared with a duration.
3. *Obvious objection, anticipated:* "The Core gives no length." Supporter's reply: ‘Agreed — that is why it is labelled. Every classroom number this year (weights, θ = 5) is also a convention the Core does not give.’

Partner test: would a supporter sign it? Yes — it uses their best reasons and does not overclaim.

**Then the strongest objection** (now aimed at the strong version):
- No edition gives a length (tension 2); the Core says only "short-timescale" (Core 5.4).
- Core 2.5's controllable dimensions are weights, threshold, fading, revision and belief constraint; window length is not among them, so treating it as a "parameter value" is a reading, not a statement.
- Results in windows depend on the convention: the horn is 6 windows at 200 ms and 12 at 100 ms. A conclusion stated in windows must carry its convention.
- Our traces count cycles; nothing we computed this year needed a length.

**Bounded verdict:** a 200 ms window is acceptable only as a labelled practice convention for window-count arithmetic; it must never be attributed to either edition; this argument shows nothing about the real duration of any process.

### Non-example

> **Steelman (invented).** Supporters of 200 ms think the Core says windows are 200 ms. They just want to follow the manuscript.

This fails the partner test. A careful supporter knows the Core gives no length and would not sign a sentence that makes them look careless. It is a strawman: built to be knocked down by one fact.

## Workshop (20 minutes)

### Guided practice

Proposal card G: **‘Let the classroom weights change from cycle to cycle.’** Most students reject it ("the weights are supposed to be fixed"). Build the steelman together on the printout's three-row frame.

| Check | Support (sentence starter) | Model answer |
|---|---|---|
| Most defensible form | "A careful supporter would state it as …" | A weight *schedule fixed before the run* (e.g. cycle 1 (0.5, 0.3, 0.2), cycle 2 (0.4, 0.4, 0.2)), all classroom conventions, never chosen after seeing the record. |
| Best reasons, sourced | ‘The Core supports this where it says …’ | Core 2.5: "Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window." The words "within each window" allow a reading in which weights belong to a window. Core 4.6 permits "parameter values". Fixed in advance, the same inputs and schedule still always give the same F(t) — conditional determinism (Lesson 5) survives. |
| Obvious objection answered | "Someone will say …; a supporter replies …" | "It's no longer testable." Reply: nothing is chosen after the record, so a record can still contradict the schedule. |

Partner test (1 minute in pairs): one reads it as a supporter; would they sign? Then write the strongest objection in one sentence. Expected: every extra weight is an extra unknown; with three cycles there are up to six free weights, so many more records are needed before the values are pinned down (Lessons 8 and 24: one record already left the weights underdetermined).

### Independent application

Proposal card H: **‘Replace the threshold with chance: Sim(t) persists with probability E(t) ÷ 10.’** Students write a three-check steelman and then the strongest objection.

Expected answer for the teacher:
- *Defensible form:* a classroom convention for a probabilistic persistence rule, labelled; E(t) still governs persistence and nothing else.
- *Best reasons:* Core 2.1's second table describes persistence in terms of likelihood: "When intensity remains elevated, a simulation is more likely to continue; when it weakens, the simulation is more likely to fade." Core 2.5 says only "Persistence of Sim(t) into the next cycle depends on E(t)", not that it depends on E(t) in an all-or-nothing way. Conditional determinism is a property of the classroom model, not a manuscript claim (Lesson 5), so losing it costs the Core nothing. E(t) stays outside integration, so Core 2.3 is respected.
- *Objection anticipated:* "Runs will differ." Reply: they differ in a way that can be checked across many runs.
- *Strongest objection:* Core 2.5 names "A persistence threshold determines whether a simulation remains active into the next cycle", so a rule with no threshold departs from a named dimension; and one record can no longer contradict a run — with E(t) = 7, persisting and releasing are both possible (probabilities 0.7 and 0.3), so testing needs frequencies over many runs.

Accept a steelman that keeps a threshold and adds chance only near it, if sourced.

## Discussion (8 minutes)

1. "If I write a really good steelman, haven't I argued against myself?"
   *Expected reasoning:* Strong answer: no — the objection now beats the real case, so the final verdict is worth more; in the 200 ms case the verdict even got sharper (allowed only as a labelled convention). Common wrong answer: "Yes, so keep it short." Respond: the Q4 Project scores the steelman on whether a supporter would sign it, not on whether you agree.
2. After the steelman and the objection, what is the best final verdict on 200 ms?
   *Expected reasoning:* Strong: a bounded verdict — allowed as a labelled practice convention for window counts, never attributed, shows nothing about real timing. Common wrong answers: "Banned, the Core doesn't say it" (silence is not prohibition — Lesson 25) and "Fine, the Core needs fixed windows" (confuses "fixed" windows with a stated length). Respond by asking which Core sentence each verdict rests on.
3. How can you tell whether you have built a strawman?
   *Expected reasoning:* If its best sentence can be refuted by one fact the supporters already know, or if it attributes a belief they do not hold. Common wrong answer: "If it's short." Respond: length is not the test; the partner test is — hand it to someone who argues the other side and ask whether they would sign every sentence.

## Exit and Close (4 minutes)

**Exit ticket**
1. Which sentence belongs in a steelman of the 200 ms proposal? (a) ‘The Core says windows are 200 ms.’ (b) ‘Core 4.6 lists fixed temporal windows among the features adaptations must not eliminate.’
2. A signal lasts 2.4 s. How many windows is that at the 200 ms practice convention? At 100 ms?
3. Define steelman.

**Answers**
1. (b). Sentence (a) is false — no edition gives a length.
2. 2400 ÷ 200 = 12 windows; 2400 ÷ 100 = 24 windows. The count depends on the convention.
3. The strongest version of the opposing case, one its supporters would sign.

Close: "We now argue both sides at full strength. Next lesson the hardest test of fairness: judging arguments when we cannot see which side they reach."

## Support and extension

**Support.** Give students the supporters' quote box for each card (already on the printout) so the task is choosing and arranging, not searching. For the partner test, give the supporter role a card with one line: ‘Would I put my name to every sentence?’

**Extension.** Core 4.6 forbids eliminating "fixed temporal windows". Write two readings of "fixed": (a) windows have one fixed length; (b) processing is divided into bounded windows of some kind. Which reading do Core 2.1 and Core 3.4 ("Processing unfolds in repeatable bounded cycles.") support better? Does the 200 ms steelman get stronger or weaker under each reading?

## Homework notes

[Homework 26](Homework/Lesson_26_Homework.md), invented **Cliffside cable car**; proposal: ‘release the simulation every 3 cycles, whatever E(t) is.’

- **Task 1 (3 points).** Steelman in three checks. 1 point: defensible form (a labelled classroom simplification for practising cycle counting, stated openly as not TFL's persistence rule). 1 point: best reasons sourced — e.g. Core 3.3 names "the pace at which unsupported continuity diminishes across windows", so a fixed pace is a crude version of something the Core cares about; Core 2.5 names "Conditions of fading". 1 point: obvious objection anticipated — "it removes affective persistence" — supporter's reply: agreed; it is offered as a teaching stepping-stone, not as an adaptation of TFL.
- **Task 2 (2 points).** The supplied steelman contains the sentence ‘Supporters know E(t) is useless anyway.’ 1 point: a supporter would not sign — it attributes a view they need not hold and contradicts Core 2.5's persistence rule. 1 point: a rewrite such as ‘Supporters accept that E(t) governs persistence in TFL (Core 2.5); they propose the timer only for a practice model labelled as not TFL.’ Common error: judging the proposal instead of the steelman.
