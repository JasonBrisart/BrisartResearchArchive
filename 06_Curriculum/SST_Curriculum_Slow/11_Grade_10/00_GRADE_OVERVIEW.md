# Grade 10 — Affective Weight and Persistence
**Grade 10** · Affective Weight and Persistence · **32 lessons of 50 minutes** · **Four quarters**

## What this year teaches

Students work the update rule of Simulation Synchronization Theory (SST Appendix B.1–B.2) by hand on invented records and use it to examine the manuscript's two claims about affect: that "emotionally intense or unexpected feedback carries greater weight and leads to stronger recalibration of the simulation engine" (SST 3.2), and that "Affective intensity governs simulation persistence" (SST Abstract). Quarter 1 turns the Grade 9 loop into arithmetic: symbols, compatible scales, one step and many, what α does, and what B.2 leaves to the implementer (the scale, the prediction function, missing rounds). Quarter 2 sets SST 3.2 against B.2's single α and finds the observation that tells them apart, the update ratio. Quarter 3 separates weighting from persistence, shows that B.2 has no term for what happens without feedback, and tests rival explanations for lasting change. Quarter 4 runs the rule backwards to estimate α, reads SST Appendix C.3 as an unexecuted proposal, meets the measurement problems underneath (circular definitions, coder disagreement), and ends with bounded conclusions, a model card, a practice final and the final.

Grade 10 sits between Grade 9 (reconstructing the loop with full notational support) and Grade 11 (stability, rigidity and context): students now handle multi-step calculations and rival rules with partial support and write their own bounded conclusions. The recurring case is Tavi, the new second-violin section leader of the invented Linden Park Youth Orchestra; homework and assessments use other invented cases.

## Scope and sources

SST is a proposed framework that has not been validated: its own Section 5.1 says it "has not yet been validated through direct neural tracing studies", and the experiments in its Appendix C are proposals with no reported results. This year's lessons use SST's rule and claims to teach calculation, modelling and careful reasoning about evidence; they illustrate ideas and do not show that SST is true or false. Every record is invented, nothing is collected from students, and no one is graded on agreeing with SST or on predicting correctly. The manuscript's clinical material is left to Grade 12 and above, where it is studied as claims with their testing status; this year SST Appendix C.3 is read for its design, its measures and the ending of its hypothesis, and the measure named in the first half of that hypothesis is referred to only as a sensitivity measure.

The source is *Simulation Synchronization Theory* (June 2025). Sections used:

| Section | Used for | Lessons |
|---|---|---|
| SST Abstract | The five-symbol list {S(t), R(t), E(t), F(t), A(t)}; the persistence claim; "confirmed, revised, or rejected" | 1, 8, 13, 17, 18, 20, 21, 23, 24 |
| SST 2.2 Real-Time Feedback Sampling | Sampling; "The system is especially sensitive to disconfirmatory feedback" | 7, 8 |
| SST 2.3 Prediction Error Detection | Where the mismatch sits; "This error signal is not purely cognitive" as a claim arithmetic cannot test | 1, 3, 9 |
| SST 3.1 Recursive Simulation Updating | Past experience enters the update | 19, 22 |
| SST 3.2 Affective Weighting of Feedback | The central weighting claim | 9–17, 21, 27–30 |
| SST 3.4 Temporal Integration of Role Feedback | Only the cumulative idea ("producing a temporally cumulative identity model") | 19 |
| SST 5.0 Limitations and Future Work; SST 5.1 Lack of Direct Neural Tracing | Status: "empirically grounded" against "has not yet been validated through direct neural tracing studies" | 1, 24, 26, 29, 30 |
| SST 5.2 Temporal Resolution Constraints | What a round-by-round record cannot reach | 28 |
| SST 5.3 Ambiguity in Subjective Valence | The manuscript's admission that intensity is not universal (with no coding rule anywhere in the manuscript, intensity is coded case by case); responses are "context-dependent and idiosyncratic" | 10, 15, 22, 28 |
| SST 5.4 Role of Memory and Narrative Coherence | "underrepresents the role of autobiographical memory in simulation persistence" | 20, 22 |
| SST 5.5 Boundary Conditions and Pathological States | The status sentence only | 4 |
| SST Appendix A: Defined Terms and Concepts | Affective Prediction Error; Emotional Salience Modulation | 1, 9, 17 |
| SST Appendix B.1 Core Loop Variables | The symbols; α as "Learning rate (affective sensitivity or emotional weighting factor)" | 1–3, 6, 11, 13, 25, 29–31 |
| SST Appendix B.2 Loop Dynamics | F̂_t = f(S_t); ε_t = F_t − F̂_t; S_{t+1} = S_t + α·ε_t | 2–8, 11–16, 18–23, 25, 29–31 |
| SST Appendix B.3 Stability Criterion | Read once, as what a finite table cannot show | 4 |
| SST Appendix C.3 Emotional Feedback Learning Rate Calibration | Hypothesis wording (Lesson 5); the proposed delta-rule fit (16); read in full as a proposal (25–27, 29, 30) | 5, 16, 25–27, 29, 30 |

Not used this year (later levels): SST 2.5, 3.3, 3.5, 4.1–4.7, 5.6, Appendix B.4, B.5, C.1, C.2, C.4, C.5.

**Source tensions taught**

| Tension | What the passages say | Taught in | Assessed in |
|---|---|---|---|
| 6 — notation | The Abstract lists {S(t), R(t), E(t), F(t), A(t)} with A(t) "Affective weight" and F(t) "Feedback valence"; Appendix B.1 uses S_t, F_t (feedback), F̂_t, ε_t, ΔS_t and α, with no crosswalk | Lessons 1, 13 | Q1 Quiz 1; Q1 Test 1; Q2 Test 5 |
| 8 — fixed α versus intensity weighting | SST 3.2 says intense or unexpected feedback "carries greater weight"; B.2 updates with a single α | Lesson 11 (main); 12, 13, 14, 16 | Q2 Quiz 3–4; Q2 Test 3, 5, 9; Q4 Test 2; Final 3, 4, 9 |
| 9 — evidence status | SST 5.0 "empirically grounded" against SST 5.1 "has not yet been validated through direct neural tracing studies"; Appendix C proposals with no results | Lesson 24; Lesson 26 (main) | Q3 Test 9; Q4 Quiz 2; Q4 Test 2; Final 9 |
| 10 — stability criterion | B.3 defines synchronization by a limit no finite record can show; SST 5.5 "has not yet been formally tested under conditions of identity disruption" | Lesson 4 only, briefly (Grade 11 teaches it fully) | Q1 Quiz 5 |

**Classroom conventions** (each labelled "classroom convention, not a manuscript value" wherever it is used)

| Code | Convention | Introduced |
|---|---|---|
| C1 | Warmth scale 0–10 for F_t and F̂_t; 5 is the neutral midpoint | Lesson 1 (used), Lesson 2 (scales examined) |
| C2 | A 1–5 star rating becomes 0–10 warmth by (stars − 1) × 2.5 | Lesson 2 |
| C3 | f(S) = S | Lesson 3 |
| C4 | α between 0 and 1; α = 0.5 in Quarter 1 unless a case states otherwise | Lesson 3 |
| C5 | Missing round: no update; S carries over | Lesson 7 |
| C6 | Intensity coded L or H from the delivery, separately from warmth | Lesson 10 |
| C7 | Intensity-weighted rule: α_L = 0.25, α_H = 0.75 in lesson cases; α_L = 0.2, α_H = 0.6 in records built for ratio work | Lesson 11 |
| C8 | Update ratio ΔS_t ÷ ε_t | Lesson 12 |
| C9 | Decay on no-feedback rounds: S_{t+1} = S_t − d·(S_t − B) | Lesson 20 |
| C10 | Confirm band \|ε_t\| ≤ 0.5 | Lesson 23 |
| C11 | Retention = (delayed S − baseline) ÷ (post-update S − baseline) | Lesson 21 |
| C12 | Volatility = mean absolute ΔS per round | Lesson 5 |
| C13 | Fit by sum of squared errors over a small declared α grid | Lesson 25 |

## Entry check

Grade 9 ([Grade 9 overview](../10_Grade_09/00_GRADE_OVERVIEW.md)) should have secured: (a) the five components of SST 2.1–2.5 in order (engine, sampling, error detection, recalibration, stabilization); (b) ε = F − F̂ for one pair on a shared scale; (c) that the manuscript's status statements differ (5.0 against 5.1).

Quick check, run as the Opening Problem of [Lesson 1](Q1/Lesson_01_Reading_The_Update_Symbols.md) (7 minutes, not scored): *An invented character, Edda, expects warmth 6 from her swimming club after a race and gets warmth 4. Compute the error. Name the SST 2.x component in which the manuscript places this mismatch. Name one thing SST 5.1 says has not been done.* Answers: −2; SST 2.3 Prediction Error Detection; validation through direct neural tracing studies.

Where to reteach: if (b) fails, run [Reteaching routine M1](Student_Activities/Reteaching.md) before Lesson 3; if (a) or (c) fails, keep the Grade 9 component list beside the Lesson 1 symbol map, and return to SST 5.1 in Lessons 24 and 26.

## The year

| Quarter | Title | Question | Lessons | Guide |
|---|---|---|---|---|
| 1 | The Update Rule by Hand | What does B.2 compute, and what does it leave to whoever uses it? | 1–8 | [Quarter 1 guide](Q1/00_QUARTER_GUIDE.md) |
| 2 | Weighting: SST 3.2 against a Single α | Does some feedback receive greater weight, and how could a record show it? | 9–16 | [Quarter 2 guide](Q2/00_QUARTER_GUIDE.md) |
| 3 | Persistence: Does an Update Last? | What would it take to show that affect governs persistence, and can B.2 express it? | 17–24 | [Quarter 3 guide](Q3/00_QUARTER_GUIDE.md) |
| 4 | Estimating the Weight and Bounding the Conclusion | What can an estimate of α show, and what may be concluded? | 25–32 | [Quarter 4 guide](Q4/00_QUARTER_GUIDE.md) |

## Every lesson

| Lesson | Question | Quarter |
|---|---|---|
| [1 — Reading the Update Symbols](Q1/Lesson_01_Reading_The_Update_Symbols.md) | What does each symbol in Appendix B stand for, and how does it line up with the Abstract's list? | 1 |
| [2 — Scales Before Subtraction](Q1/Lesson_02_Scales_Before_Subtraction.md) | When can a predicted and an observed score be subtracted? | 1 |
| [3 — One Step with Alpha](Q1/Lesson_03_One_Step_With_Alpha.md) | What does α do to a single update? | 1 |
| [4 — Iterating the Loop](Q1/Lesson_04_Iterating_The_Loop.md) | What happens to the error when the same feedback keeps arriving? | 1 |
| [5 — Small Alpha, Large Alpha](Q1/Lesson_05_Small_Alpha_Large_Alpha.md) | How does the size of α change a path through mixed feedback? | 1 |
| [6 — The Unstated Prediction Function](Q1/Lesson_06_The_Unstated_Prediction_Function.md) | Does the same state always produce the same error? | 1 |
| [7 — Missing Feedback Is Not Zero](Q1/Lesson_07_Missing_Feedback_Is_Not_Zero.md) | What should the model do in a round where nothing was sampled? | 1 |
| [8 — Signed Error Is Not Valence](Q1/Lesson_08_Signed_Error_Is_Not_Valence.md) | Does a negative error mean unfavorable feedback? | 1 |
| [9 — What Section 3.2 Claims](Q2/Lesson_09_What_Section_3_2_Claims.md) | What exactly does SST 3.2 commit to? | 2 |
| [10 — Intensity, Valence and Surprise](Q2/Lesson_10_Intensity_Valence_And_Surprise.md) | Are these three properties of feedback really separate? | 2 |
| [11 — One Alpha or Many](Q2/Lesson_11_One_Alpha_Or_Many.md) | Do a fixed-α rule and an intensity-weighted rule give the same path? | 2 |
| [12 — Bigger Change or Bigger Weight?](Q2/Lesson_12_Bigger_Change_Or_Bigger_Weight.md) | When a surprising round changes the state more, has it received more weight? | 2 |
| [13 — Writing a Weighted Rule](Q2/Lesson_13_Writing_A_Weighted_Rule.md) | How could B.2 be rewritten to say what 3.2 says? | 2 |
| [14 — Two Rules, One Record](Q2/Lesson_14_Two_Rules_One_Record.md) | Which rule better fits a recorded set of updates? | 2 |
| [15 — Separating Intensity from Source](Q2/Lesson_15_Separating_Intensity_From_Source.md) | How would a record have to be built to tell intensity from source? | 2 |
| [16 — Same Rule, Different Story](Q2/Lesson_16_Same_Rule_Different_Story.md) | If the delta rule fits, what has been shown about SST? | 2 |
| [17 — Two Jobs for Affect](Q3/Lesson_17_Two_Jobs_For_Affect.md) | Is "affect weights the update" the same claim as "affect governs persistence"? | 3 |
| [18 — Persistence Needs a Later Measurement](Q3/Lesson_18_Persistence_Needs_A_Later_Measurement.md) | What does B.2 predict when the feedback stops? | 3 |
| [19 — Unrolling the Update](Q3/Lesson_19_Unrolling_The_Update.md) | How much of the current state comes from each past round? | 3 |
| [20 — Adding a Decay Term](Q3/Lesson_20_Adding_A_Decay_Term.md) | What does adding persistence to the model buy, and what does it cost? | 3 |
| [21 — Intensity or Repetition?](Q3/Lesson_21_Intensity_Or_Repetition.md) | When a change lasts, was it the intensity or the number of times? | 3 |
| [22 — Same State, Different History](Q3/Lesson_22_Same_State_Different_History.md) | Can two simulations with the same number respond differently? | 3 |
| [23 — Confirmed, Revised or Rejected](Q3/Lesson_23_Confirmed_Revised_Or_Rejected.md) | Can B.2 produce the three outcomes the Abstract names? | 3 |
| [24 — Revising Overclaims about Persistence](Q3/Lesson_24_Revising_Overclaims_About_Persistence.md) | What may be said about persistence from what we have? | 3 |
| [25 — Estimating Alpha from a Record](Q4/Lesson_25_Estimating_Alpha_From_A_Record.md) | Given recorded states and feedback, which α fits best? | 4 |
| [26 — Reading C.3 as a Proposal](Q4/Lesson_26_Reading_C3_As_A_Proposal.md) | What would C.3 show if it were run, and what has it shown? | 4 |
| [27 — Circular Definitions of Intensity](Q4/Lesson_27_Circular_Definitions_Of_Intensity.md) | How can intensity be measured without assuming the result? | 4 |
| [28 — Two Coders, Two Answers](Q4/Lesson_28_Two_Coders_Two_Answers.md) | What happens to the weighting result when coders disagree about intensity? | 4 |
| [29 — Bounded Conclusions from a Study Report](Q4/Lesson_29_Bounded_Conclusions_From_A_Study_Report.md) | What may a report of fitted α values conclude? | 4 |
| [30 — Building a Model Card](Q4/Lesson_30_Building_A_Model_Card.md) | What must be declared for someone else to check our model? | 4 |
| [31 — Practice Final](Q4/Lesson_31_Practice_Final.md) | Which kinds of reasoning does the final ask for, and how are marks earned? | 4 |
| [32 — Final Examination](Q4/Lesson_32_Final_Examination.md) | Can students carry out each kind of reasoning the year taught, on new cases? | 4 |

Every lesson has a printout and a homework (about 25 minutes, 5 points) in its quarter's `Printouts/` and `Homework/` folders.

## Assessments

| Assessment | When | Length | Points | Paper | Key or rubric |
|---|---|---|---|---|---|
| Q1 Quiz | After Lesson 4 | 15 minutes | 20 | [Q1 Quiz](Q1/Quiz/Q1_Quiz.md) | [Key](Q1/Quiz/Q1_Quiz_KEY.md) |
| Q1 Test | After Lesson 8 | 50 minutes | 46 | [Q1 Test](Q1/Test/Q1_Test.md) | [Key](Q1/Test/Q1_Test_KEY.md) |
| Q1 Project — The Film Club Casebook | Set Lesson 1, due after Lesson 8 | Outside class | 25 | [Project](Q1/Project/Q1_Project.md) | [Rubric](Q1/Project/Q1_Project_RUBRIC.md) |
| Q2 Quiz | After Lesson 12 | 15 minutes | 20 | [Q2 Quiz](Q2/Quiz/Q2_Quiz.md) | [Key](Q2/Quiz/Q2_Quiz_KEY.md) |
| Q2 Test | After Lesson 16 | 50 minutes | 46 | [Q2 Test](Q2/Test/Q2_Test.md) | [Key](Q2/Test/Q2_Test_KEY.md) |
| Q2 Project — Ines and the Harbour Juniors: Which Rule Fits? | Set Lesson 9, due after Lesson 16 | Outside class | 25 | [Project](Q2/Project/Q2_Project.md) | [Rubric](Q2/Project/Q2_Project_RUBRIC.md) |
| Q3 Quiz | After Lesson 20 | 15 minutes | 20 | [Q3 Quiz](Q3/Quiz/Q3_Quiz.md) | [Key](Q3/Quiz/Q3_Quiz_KEY.md) |
| Q3 Test | After Lesson 24 | 50 minutes | 46 | [Q3 Test](Q3/Test/Q3_Test.md) | [Key](Q3/Test/Q3_Test_KEY.md) |
| Q3 Project — A Persistence Audit | Set Lesson 17, due after Lesson 24 | Outside class | 25 | [Project](Q3/Project/Q3_Project.md) | [Rubric](Q3/Project/Q3_Project_RUBRIC.md) |
| Q4 Quiz | After Lesson 28 | 15 minutes | 20 | [Q4 Quiz](Q4/Quiz/Q4_Quiz.md) | [Key](Q4/Quiz/Q4_Quiz_KEY.md) |
| Q4 Test | After Lesson 30, in its own period | 50 minutes | 46 | [Q4 Test](Q4/Test/Q4_Test.md) | [Key](Q4/Test/Q4_Test_KEY.md) |
| Q4 Project — Model Card for a Weighted Update | Set Lesson 25, due after Lesson 30 | Outside class | 25 | [Project](Q4/Project/Q4_Project.md) | [Rubric](Q4/Project/Q4_Project_RUBRIC.md) |
| Final Examination | Lesson 32 (Lesson 31 is the practice final) | 50 minutes | 50 | [Final](Final/Final_Exam.md) | [Key](Final/Final_Exam_KEY.md) |

Each quiz and test sits in its own period. Student activities: [guide](Student_Activities/00_ACTIVITY_GUIDE.md) · [Practice Sets](Student_Activities/Practice_Sets.md) · [Reteaching routines M1–M8](Student_Activities/Reteaching.md) · [Extension](Student_Activities/Extension.md) · [Vocabulary](Student_Activities/Vocabulary.md) · [Portfolio Guide](Student_Activities/Portfolio_Guide.md).

## Vocabulary

| Term | Definition (as taught) | Lesson |
|---|---|---|
| simulation state (S_t) | the number that stands for the internal identity simulation at round t in a classroom model; B.1 calls S_t "Internal identity simulation at time t". | 1 |
| observed feedback (F_t) | the feedback actually recorded at round t, on the case's declared scale. | 1 |
| predicted feedback (F̂_t, read "F-hat") | the feedback the simulation expects at round t, produced from S_t by the predictive function. | 1 |
| prediction error (ε_t) | observed minus predicted feedback at round t: ε_t = F_t − F̂_t. | 1 |
| compatible scales | two quantities are on compatible scales when they use the same units, range and direction, so subtracting them is meaningful. | 2 |
| reverse-coded scale | a scale on which a higher number means less of the quantity of interest (for example a "coldness" scale used for warmth). | 2 |
| learning rate (α) | the number in B.2 that sets what fraction of the error is added to the state; B.1 describes it as "Learning rate (affective sensitivity or emotional weighting factor)". | 3 |
| update (ΔS_t) | the change made to the state at round t: ΔS_t = α·ε_t. | 3 |
| iteration | one pass through predict, compare and update, carrying the new state into the next round. | 4 |
| volatility | mean absolute update per round over a declared stretch of rounds (classroom convention C12, not a manuscript value). | 5 |
| predictive function (f) | the rule that turns the state S_t into predicted feedback F̂_t; B.2 names it but does not specify it. | 6 |
| missing round | a round in which no feedback was sampled; it is not the same as feedback of 0 or an error of 0. | 7 |
| valence | whether feedback is favorable or unfavorable: on the warmth scale, above 5 favorable, below 5 unfavorable, 5 neutral (classroom convention C1, not a manuscript value). | 8 |
| disconfirmatory feedback | feedback that does not match the prediction, in either direction (non-zero error); the term is from SST 2.2. | 8 |
| emotional salience modulation | Appendix A's term: "The weighting of feedback based on emotional intensity." | 9 |
| intensity | how strongly feedback is delivered, coded L (low) or H (high) from the case description, separately from its valence (classroom convention C6, not a manuscript value). | 10 |
| surprise | the size of the error regardless of sign: \|ε_t\|. | 10 |
| fixed-α rule | the B.2 update with one α used on every round. | 11 |
| intensity-weighted rule | a classroom model of SST 3.2 in which α depends on the round's intensity code (convention C7). | 11 |
| update ratio | ΔS_t ÷ ε_t for one round: the weight the round actually received (classroom convention C8, not a manuscript value). | 12 |
| confound | a second difference between conditions that could produce the same pattern as the one being tested. | 15 |
| delta rule | any update of the form new estimate = old estimate + rate × (observed − predicted); C.3's proposed measures include fitting a delta-rule learning model to estimate each participant's α (paraphrased). | 16 |
| persistence | whether an update is still present at a declared later measurement, with the interval and what happened during it stated. | 17 |
| immediate measure / delayed measure | an immediate measure is the state taken right after the update; a delayed measure is the state taken at the declared later point. | 18 |
| retention interval | the declared stretch of rounds between an update and the later measurement of it. | 18 |
| recency weight | the share of the current state contributed by one past feedback value when the update is unrolled. | 19 |
| baseline / decay term | the baseline B is the declared level the state drifts toward; a decay term is an added part of a classroom model that moves the state back toward a declared baseline on rounds with no feedback (convention C9). | 20 |
| retention | (delayed S − baseline) ÷ (post-update S − baseline) (convention C11): the share of the change still present at the delayed measure. | 21 |
| rival explanation | a different account that would produce the same observed pattern. | 21 |
| state sufficiency | the assumption, built into B.2, that the current S_t alone fixes the next update; history matters only through S_t. | 22 |
| confirm band | the declared error size within which a round counts as "confirmed" (convention C10). | 23 |
| overclaim | a conclusion that goes beyond what its record, or the manuscript's own testing status, can support. | 24 |
| sum of squared errors (SSE) | the total of (recorded − model-predicted)² over the rounds used to compare models. | 25 |
| grid search | trying a short declared list of parameter values and keeping the one with the smallest SSE. | 25 |
| construct / indicator | a construct is the thing a claim is about (for example the simulation state); an indicator is a recorded measurement proposed to track it. | 27 |
| circular definition | defining a proposed cause by the outcome it is supposed to explain, so the claim cannot fail. | 27 |
| inter-rater agreement | the share of items on which two coders give the same code. | 28 |
| model card | a one-page declaration of a classroom model: rule, conventions, source sections, tensions, what it can and cannot show. | 30 |

"Bounded conclusion" is used with its Grade 9 meaning: a conclusion that states what the record supports, what it does not, and the next observation that would decide.

## Predicted misconceptions

| # | Misconception | Why it happens | Where the lessons address it | Reteaching |
|---|---|---|---|---|
| M1 | A negative error means unkind or unfavorable feedback. | "Negative" is read as an evaluation; Grade 9 cases often paired mismatches with disappointment. | Lesson 8 (valence × sign grid), also Lesson 2 | [M1](Student_Activities/Reteaching.md) — four choir cards, warm/cold × above/below the prediction |
| M2 | A round with no feedback counts as feedback 0 or as error 0. | Blank cells get filled with 0 in spreadsheets; B.2 runs "At each time step t". | Lesson 7 (one record, three readings) | M2 — a football record with a rained-off session, run three ways |
| M3 | SST gives α a value, or α is a fact about a person. | B.1 names α; C.3 proposes estimating α for individuals. | Lessons 3, 25, 26 | M3 — find the number in B.1–B.2; two records fit by different α |
| M4 | "Unexpected feedback weighs more" is shown whenever a big error produces a big change. | Under a fixed α the change already grows with the error. | Lesson 12 (update ratio) | M4 — ε 2 and 6 at α 0.35; ratios equal |
| M5 | Intensity, valence and surprise are the same thing. | Everyday words ("strong reaction") blend them. | Lesson 10 (three independent codes) | M5 — six school-radio cards, including a mild-but-surprising and an intense-but-expected card |
| M6 | If the delta rule fits the record, SST is confirmed. | Fit feels like proof; the rule is printed in SST's appendix. | Lessons 16, 26, 29 | M6 — the same numbers told as a weather app |
| M7 | A change right after feedback shows the change persists. | Immediate and delayed measures are rarely separated in cases. | Lesson 18 (immediate versus delayed measure), Lesson 17 | M7 — a chess-club record with and without a delayed measure |
| M8 | A shrinking error table shows the simulation is "synchronized". | B.3's limit is read as "small after a few rows". | Lesson 4 | M8 — extend a halving table two rows and reread B.3 |

## Exit outcomes

By the end of the year a student can, without a template (these feed [Grade 11, Stability, Rigidity, and Context](../12_Grade_11/00_GRADE_OVERVIEW.md)):

1. Compute and iterate the B.2 update on an invented record under declared conventions, including missing rounds, and explain each convention used.
2. State SST 3.2 and the B.1/B.2 description of α word for word with sections, and show with numbers how a fixed-α rule and an intensity-weighted rule diverge on the same record.
3. Use the update ratio ΔS ÷ ε to decide whether a record shows greater weight or only bigger change, and name a confound that could produce the same pattern.
4. Distinguish an immediate update from persistence, and show that B.2 has no term for persistence without feedback.
5. Estimate α from an invented record and explain why a good delta-rule fit does not show SST's mechanism, its neural claims, or anything about a real person.
6. Write a bounded conclusion that cites SST 5.0/5.1 and the status of Appendix C accurately.
