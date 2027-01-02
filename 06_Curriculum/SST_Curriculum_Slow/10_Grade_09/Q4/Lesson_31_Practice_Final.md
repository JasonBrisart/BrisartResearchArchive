# Lesson 31 — Practice Final
**Grade 9** · The SST Proposal · **Quarter 4** · **50 minutes**

| | |
|---|---|
| **Question** | Which kinds of reasoning from the year do we still get wrong, and how do we fix them? |
| **By the end** | Students see a bounded verdict with no listed parts built element by element, work part of a practice paper in the Final's shape at the Final's pace (about a minute a point), mark it against the answers, sort each lost mark into one of the year's eight predicted misconceptions (or "other"), and leave with a named reteaching routine for each. |
| **Source** | SST Abstract · SST 2.2 Real-Time Feedback Sampling · SST 2.4 Role Recalibration · SST 4.1 Identity Stabilization through Repeated Synchrony · SST 4.5 Online Persona Fragmentation · SST 5.0 Limitations and Future Work · SST 5.1 Lack of Direct Neural Tracing · SST Appendix B.1 Core Loop Variables · SST Appendix B.2 Loop Dynamics · SST Appendix B.3 Stability Criterion · SST Appendix C: Experimental Testing Paradigms |
| **Before** | [Lesson 30 — A Bounded Verdict on the Proposal](Lesson_30_A_Bounded_Verdict_On_The_Proposal.md) (the Q4 Test is given in its own period before this lesson) |
| **After** | [Lesson 32 — Final Assessment](Lesson_32_Final_Assessment.md) |
| **Student material** | [Printout](Printouts/Lesson_31_Printout.md) (contains the full practice paper and the error-sorting table) · [Homework](Homework/Lesson_31_Homework.md) |
| **Materials** | Printout; a visible timer; the answers to items 1, 2, 4 and 7 below, to be read aloud or projected; the answer slip for the take-home revision items: the answers to items 3, 5, 6 and 8 below, copied onto a separate half-sheet and handed out at the close; coloured pens for marking |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

The Final (50 points, 50 minutes, next lesson) has nine items spread across the year: a feedback record (available, sampled, interpreted); a crosswalk row to correct; evidence status; an iteration table; fit versus mechanism; a rival explanation; contrary and compatible records; an invented claim to check against the formula; and, worth 10 points, a bounded verdict on a claim the year has not judged, with its parts not listed on the paper. Its reading and writing per point are no heavier than the Q4 Test's: about 20 words to read and at most 10 to write for each point. Today's practice paper has the same nine item types on fresh invented cases (the Gullhaven ferry announcer, Piers, and the Copperbeech Library help-desk volunteer, Rosalind). None of its cases, and none of the claims its last item judges, appears on the Final.

The whole paper is 50 points, like the Final, so it cannot be done in one lesson; at the Final's pace of about a minute a point it needs the full 50 minutes. The lesson therefore uses it in four ways:

| Part of the paper | Points | Where | Time |
|---|---|---|---|
| Item 9 | 10 | Modelled by the teacher in the Mini-Lesson | (within the Mini-Lesson) |
| Items 1 and 2 | 9 | Guided practice, done together | 6 minutes |
| Items 4 and 7 | 11 | Independent application, timed at the Final's pace | 11 minutes working + 2 minutes checking |
| Items 3, 5, 6 and 8 | 20 | Take-home revision before the Final, optional and unscored, with an answer slip | about 20 minutes at home |

Item 9 is modelled because it is the Final's most demanding item type: no parts are listed, so students must know what a bounded verdict contains (Lesson 30's five parts, with the record work inside part 4) and find what the record allows. Items 4 and 7 are the timed sample because they are where the conventions box and the "—" rule are easiest to forget under time: item 4 is an iteration table, and item 7 has a block of weeks with a missing week. Eleven points in eleven minutes, then a short check, is the rhythm students need on the Final, where the last minutes are for checking.

The practice paper is not scored. Its value lies in the error analysis. Each lost mark is sorted into one of the year's predicted misconceptions:

| Code | Misconception | Lesson that taught against it |
|---|---|---|
| M1 | The simulation is the character's current feeling. | 2 |
| M2 | Feedback that exists reached the loop. | 3, 17 |
| M3 | A missing or unknown value counts as 0 (or as disapproval). | 4, 11, 24 |
| M4 | A positive ε means ‘good’ and a negative ε means ‘bad for the person’. | 10 |
| M5 | Classroom conventions are SST's numbers. | 12, 13, 26 |
| M6 | A model that fits the numbers proves SST's mechanism. | 16, 29 |
| M7 | The three symbol lists are the same thing with different letters. | 7, 25 |
| M8 | "Empirically grounded" means tested; the cited references are checked evidence. | 8, 27 |

Errors that fit none of these are sorted as ‘other: arithmetic’, ‘other: quotation or section’, ‘other: did not answer the question asked’ or ‘other: pace (not reached in time)’. Each code points to a routine in the level's Reteaching routines (Student_Activities, Reteaching.md), which students use during the homework. In class, students sort only the marks lost on items 1, 2, 4 and 7 (at most 20 marks), which is a realistic load for the Discussion; the take-home items are sorted at home with the same table.

Conventions throughout: feedback scale −3 to +3, f(S) = S, α = 0.5, congruent-run threshold, variability score with its all-four-weeks rule (classroom conventions, not manuscript values).

**The misunderstanding this lesson prevents:** ‘Revising means rereading notes.’ Students revise by finding the *kind* of error they make and practising against that kind, on a new case.

## Opening Problem (7 minutes)

Four quick review items, one per quarter (printout). Students answer alone in four minutes; go through answers in three.

1. (Q1) *The narrator says: Piers feels tense before his first crossing.* Is this a role simulation? *Answer:* No. It is his present feeling; a role simulation is his forecast of how passengers will respond (M1).
2. (Q2) F̂_t = 2, F_t = −1. Compute ε_t and say what its sign means on our scale. *Answer:* ε_t = −3; the feedback was less approving than predicted. It does not mean ‘bad for Piers’ (M4).
3. (Q3) A purser's log has no code for Thursday, and a classmate entered 0. What is wrong? *Answer:* a missing value is written "—" and left out, never replaced by 0 (M3).
4. (Q4) *Five small errors in a row means Piers is synchronized.* What is wrong? *Answer:* at most it is a congruent run under a classroom convention; B.3's synchronization is about the error approaching zero "over successive iterations", which no finite record shows.

## Mini-Lesson (11 minutes)

Teacher script, in short:

- ‘Tomorrow's paper rewards three habits: show the record line or the section; declare every convention; say what your answer does *not* show.’
- ‘Its last item gives you a claim and a record and says only: write a bounded verdict. Nobody lists the parts. So I will build one now, from practice item 9, and then show a tempting verdict that loses marks.’
- ‘After that we do items 1 and 2 together, and items 4 and 7 on the clock at Final pace: a minute a point.’

### Worked example

Practice item 9 (10 points): a bounded verdict on SST 4.5's prediction, "Users managing divergent online and offline personas will show increased prediction error and emotional fatigue when cross-contextual cues conflict (Skottnik et al., 2021)", using Piers's record (printout): joking online posts as ‘Captain Gannet’, a formal voice on board; eight crossings, four of them marked ‘Gannet’ by the purser; ε_t = 0, −2, 1, −1, 2, 0, −1, −1; the Gannet crossings (2, 4, 5, 7) were also the busy Saturday crossings. Conventions printed on the item: a crossing marked ‘Gannet’ is one where cues conflict; "increased prediction error" means a larger mean error size on those crossings (classroom conventions).

Build it aloud, part by part, writing each element on the board. It has the five parts of Lesson 30; the record work goes inside part 4.

1. *What it proposes (2 elements).* Quote 4.5's prediction with its section. Condition: divergent online and offline personas, with conflicting cues. Outcomes: more prediction error, and emotional fatigue.
2. *What the formal model adds (1).* ε_t (Appendix B.1) is a counterpart for "prediction error", but nothing in Appendix B stands for a persona, a context, conflicting cues or fatigue: B.2 has one S_t and one F_t.
3. *What evidence the manuscript reports (1).* No result for 4.5: Appendix C proposes designs only.
4. *What would count against it (4), starting with this record.* Condition check: the record shows two personas and marks the conflict crossings. Computation: Gannet crossings |ε| = 2, 1, 2, 1, mean 6 ÷ 4 = 1.5; other crossings |ε| = 0, 1, 0, 1, mean 2 ÷ 4 = 0.5. Classification: compatible with the first outcome under our conventions, which is not confirmation. What would count against it: conflict crossings with no larger errors than the others, across many records, with the measures declared in advance.
5. *Where it stops (2).* A limit found in the record: every Gannet crossing was a busy Saturday, so crowding alone could raise the errors. And any two general limits: fatigue is not measured; the means and the ‘Gannet’ rule are classroom conventions; the verdict concerns the manuscript and an invented record, not any person.

**Model verdict (read aloud; about 115 words):** *SST 4.5 predicts that "Users managing divergent online and offline personas will show increased prediction error and emotional fatigue when cross-contextual cues conflict". Appendix B has ε_t for prediction error but nothing for personas, contexts or fatigue. The manuscript reports no result for 4.5: Appendix C proposes designs only. Piers has two personas, and on the four Gannet crossings his mean error size was 1.5, against 0.5 on the others: compatible under our conventions, not confirmation. Conflict crossings with no larger errors, across many records, would count against it. But every Gannet crossing was a busy Saturday; fatigue was not measured; the conventions are ours; this concerns the text, not any person.* That is 10 elements, and no part of the item asked for any of them by name. On the Final an answer of this length takes about ten minutes: two to read the item, two to work out what the record shows, six to write.

### Non-example

*‘SST 4.5 predicts more prediction error and fatigue when online and offline personas clash. On the Gannet crossings Piers's mean error size was 1.5 against 0.5, so the record supports 4.5. ε_t is the formal counterpart. The manuscript calls SST "empirically grounded" (5.0), so the prediction is well founded.’* It sounds complete and would earn 3 of 10: the claim with its section (1), the condition-and-outcome split (1) and the two means (1). It never checks that the record shows two personas, calls a compatible record support (M6), takes ε_t for a full counterpart when personas, contexts and fatigue have none, treats 5.0 as a result (M8), and names nothing that would count against the claim, no rival in the record (the busy Saturdays) and no limit.

## Workshop (20 minutes)

### Guided practice

Six minutes. Items 1 and 2 of the practice paper together (9 points). Item 1: two and a half minutes to write, then half a minute for the answers and marking in a coloured pen. Item 2: two and a half minutes to write, then half a minute for the answers. Students are working faster than Final pace here because the teacher reads the answers straight after; the timed section is where they practise the Final's pace. Support: for item 1, the three-column heading (available · sampled · interpreted); for item 2, the three crosswalk marks on the board (stated match, possible match, gap) with Lesson 7's meaning of each (a stated match needs the same name or a sentence saying they are the same).

Answers for items 1 and 2 are in **Independent application** below with the rest.

### Independent application

Thirteen minutes, timed, silent: items 4 and 7 (11 points), at the Final's pace. Eleven minutes of working time: announce ‘6 minutes: item 4 should be done’ at the 6-minute mark and ‘2 minutes of working time left’ at the 9-minute mark. At 11 minutes say ‘Stop writing answers; check’ and give two minutes to check the conventions box, every row of item 4, and the "—" rule in item 7. Students who finish early check the same things; they do not start the take-home items.

Answers for the whole practice paper. Items 1 and 2 are read in Guided practice; items 4 and 7 are projected in Discussion; item 9 was modelled in the Mini-Lesson; items 3, 5, 6 and 8 are printed on the answer slip handed out at the close:

**Item 1 (4).** (a) Available 9, sampled 6, interpreted 3 (the 2 taken as thanks and the 1 taken as a complaint); 1 point for available and sampled, 1 for interpreted. (b) The 6 queries she read before 11:00 could be part of an account of a change in her 11:00 handover note (1); the 3 that arrived after she left could not, because they never reached her before the handover (1).

**Item 2 (5).** (a) Not a match: ΔS_t is the "Update to the simulation at time t, based on error signal" (B.1), a change to the one simulation, while R(t) is "Role" (Abstract), a thing, not an update; B.1 has no symbol for a role, so R(t) is a gap in B.1 (1 for the mark, 1 for both meanings). (b) 2.4 Role Recalibration ("The simulation engine adapts by updating the internal model of self-in-context"): a possible match with ΔS_t, since both describe updating but no sentence joins them (1 for the heading, 1 for ‘possible’ with the reason). (c) A symbol for roles (for example a separate S_t for each role), declared as the modeller's own addition, because B.2 has one simulation and no role symbol (1).

**Item 3 (5).** (a) SST 5.0 "a coherent and empirically grounded model" (1); SST 5.1 "has not yet been validated through direct neural tracing studies" or "the model remains theoretical until mapped via imaging, lesion, or stimulation methods" (1). (b) One bounded status sentence saying that Appendix C proposes tests and reports no results (1) and that the studies the manuscript cites are its references, not supplied, not checked and not reported as tests of SST (1). (c) ‘Tested’ (1).

**Item 4 (7).** α = 0.5, f(S) = S, S_1 = 1, F = −2, −1, 1:

| t | S_t | F̂_t | F_t | ε_t | ΔS_t | S_{t+1} |
|---|---|---|---|---|---|---|
| 1 | 1 | 1 | −2 | −3 | −1.5 | −0.5 |
| 2 | −0.5 | −0.5 | −1 | −0.5 | −0.25 | −0.75 |
| 3 | −0.75 | −0.75 | 1 | 1.75 | 0.875 | 0.125 |

2 points per row (ε 1, S_{t+1} 1; error carried forward allowed); 1 point for a conventions box naming scale, f(S) = S and α as classroom conventions.

**Item 5 (5).** What the fit shows (2): the B.2 rule, with our conventions, produces numbers that move towards the coded feedback; the same arithmetic fits a tide gauge. What it does not show (2): that Piers has an internal identity simulation, or that SST's mechanism produced his record; S_t's meaning comes from SST and f and α from us. What would be needed (1): an observation on which SST's reading and a rival meaning of S_t expect different things (Lesson 29), not more rows of the same data.

**Item 6 (5).** (a) Rival (1): Piers is adjusting to the new loudspeakers (echo or volume), not to passengers' responses; stated so that it expects his expectations of passengers not to have changed (1). (b) Neither is ruled out: the loudspeakers and the change both came in week 3 (1). (c) Observation (1): his announcing speed on the sister ferry that still has the old loudspeakers. Expectations (1): if he is slower there too, that fits recalibration better; if he returns to his old speed there, the loudspeaker explanation fits better.

**Item 7 (4).** Record A: the condition is met (+1 every week is positive and the same); variability 4 − 3 = 1 in weeks 1–4 and 5 − 1 = 4 in weeks 9–12, so it rose: contrary (1 for the label, 1 for the reason). Record B: the condition is met, but week 9 is missing, so the weeks 9–12 block has no score under the all-four-weeks rule; the outcome is not measured: indeterminate (1 for the label, 1 for the reason). A student who writes 4 − 3 = 1 for B's later block and calls the record compatible loses both B points (M3).

**Item 8 (5).** F = 2: ε = 1.5, ΔS = 0.75 (1). F = −1: ε = −1.5, ΔS = −0.75 (1). Equal size, opposite sign, so B.2 gives the disconfirming feedback no extra weight (1): the card is wrong, because a negative update is not a heavier one (1). The card has taken SST 2.2's "especially sensitive to disconfirmatory feedback" for a result of the formula (1).

**Item 9 (10).** See the worked example: the ten elements in five parts, and the model verdict.

## Discussion (8 minutes)

Error analysis on the items done in class (1, 2, 4, 7). Project the answers to items 4 and 7; students mark them in coloured pen (2 minutes; items 1 and 2 were marked in Guided practice). Then they fill the error-sorting table on the printout for every mark lost on items 1, 2, 4 and 7: the item number, the code (M1–M8 or "other"), and the matching routine (3 minutes). Circulate. Use the last 3 minutes for these prompts:

1. Item 7: some will have written 4 − 3 = 1 for Record B's later block and called it compatible. Which code?
   *Expected reasoning:* M3. Strong answer: the block has a missing week, so under the rule it has no score; working out a range from the three weeks that exist treats the block as if it were complete.
   *Common wrong answer:* ‘arithmetic’.
   *Response:* The subtraction was right; the decision to compute a score for an incomplete block was wrong. Point to the rule printed with the item.
2. Item 4: someone added the full error each step. Which code?
   *Expected reasoning:* M5: they used α = 1 without declaring it, or did not see that α is a choice.
   *Common wrong answer:* ‘other: arithmetic, I just added wrong.’
   *Response:* The adding was right for α = 1; point to the conventions box. If it was empty, that is the first fix.
3. Item 1: some will count 9 as sampled, or say the 3 late queries could be part of an account of the handover note. Which code?
   *Expected reasoning:* M2. Strong answer: the 3 queries existed but arrived after she left, so they never reached her before 11:00.
   *Common wrong answer:* ‘other: arithmetic, I miscounted.’
   *Response:* Ask whether the count was a slip or a decision that everything in the tray reached her; only a slip is arithmetic.

## Exit and Close (4 minutes)

**Exit ticket** (1 minute)

1. Which code did you record most often today?
2. Which routine will you use for it in the homework?

**Answers**

1. Any code from the table, or "other: …", taken from the student's error-sorting table. This is about the practice paper, not about the student.
2. The routine matched to that code in the printout table (for example, M3 → ‘Dash, not zero’; M6 → ‘Same numbers, different story’).

**Instructions for the Final** (3 minutes). The Final's paper takes the whole of the next period, so its instructions are given now. Read aloud the six instructions printed in the printout's ‘Instructions for the Final’ box (they are the same six that appear on the Final's cover sheet), take format questions only, and tell students: the seating plan will be on the door; papers will be face down on desks; when the bell goes, write your name and start; at the end of 50 minutes, leave the paper face down on the desk. Students with arranged accommodations are told where they sit. Hand out the answer slip for the take-home revision items (3, 5, 6, 8). No notes or printouts may be used in the Final; its cases are all new.

## Support and extension

- **Support:** students who do not finish item 4 in the timed section stop at 11 minutes like everyone else and mark what they have; an unfinished row is sorted as ‘other: pace’, and the student is advised to start the Final with the items they find quickest. For the error sort, provide the M-code table as a separate card with one plain example per code. For item 9, give students who need it the board list of the five parts from the worked example, with the record work written inside part 4, to keep as revision notes (it may not be taken into the Final).
- **Support for marking:** pair students so each reads the answer aloud while the other marks; swap halfway. No one marks another student's paper.
- **Extension:** for each item you got fully right, write a *new* tempting wrong answer for it and code its misconception. This builds the eye for the error, not just the habit of avoiding it.

## Homework notes

The homework is a targeted reteach set on a new invented case (Orrin, compère at the Wexcombe talent-show evenings; the stage manager codes the audience's response). All four tasks are required (about 25 minutes); they target M3, M5, M6 and M8, the four codes the year's keys most often send students back for. Students whose error sort showed M1, M2, M4 or M7 also do the matching routine in Reteaching.md, unscored. The take-home revision items 3, 5, 6 and 8 are separate from the homework: optional, unscored, self-marked with the answer slip, and not handed in.

- **Task 1 (1 point, M3).** Errors ε = 1, —, −1, 3: mean of the available values = (1 − 1 + 3) ÷ 3 = 1. The point requires the "—" kept and division by 3; a student who enters 0 gets 3 ÷ 4 = 0.75 and earns nothing.
- **Task 2 (1 point, M5).** Of α = 0.5, the −3 to +3 scale and ε_t = F_t − F̂_t, only ε_t = F_t − F̂_t is in the manuscript (B.1, B.2); the other two are classroom conventions.
- **Task 3 (2 points, M6).** The homework prints Orrin's autumn table (S_1 = −1; stage manager's codes F = 2, 2, 0; α = 0.5, f(S) = S): ε = 3, 1.5, −1.25; ΔS = 1.5, 0.75, −0.625; S_2..S_4 = 0.5, 1.25, 0.625. The same table is relabelled as a railway app's forecast of how many minutes late the 8:10 train will be. (a) The fit shows the rule, with our conventions, moves its predictions towards the coded responses: it tracks the record (1). (b) It does not show Orrin has an identity simulation or that SST's mechanism produced his record, since the train forecast fits by the same arithmetic and has no identity (1). Students do not recompute the table; a student who does and finds it correct loses nothing.
- **Task 4 (1 point, M8).** The sentence ‘The manuscript cites studies by Skottnik et al., 2021, so its claims are checked’ is wrong: the references were not supplied to us and are not evidence we have checked; SST 5.1 says the model "has not yet been validated through direct neural tracing studies".
