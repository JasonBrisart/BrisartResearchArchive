# Lesson 1 — Reading the Update Symbols
**Grade 10** · Affective Weight and Persistence · **Quarter 1** · **50 minutes**

| | |
|---|---|
| **Question** | What does each symbol in Appendix B stand for, and how does it line up with the Abstract's list? |
| **By the end** | Students label S_t, F_t, F̂_t and ε_t for a rehearsal described in words, compute ε_t = F_t − F̂_t, and mark in a crosswalk table which Abstract symbols the manuscript pairs with Appendix B symbols (none) and which pairings are a reader's guess. |
| **Source** | SST Abstract; SST Appendix B.1 Core Loop Variables; Appendix A: Defined Terms and Concepts (Affective Prediction Error); SST 2.3 Prediction Error Detection (entry check only) |
| **Before** | [Grade 9, Lesson 32 — Final Assessment](../../10_Grade_09/Q4/Lesson_32_Final_Assessment.md) |
| **After** | [Lesson 2 — Scales Before Subtraction](Lesson_02_Scales_Before_Subtraction.md) |
| **Student material** | [Printout](Printouts/Lesson_01_Printout.md) · [Homework](Homework/Lesson_01_Homework.md) · [Q1 Project — The Film Club Casebook](Project/Q1_Project.md) (set today) |
| **Materials** | Printout (entry check, B.1 symbol list, Tavi round cards 1–3, symbol map, crosswalk table, exit ticket); the Abstract's symbol sentence and the B.1 list written on the board in two columns; one copy of the Q1 Project sheet per student |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

This year is about two claims SST makes about affect, and both are stated in symbols the students will compute with. Before anyone computes, they must know what each symbol names, and they must notice that the manuscript gives two different symbol lists that it never connects.

**The Appendix B symbols.** SST Appendix B.1 lists six symbols. S_t is "Internal identity simulation at time t". F_t is "External emotional feedback sampled at time t". F̂_t (read "F-hat") is "Predicted emotional feedback at time t". ε_t (epsilon) is "Affective prediction error at time t", computed as ε_t = F_t − F̂_t. ΔS_t (delta S) is "Update to the simulation at time t, based on error signal". α (alpha) is "Learning rate (affective sensitivity or emotional weighting factor)". Appendix A defines Affective Prediction Error in words: "The discrepancy between predicted and observed emotional responses during social interaction." Students meet four of these in use today (S_t, F_t, F̂_t, ε_t); ΔS_t and α are read today and used from Lesson 3.

Definitions used all year:
- **simulation state (S_t)**: the number that stands for the internal identity simulation at round t in a classroom model; B.1 calls S_t "Internal identity simulation at time t".
- **observed feedback (F_t)**: the feedback actually recorded at round t, on the case's declared scale.
- **predicted feedback (F̂_t, read "F-hat")**: the feedback the simulation expects at round t, produced from S_t by the predictive function.
- **prediction error (ε_t)**: observed minus predicted feedback at round t: ε_t = F_t − F̂_t.

S_t and F̂_t are different things. S_t is the simulation; F̂_t is what the simulation predicts. Appendix B.2 links them with a function f that it does not specify (Lesson 3 adopts a simple classroom choice; Lesson 6 examines that gap). Today the cases describe the simulation in words and give the prediction as a number, so students see the two apart before they are collapsed.

The numbers in today's cases sit on a 0–10 warmth scale (0 = coldest, 10 = warmest): classroom convention C1, not a manuscript value. B.1 gives no scale. Lesson 2 examines why a shared scale is needed before subtraction.

**The Abstract's symbols.** The SST Abstract introduces "a symbolic loop model", the list {S(t), R(t), E(t), F(t), A(t)}, "representing Simulation, Role, Environmental feedback, Feedback valence, and Affective weight." Sections 2.1–2.5 give a third five-part list as headings: Affective Simulation Engine, Real-Time Feedback Sampling, Prediction Error Detection, Role Recalibration, Synchronization Stabilization.

**The source tension (tension 6).** The manuscript never says how the Abstract's symbols map onto Appendix B's. Some pairings look natural but are not stated; one looks natural and is probably wrong:
- F appears in both lists with different meanings: "Feedback valence" in the Abstract, "External emotional feedback" in B.1.
- The Abstract's E(t) "Environmental feedback" is closer in meaning to B.1's F_t than the Abstract's F(t) is.
- The Abstract's A(t) "Affective weight" sounds like B.1's α "(affective sensitivity or emotional weighting factor)", but A(t) carries a time index and α does not. If they were the same thing, the weight could change from round to round; B.2 as written uses one α. Quarter 2 builds on exactly this difference.
- R(t) "Role" has no B.1 symbol. F̂_t, ε_t and ΔS_t have no Abstract symbol.

The lesson exists to prevent one misunderstanding: **reading the same letter as the same quantity.** A student who writes "F = 4" without saying which F has made a claim the manuscript does not support. From today, every symbol a student writes refers to the B.1 list unless they say otherwise.

## Opening Problem (7 minutes)

Entry check (not scored; it tells you what Grade 9 secured). Put on the board and printout:

> An invented character, Edda, expects warmth 6 from her swimming club after a race and gets warmth 4. (a) Compute the error. (b) Name the SST 2.x component in which the manuscript places this mismatch. (c) Name one thing SST 5.1 says has not been done.

Students answer alone for 3 minutes, then compare with a neighbour.

Answers: (a) 4 − 6 = −2. (b) SST 2.3 Prediction Error Detection. (c) SST 5.1 says the model "has not yet been validated through direct neural tracing studies".

What to do with what you see:
- *+2* (prediction minus observation): the order is observed minus predicted; the sign is not optional. Note it and come back in the worked example. If many make this error, run Reteaching routine M1 before Lesson 3.
- *Names 2.4 Role Recalibration for (b)*: 2.4 is what happens after the mismatch. Ask which heading names the mismatch itself.
- *For (c) writes "SST is not proven" or nothing*: show 5.1's sentence; Lesson 24 and Lesson 26 return to it. If (a) is secure but (b) or (c) fail, keep the 2.1–2.5 list beside today's symbol map.

Close the problem: "You computed −2. Today we find out what Appendix B calls each of those numbers, and whether the Abstract calls them the same thing."

## Mini-Lesson (11 minutes)

Script (teacher's voice, short):

"Appendix B.1 gives six symbols. Read them with me." Read the B.1 list aloud from the printout, word for word. "Four of them describe one moment: the simulation, the feedback the simulation expects, the feedback that actually arrives, and the gap between those two. Two of them describe change: the update, and the learning rate that sets its size. We use the first four today."

"Notice the subtraction order: ε_t = F_t − F̂_t. Observed minus predicted. A positive error means the feedback came in above the prediction; a negative error means below."

"Now the Abstract." Point to the second board column. "Five symbols: S(t), R(t), E(t), F(t), A(t), for Simulation, Role, Environmental feedback, Feedback valence, Affective weight. Same document, different list. Does the text tell us which goes with which?" Pause. Then: "No. Not once. Today we test each pairing and record whether the text states it."

### Worked example

Tavi round 1 (printout card 1). Tavi is the new second-violin section leader in the invented Linden Park Youth Orchestra. Before the first sectional rehearsal, Tavi pictures the section as friendly but reserved and expects a warm welcome: 6 on the warmth scale (C1, classroom convention). The section's recorded response is cool: 4.

| Symbol | B.1 description | In this round |
|---|---|---|
| S_1 | "Internal identity simulation at time t" | Tavi's picture of the section as friendly but reserved (described in words; no number yet) |
| F̂_1 | "Predicted emotional feedback at time t" | 6 |
| F_1 | "External emotional feedback sampled at time t" | 4 |
| ε_1 | "Affective prediction error at time t" | F_1 − F̂_1 = 4 − 6 = −2 |

Stated answer: ε_1 = −2. The feedback came in 2 points below the prediction. Point out that S_1 and F̂_1 are filled in differently: one is a simulation described in words, the other is the number it predicts.

### Non-example

A student writes for the same round: *F(t) = 4, so the feedback valence was 4, and A(t) = α.*

Why it is not right: "F(t)" is the Abstract's symbol, and the Abstract defines it as "Feedback valence", which is a quality of feedback (favorable or unfavorable), not the recorded warmth value. The recorded value 4 is B.1's F_t. The second claim, A(t) = α, is a pairing the manuscript never states; worse, A(t) has a time index and α does not. Both sentences take a shared letter or a shared word as proof of a shared meaning.

## Workshop (20 minutes)

### Guided practice

Tavi round 2 (printout card 2), done together, 8 minutes. *At the second rehearsal Tavi now pictures the section as cautious and expects lukewarm feedback, 5 (C1, classroom convention). The section responds warmly: 7.*

Students fill the symbol map with you, using the sentence starters on the printout:
- "S_2 is … (in words)."
- "F̂_2 = … because the simulation predicts …"
- "F_2 = … because the recorded response is …"
- "ε_2 = F_2 − F̂_2 = … − … = …"

Answer: S_2 = Tavi's picture of a cautious section; F̂_2 = 5; F_2 = 7; ε_2 = 7 − 5 = +2. The feedback came in above the prediction.

Then the crosswalk table (printout), first two rows together:

| Abstract symbol (Abstract word) | B.1 symbol that might pair with it | Does the manuscript state the pairing? | Reason for the pairing / reason against |
|---|---|---|---|
| S(t) (Simulation) | S_t | No | For: same letter, both name the simulation. Against: nothing in the text says so; plausible but unstated. |
| F(t) (Feedback valence) | F_t? | No | For: same letter. Against: valence is a quality (favorable or unfavorable); F_t is the recorded feedback itself. |

### Independent application

Students complete, alone (10 minutes):

1. Tavi round 3 (printout card 3): *Tavi pictures the section as settled and expects 7; the recorded response is 7.* Fill the symbol map. **Expected:** S_3 = picture of a settled section; F̂_3 = 7; F_3 = 7; ε_3 = 0.
2. The remaining crosswalk rows. **Expected:**

| Abstract symbol | Possible B.1 partner | Stated? | Reason for / against |
|---|---|---|---|
| R(t) (Role) | none | No | B.1 has no role symbol; role could only enter through S_t, and the text does not say so. |
| E(t) (Environmental feedback) | F_t | No | For: "Environmental feedback" and "External emotional feedback" are close in meaning. Against: different letters; unstated. |
| A(t) (Affective weight) | α | No | For: B.1 describes α as an "emotional weighting factor". Against: A(t) is indexed by time, α is not; unstated. |
| none | F̂_t, ε_t, ΔS_t | — | These B.1 symbols have no Abstract partner. |

Accept "possibly S_t" for R(t) if the student marks it as unstated and gives a reason. The scored point is the "Stated?" column: every row is No.

Collect the crosswalk tables at the end of the Workshop; they show you who still equates letters.

## Discussion (8 minutes)

1. *The Abstract's A(t) carries a t. B.1's α does not. If they were the same quantity, what would that mean for the update rule?*

   *Expected reasoning:* If the weight can differ at each t, the update could weigh some rounds more than others; B.2 as written uses one α for every round, so either they differ or B.2 leaves something out.

   *Common wrong answer:* "The t is just decoration."

   *Response:* Ask what S(t) without its t would mean (one simulation for all time). The index is content. Tell students Quarter 2 is built on this question.

2. *Why does it matter which F you mean when you write F = 4?*

   *Expected reasoning:* B.1's F_t is the feedback value; the Abstract's F(t) is its valence. A sentence about one is not a sentence about the other, and Lesson 8 shows a favorable feedback can still have a negative error.

   *Common wrong answer:* "They are the same because both are feedback."

   *Response:* Point to the two definitions side by side; the word "valence" is a property, not a value.

3. *Appendix A says the affective prediction error is 'the primary updating signal' for the simulation. What does today's arithmetic show about that claim?*

   *Expected reasoning:* The arithmetic only computes a difference between two numbers we supplied; it shows nothing about what drives a real simulation.

   *Common wrong answer:* "It proves the error drives updating."

   *Response:* We chose both numbers; a subtraction cannot test a claim about a mind.

## Exit and Close (4 minutes)

**Exit ticket**
1. Tavi pictures the section as hostile and expects 3; the section responds with warmth 8. Write F̂, F and ε.
2. Copy B.1's description of α exactly.
3. Give one reason F_t in B.1 cannot be assumed to be the Abstract's F(t).

**Answers**
1. F̂ = 3, F = 8, ε = 8 − 3 = +5.
2. "Learning rate (affective sensitivity or emotional weighting factor)".
3. The Abstract defines F(t) as "Feedback valence", a quality of feedback; B.1 defines F_t as "External emotional feedback sampled at time t", the feedback itself. The manuscript states no pairing. (Either reason earns the point.)

Closing sentence: "We subtracted 6 from 4 without asking whether the two numbers were on the same scale. Next lesson, a prediction arrives in stars and the feedback in warmth points, and we find out what subtraction needs."

Hand out the Q1 Project, *The Film Club Casebook*. Students read the task tonight; the record is computed over the quarter as each skill is taught.

## Support and extension

**Support.** Give students who mix up S_t and F̂_t a two-colour card: S_t in words on one side ("what Tavi pictures"), F̂_t as a number on the other ("what that picture predicts"). For the subtraction, write "observed − predicted" above every ε cell until the order is automatic. For the crosswalk, let students fill only the "Stated?" column first (all No) and then give one reason per row.

**Extension.** The 2.1–2.5 headings are a third list. Ask students to try a three-way crosswalk: which heading would each B.2 step (prediction, error calculation, update) sit under, and which heading (2.5 Synchronization Stabilization) has no B.2 step at all? Expected: prediction under 2.1, F_t sampling under 2.2, error under 2.3, update under 2.4; 2.5 corresponds to nothing in B.2 (it is closest to B.3, which Lesson 4 reads). Every placement is the student's reading; the manuscript states none.

## Homework notes

[Homework 1](Homework/Lesson_01_Homework.md) uses Mei on an invented robotics team. 5 points.

- **Task 1 (2 points).** Mei pictures her team as keen on demos and expects warmth 8 for her demonstration; recorded response 5. S_1 = Mei's picture (in words) (0.5); F̂_1 = 8 (0.5); F_1 = 5 (0.5); ε_1 = 5 − 8 = −3 (0.5). Accept any wording for S_1 that describes the simulation, not a number.
- **Task 2 (1 point).** Second demo: ε_2 = 6 − 3 = +3 (0.5); the feedback came in above the prediction (0.5). A student who writes −3 has reversed the order: 0 for the calculation, but award the 0.5 for "above" if it is consistent with F_2 > F̂_2.
- **Task 3 (2 points).** A teammate's note says the −3 is the Abstract's E(t) *because error and E both start with e*, and that ΔS_t is the Abstract's R(t), *the role change*. Problem 1 (1 point: 0.5 problem, 0.5 section): the Abstract's E(t) stands for Environmental feedback (the Abstract's word), not error; the −3 is B.1's ε_t, "Affective prediction error at time t", and ε_t has no Abstract partner. Problem 2 (1 point: 0.5 problem, 0.5 section): ΔS_t has no Abstract partner, and the Abstract's R(t), Role, has no B.1 symbol; B.1 describes ΔS_t as "Update to the simulation at time t, based on error signal", which says nothing about role. Accept *the manuscript states no crosswalk* for either point if it names the specific symbols. Sections: Problem 1 rests on the Abstract (E(t), Environmental feedback) and B.1 (ε_t); Problem 2 rests on the Abstract (R(t), Role) and B.1 (ΔS_t). Award the section half-point for either section named, provided the problem itself is correctly identified. A student who adds that E(t) is closer in meaning to F_t than to ε_t is right but earns no extra point (the note is not about F_t).
