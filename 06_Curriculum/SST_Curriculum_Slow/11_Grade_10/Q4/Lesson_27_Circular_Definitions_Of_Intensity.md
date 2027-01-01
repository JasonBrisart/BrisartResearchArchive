# Lesson 27 — Circular Definitions of Intensity
**Grade 10** · Affective Weight and Persistence · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | How can intensity be measured without assuming the result? |
| **By the end** | Students tell a construct from an indicator, show with numbers why an outcome-based intensity code makes SST 3.2's claim unable to fail, repair the code with indicators recorded independently of the update, and build an indicator table for S, F and intensity in a new setting. |
| **Source** | SST 3.2 Affective Weighting of Feedback; SST Appendix C: Experimental Testing Paradigms — C.3 Emotional Feedback Learning Rate Calibration (measures, paraphrased) |
| **Before** | [Lesson 26 — Reading C.3 as a Proposal](Lesson_26_Reading_C3_As_A_Proposal.md) |
| **After** | [Lesson 28 — Two Coders, Two Answers](Lesson_28_Two_Coders_Two_Answers.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout (Table D with rehearsal delivery notes, three-question indicator check, the Quick Fire Quarter record and indicator table) |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

SST 3.2 says "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine". To check the intensity half on any record, something has to decide which rounds were intense. In Q2 that was the classroom convention C6 (intensity coded L or H from the case description, not a manuscript value). Today the question is what makes a coding rule *fair to the claim*: able to come out either way.

Definitions taught today:

- **construct / indicator**: a construct is the thing a claim is about (for example the simulation state); an indicator is a recorded measurement proposed to track it.
- **circular definition**: defining a proposed cause by the outcome it is supposed to explain, so the claim cannot fail.

**Why circularity is fatal here.** 3.2's cause is intensity; its effect is weight and recalibration. If a round is coded intense *because* the state changed a lot afterwards, then "intense rounds change the state more" is true by the coding rule, whatever happened. The claim has been turned into a definition. Worse, the mini-lesson record was built with one α on every round, so there was no extra weight on any round, yet the circular code still produces the pattern.

**Three checks for any indicator** (a classroom routine):
1. Which construct is it meant to track?
2. Is it recorded independently of the outcome it is meant to explain, and coded by someone who has not seen that outcome?
3. What does it miss? (An indicator is never the construct itself.)

**C.3 as an example.** C.3's measures (paraphrased) use round-by-round change in self-evaluation scores as the indicator of the simulation updating. That is a reasonable indicator of S's change, but a self-evaluation score is a report, not the simulation. C.3 names no indicator of intensity at all; any study of 3.2 would have to add one.

**The misunderstanding this lesson prevents:** that any coding of intensity is fine as long as it is written down. A declared rule can still be circular.

## Opening Problem (7 minutes)

An invented student group proposes this rule for Tavi's record (printed on the printout as Table D, codes column blank):

> *Code a rehearsal as intense (H) if Tavi's state changed by 1.5 points or more afterwards; otherwise L.*

**Table D — four Tavi rehearsals (invented).**

| Rehearsal | ε | ΔS |
|---|---|---|
| 1 | 1 | 0.4 |
| 2 | 5 | 2.0 |
| 3 | −2 | −0.8 |
| 4 | −6 | −2.4 |

Pairs apply the rule and compute the mean |ΔS| for H and for L rounds.

Results: H = rehearsals 2 and 4 (|ΔS| 2.0, 2.4; mean 2.2); L = rehearsals 1 and 3 (0.4, 0.8; mean 0.6). The group writes *intense feedback produced nearly four times the change, as SST 3.2 says.*

Ask: *Could this table have come out the other way under this rule?*

Likely answers and responses:
- *Yes, if the L rounds had changed more.* Ask them to try to build such a row. Any round with |ΔS| ≥ 1.5 is coded H by the rule. It cannot happen.
- *No, the rule guarantees it.* Correct. Then ask for the update ratios: 0.4, 0.4, 0.4, 0.4. Every round got the same weight. The record is a fixed-α record, and the circular code still "confirmed" intensity weighting.

## Mini-Lesson (11 minutes)

Script: *A claim that cannot fail tells us nothing about the record. The fix is to decide intensity from something that happened before the update and that the coder judges without seeing the update.* Write the two definitions and the three checks on the board.

### Worked example

Repairing the code for Table D. The rehearsal log has delivery notes, recorded at the time (printout):

| Rehearsal | Who spoke | Voice | Audience |
|---|---|---|---|
| 1 | conductor | raised | whole orchestra |
| 2 | section-mate | normal | private |
| 3 | section-mate | raised | private |
| 4 | conductor | normal | whole orchestra |

Repaired rule (classroom convention, an elaboration of C6, not a manuscript value): *H if at least two of: conductor spoke; voice raised; whole orchestra present. Coded from the delivery notes by someone who has not seen ΔS.*

Step 1, code: rehearsal 1 has three features → H; rehearsal 2 none → L; rehearsal 3 one → L; rehearsal 4 two → H.

Step 2, compare: H rounds 1 and 4 have ratios 0.4 and 0.4; L rounds 2 and 3 have ratios 0.4 and 0.4. Mean |ΔS|: H (0.4 + 2.4) ÷ 2 = 1.4; L (2.0 + 0.8) ÷ 2 = 1.4.

Stated answer: with an independent code, this invented record shows no difference in weight between H and L rounds. The claim could have succeeded (if H ratios had been larger) and in this record it does not. The repaired code made the test real.

Run the three checks on the repaired rule: (1) construct: intensity of the delivered feedback; (2) recorded at the time, coded blind to ΔS: yes; (3) misses: how intense the feedback was *for Tavi*, which no delivery note can show. SST 3.2 speaks of "emotionally intense" feedback; delivery features are only an indicator of that.

### Non-example

Another group's "repair": *Code H if the rehearsal notes say Tavi took it hard.*

Why it is still circular: "took it hard" describes Tavi's response after the feedback, which is part of the outcome 3.2 is meant to explain. It is recorded after the feedback and is about the effect, not the delivery. It fails check 2.

## Workshop (20 minutes)

### Guided practice

Build an indicator table for Tavi's record together. Headings on the printout: *Construct · Proposed indicator · Recorded when, and by whom? · Independent of the outcome? · What it misses*.

| Construct | Proposed indicator | Recorded when / by whom | Independent? | What it misses |
|---|---|---|---|---|
| S_t (simulation state) | Tavi's rating, before rehearsal, of how warm Tavi expects the section to be (0–10) | Before each rehearsal, by Tavi | Yes, for S_t itself | It is a report; SST describes the simulation as internal, and a rating may not track it |
| F_t (observed feedback) | Warmth of the section's response coded 0–10 from the rehearsal notes by a second musician | After the rehearsal, by someone else | Yes; does not use Tavi's ratings | Only what the notes recorded; tone and timing may be lost |
| Intensity | The two-of-three delivery rule above | Notes at the time; code by someone blind to ΔS | Yes | How intense the feedback was for Tavi |

Starter for the last column: *This indicator could be high while the construct is low when …*

### Independent application

**Quick Fire Quarter** is an invented television quiz show. In each round the host reacts to the invented contestant Dara's answer. The show's research team proposes five indicators (printout). Students complete the indicator table, mark each indicator *usable* or *circular / not an indicator of that construct*, and give a reason.

| Proposal | Construct it is offered for | Expected judgement |
|---|---|---|
| (a) Dara's card before each round: *How warmly do I expect the host to react?* 0–10 | S_t | Usable; a report, not the simulation itself |
| (b) The host's words, coded for warmth 0–10 by two panel members from the transcript | F_t | Usable; same 0–10 warm-high scale as (a), so subtraction is meaningful (Lesson 2) |
| (c) How pleased Dara looked after the host spoke | F_t | Not an indicator of F: it records Dara's response, not the host's feedback |
| (d) Loudness of the host's voice from the broadcast audio, plus whether the host used an exclamation, coded before anyone sees Dara's cards | Intensity | Usable; independent of the outcome |
| (e) H if Dara's next card moved by 2 or more points | Intensity | Circular: defined by the update it is meant to explain |

Expected answer: (a), (b), (d) usable with stated limits; (c) is the wrong construct; (e) is circular. Strong answers also note that (b) needs its scale direction checked against (a) before ε is computed.

## Discussion (8 minutes)

1. *The circular code in the opening problem gave a big difference between H and L. The repaired code gave none. Which result should we report?*

   *Expected reasoning:* The repaired one; the circular comparison could not have come out otherwise, so it carries no information. Report also that the record was built with equal ratios.

   *Common wrong answer:* *report both and average.*

   *Response:* Averaging a test with a non-test does not make half a test.

2. *Is the delivery rule "right" about intensity?*

   *Expected reasoning:* It is a declared, independent indicator; it may still miss how intense the feedback was for the person. A different reasonable rule might code differently, which is the subject of next lesson.

   *Common wrong answer:* *yes, because it was decided in advance.*

   *Response:* Being independent makes it fair to the claim; it does not make it accurate.

3. *Does C.3's measure of self-evaluation change avoid circularity?*

   *Expected reasoning:* As an indicator of the update, yes; it is the outcome measure and is not used to define the cause. But C.3 names no intensity indicator, so it cannot test 3.2's intensity claim as written.

   *Common wrong answer:* *C.3 is circular because it measures change.*

   *Response:* Measuring the outcome is fine; defining the cause by the outcome is the problem.

## Exit and Close (4 minutes)

**Exit ticket**
1. Circular or not? *Feedback counts as intense if the contestant's rating fell sharply afterwards.*
2. Circular or not? *Feedback counts as intense if the host stood up and shouted, coded from the video with the ratings hidden.*
3. Name the construct and the indicator in item 2.

**Answers**
1. Circular: defined by the outcome (the rating change).
2. Not circular: recorded from the delivery, coded blind to the outcome.
3. Construct: intensity of the feedback; indicator: the host standing and shouting, as coded from the video.

Close: *Our repaired code was made by one person. Next lesson two coders code the same rehearsals and disagree. What happens to the weights?*

## Support and extension

**Support.** Give students who struggle a two-column sort before the indicator table: *happened before or during the feedback* versus *happened after, in the person who received it*. Anything in the second column cannot define intensity.

**Extension.** Show that a circular code can manufacture a "weighting" result in the update ratios too, not just in ΔS. Take a fixed-α record with a little noise: ratios 0.38, 0.42, 0.37, 0.43 (ε = 2, 2, 2, 2). Code H if the ratio is above 0.4. Mean ratio H = 0.425, L = 0.375. Ask what the rule has guaranteed (that H ratios exceed L ratios) and what the record actually contains (one α plus noise).

## Homework notes

Homework 27: Oskar's invented stage-crew record. An invented crew handbook proposes: *A cue call from the stage manager counts as intense if Oskar redid the cue differently next time.*

- **Task 1 (2 points).** 1 point: identifies the definition as circular. 1 point: explains that "redid the cue differently" is the change the weighting claim is meant to explain, so intense calls would always be followed by bigger changes.
- **Task 2 (2 points).** Two indicators of intensity recorded independently, 1 point each, for example: whether the stage manager used the headset's all-call channel or a private channel; whether the call came during a live performance or a rehearsal; a coder, blind to Oskar's next cue, rating the call's wording. An indicator that refers to Oskar's response earns nothing.
- **Task 3 (1 point).** A result that would count against SST 3.2 under the repaired code: H-coded calls show update ratios no larger than L-coded calls (equal or smaller ratios). "H calls show smaller changes" alone, without ratios, earns the point only if the errors are stated to be equal.
