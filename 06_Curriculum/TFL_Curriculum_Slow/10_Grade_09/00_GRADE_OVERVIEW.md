# Grade 9 — The Formal System
**Grade 9** · The Formal System · **32 lessons of 50 minutes** · **Four quarters**

## What this year teaches

Grade 9 is the year students read TFL's formal statements as written. They learn exactly which declared variables enter integration — `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` — and which one governs persistence instead: "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5). Because the Core gives no numbers, they build a clearly labelled classroom model of the relation (weights, a threshold, a release rule with rounding, a fading rate), compute with it and trace it across cycles. The year's real skill is keeping three things apart in writing: what the Core commits to, what the classroom model adds, and what neither says.

- **Quarter 1 — The relation and its classroom model.** The declared set and the belief prior; the integration relation read exactly, with `E(t)` deliberately absent and one Core 2.1 sentence saying otherwise (source tension 1); a weighted-sum classroom model; contributions and dominance; conditional determinism as a property of the model, not a manuscript claim; why one record cannot fix the weights.
- **Quarter 2 — Closure and the trace.** Variable closure in both editions; absorbing proposed factors; what a free extra variable costs in testability; whether the boundary conditions are principled; multi-cycle traces with rules T1–T3, finding broken rules, following carried errors, and writing bounded conclusions.
- **Quarter 3 — Parameters and what the relation does not say.** The Core's five controllable dimensions audited against the model; a fading rule; what an empirical translation would need (Core 4.4) without a fixed scheme (Core 4.6); report versus choices (Core 5.1, 5.2) and the editions' wording (source tension 3); routing questions; denial, scope exclusion and silence; estimating a cooling constant, then the classroom weights from two records.
- **Quarter 4 — Structural argument.** A five-part argument about a proposed change (Core 4.6, 3.4); steelmanning; judging arguments with conclusions hidden; answering a challenge; the whole system on one page; transfer to a new case; then the practice final and the final.

The recurring setting is Harbour Town, an invented ferry port, with Tamsin waiting at Pier 3 for the 8:05 ferry; side settings are Kestrel Valley, a lighthouse and Gull Point hut. Every character is invented.

## Scope and sources

TFL is an unvalidated proposal. The lessons use invented cases to illustrate its formal structure; nobody is graded on agreeing with it or on a prediction coming out right, no task asks students about themselves, and no number in this course is a manuscript value unless it is quoted with a section.

**Manuscripts.** The Temporal Feedback Loop Core Edition (cited as Core x.y) is the authority. The Exploratory Edition (Exploratory x.y) is taught in Lessons 9 (3.6), 20 (5.0) and 22 (4.3). Those passages reappear where the lessons are recalled: the Lesson 29 extension (an "Exploratory Edition only" band, for example 4.3), the Q2 Quiz key's item 1 (3.6 among the closure sources), Q3 Test item 4 (Exploratory 5.0 set against Core 5.1) and item 6 (Exploratory 4.3 reported beside Core 5.4), Q4 Test item 5 (an Exploratory 4.3 sentence misattributed to the Core, to be corrected) and the Final key's item 5 (3.6 as an accepted closure citation). Every use is worded as "the Exploratory Edition claims/says…".

| Quarter | Sections used | Why |
|---|---|---|
| Q1 | Core 2.1 Core Variables (list, both tables), 2.2 Loop Structure, 2.3 Affective Salience as Gain Control, 2.4 Belief as Structural Prior, 2.5 Core Integration and Persistence Structure; 4.6 Scope of Empirical Specification ("parameter values", "coding labels"); 5.4 Scope and Interpretive Limits (agency and volition); 5.3 and 6.1 as background | The declared set, the integration relation and its "notational summary" status, the persistence rule, "relative integration weights" without values |
| Q2 | Core Abstract, 1.0 Introduction (fourth commitment, "unspecified latent stages"), 2.1, 2.2, 2.3, 2.4, 2.5, 3.1 Stability, Recurrence, and Escalation, 3.4 Variable Closure and Boundary Conditions, 4.6, 5.4, 6.1 Closing Statement ("falsifiable"); Exploratory 3.6 Variable Closure and Boundary Conditions | Variable closure and its cost; tracing across cycles |
| Q3 | Core 2.5 (five dimensions), 3.3 Conditions of Discernibility, 4.4 Minimal Empirical Outline, 4.6, 5.1 Quantifying Simulation Strength, 5.2 Limits of Introspective Report, 5.3 Generalizability and Individual Differences, 5.4; Core 2.1, 2.3, 2.4, 3.1, 4.2 for routing; Exploratory 5.0 Limitations and Future Development and 4.3 Identity Convergence | Parameters, what an empirical translation would need, the limits of report, denial versus exclusion versus silence, estimation |
| Q4 | Core 1.0, 2.1, 2.2, 2.3, 2.4, 2.5, 3.2 (Q4 Project, Proposal B), 3.4, 4.6 (permitted and not-permitted adaptations), 5.3, 5.4; Exploratory 4.3 (recognising a misattribution) | Structural argument about proposed modifications |

**Source tensions.**

| Tension | What the passages say | Taught | Assessed |
|---|---|---|---|
| 1 — Affect in the Core 2.1 tables | The first table gives `E(t)` the role "Persistence control only — not an integration input"; the second says "The current state reflects the best available integration of input, memory, simulation, and affect." Core 2.3 and 2.5 exclude affect from integration. The course uses `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` and discloses the tension. | Lesson 2; recalled in Lessons 25 and 29 | Q1 Quiz item 3, Q1 Test item 3, Q1 Project criterion 4, Q4 Test item 5, Final item 1 |
| 2 — No numbers | Neither edition gives a window length, a numerical integration function, weights, a threshold value or a fading rate; Core 2.5 says its compact form "is offered only as a notational summary". | Lesson 3; Lessons 13 (threshold), 18 (fading), 21–22 (silence), 26 (the 200 ms proposal) | Q1 Test item 6, Q2 Test item 8, Q4 Project criterion 2, Final items 1, 2 and 4 |
| 3 — Edition scope and strength wording | Core 5.1: simulation strength "is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior"; Exploratory 5.0: it "is, at present, inferred from recurrence and its influence on ambiguity-sensitive behavior rather than directly observed". Core 5.4 excludes identity formation; Exploratory 4.3 claims "Identity is the convergence of recursively reinforced self-referential simulation." | Lessons 20 (wording) and 22 (scope), introductory | Q3 Test items 4 and 6, Q4 Test item 5 |

Tensions 4 and 5 (Exploratory anatomy; felt experience) belong to later levels and are not raised this year.

**Classroom conventions.** Each is labelled "classroom convention, not a manuscript value" wherever it is used.

| Code | Convention | First used |
|---|---|---|
| C1 | 0–10 coding scale for `Input(t)`, `Minfo(t)`, `Sim(t)`, `F(t)`, and separately for `E(t)`; the meaning of 0 and 10 is stated for each case | Lesson 3 |
| C2 | Classroom model `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)`, weights at least 0, adding to 1, fixed for a run | Lesson 3 |
| C3 | Persistence threshold θ = 5: if `E(t)` ≥ 5 the simulation persists | Lesson 13 |
| C4 | Release rule: if `E(t)` < 5, `Sim(t+1)` = `F(t)` rounded to the nearest whole number (halves round up) | Lesson 13 |
| C5 | Fading: with no reinforcement, `E(t+1)` = `E(t)` − d | Lesson 18 |
| C6 | A 200 ms window only as a proposal under evaluation, never a value the course uses | Lesson 26 |
| C7 | Per-minute cooling fraction k (outside TFL; transfer lesson only) | Lesson 23 |

From Lesson 13 every tracing printout carries the rules card: **T1** integration by C2, `E(t)` never appears; **T2** persistence and release by C3 and C4; **T3** no other term may be added.

## Entry check

Run the check the period before Lesson 1, or set it as unscored Lesson 1 homework. It uses invented cases only.

| What Grade 8 should have secured | Quick check (invented case) | Where to reteach |
|---|---|---|
| The belief prior is a cross-cycle constraint on retrieval and simulation under ambiguity, not a momentary signal | ‘A model card lists "belief" as a sixth number recomputed every cycle. What is wrong?’ | Grade 8 Quarter 2 |
| Contradiction can lead to revision or suppression/release, not instant deletion (Core 1.0, 3.4) | Classify two invented outcomes after a timetable contradicts an expectation | Grade 8 Quarter 1 |
| Persistence versus recurrence (Core 3.2) | Sort three invented episodes | Grade 8 Quarter 1 |
| The three regimes of Core 3.1: rapid resolution, sustained recurrence, escalation | Match three invented five-cycle summaries | Grade 8 Quarter 2 |
| A claim's assumptions can be listed and the weakest named | Audit one sentence about a bus timetable | Grade 8 Quarter 3 |

## The year

| Quarter | Title | Lessons | Guide | Project |
|---|---|---|---|---|
| 1 | The Relation and Its Classroom Model | 1–8 | [Quarter 1 guide](Q1/00_QUARTER_GUIDE.md) | A Model Card for the Kestrel Valley Model |
| 2 | Closure and the Trace | 9–16 | [Quarter 2 guide](Q2/00_QUARTER_GUIDE.md) | Trace, Vary, Audit |
| 3 | Parameters and What the Relation Does Not Say | 17–24 | [Quarter 3 guide](Q3/00_QUARTER_GUIDE.md) | Estimating and Bounding |
| 4 | Structural Argument | 25–32 | [Quarter 4 guide](Q4/00_QUARTER_GUIDE.md) | One Proposal, Argued Both Ways |

Each lesson is 50 minutes: `Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes`, with a printout and about 25 minutes of homework (5 points).

**Quarter 4 order.** Lessons 25–28 → Q4 Quiz → Lessons 29–30 (project due after Lesson 30) → Q4 Test in its own period → Lesson 31 Practice Final (a full lesson: timed practice paper, error analysis, routing to reteaching routines) → Lesson 32 Final Assessment (the lesson file is the administration plan; the final fills the 50-minute period: a one-minute start, then 49 minutes of working time with the instructions printed on the cover sheet).

## Every lesson

| Lesson | Quarter | Title | Question |
|---|---|---|---|
| 1 | Q1 | [Five Variables and a Prior](Q1/Lesson_01_Five_Variables_And_A_Prior.md) | What does the Core declare for every cycle, and what role does each part play? |
| 2 | Q1 | [The Missing Argument](Q1/Lesson_02_The_Missing_Argument.md) | Which variables are arguments of integration, and what do we do when two Core passages disagree? |
| 3 | Q1 | [A Classroom Model with Weights](Q1/Lesson_03_A_Classroom_Model_With_Weights.md) | How can we calculate with a relation that gives no numbers — and how do we say honestly what we added? |
| 4 | Q1 | [Which Term Dominates](Q1/Lesson_04_Which_Term_Dominates.md) | Does the biggest weight decide what the current state mostly reflects? |
| 5 | Q1 | [Same Inputs, Same Output](Q1/Lesson_05_Same_Inputs_Same_Output.md) | What does the fixed-weight classroom model guarantee about repeat runs, and is that a TFL claim? |
| 6 | Q1 | [Why Two Runs Differ](Q1/Lesson_06_Why_Two_Runs_Differ.md) | When two runs of "the same" case disagree, where can the difference come from? |
| 7 | Q1 | [Objections That Miss](Q1/Lesson_07_Objections_That_Miss.md) | Which objections to "same inputs, same output" actually land, and on what? |
| 8 | Q1 | [One Record, Two Answers](Q1/Lesson_08_One_Record_Two_Answers.md) | Can one record tell us the weights? |
| 9 | Q2 | [Variable Closure](Q2/Lesson_09_Variable_Closure.md) | What exactly does the closure commitment say, and what does it not say? |
| 10 | Q2 | [Absorb or Add](Q2/Lesson_10_Absorb_Or_Add.md) | Can a proposed new factor be expressed through what is already declared? |
| 11 | Q2 | [What an Extra Variable Costs](Q2/Lesson_11_What_An_Extra_Variable_Costs.md) | What does a model lose if a free extra variable is allowed? |
| 12 | Q2 | [Principled or Convenient?](Q2/Lesson_12_Principled_Or_Convenient.md) | Is closure a principled limit or a convenient way of dodging awkward cases? |
| 13 | Q2 | [Tracing Five Cycles](Q2/Lesson_13_Tracing_Five_Cycles.md) | How does the classroom model carry a state and a simulation across cycles? |
| 14 | Q2 | [Find the Broken Rule](Q2/Lesson_14_Find_The_Broken_Rule.md) | Where does a flawed trace break the rules, and which rule exactly? |
| 15 | Q2 | [Repair and Re-run](Q2/Lesson_15_Repair_And_Rerun.md) | How far does an early error travel, and which errors change the result? |
| 16 | Q2 | [What a Trace Can Show](Q2/Lesson_16_What_A_Trace_Can_Show.md) | What can we honestly conclude from a trace? |
| 17 | Q3 | [Five Dimensions, One Model](Q3/Lesson_17_Five_Dimensions_One_Model.md) | Which of the Core's five controllable dimensions does our classroom model actually have? |
| 18 | Q3 | [Adding Fading](Q3/Lesson_18_Adding_Fading.md) | What changes when affective support fades between cycles? |
| 19 | Q3 | [What Would Make It Visible](Q3/Lesson_19_What_Would_Make_It_Visible.md) | What would a study have to record to make the Core's tendencies visible — and does the Core say how? |
| 20 | Q3 | [Report Is Not Enough](Q3/Lesson_20_Report_Is_Not_Enough.md) | What can and can't we conclude when report, choices and intensity disagree? |
| 21 | Q3 | [Route the Question](Q3/Lesson_21_Route_The_Question.md) | Which part of the structure answers a given question — if any? |
| 22 | Q3 | [Denial, Exclusion, Silence](Q3/Lesson_22_Denial_Exclusion_Silence.md) | Did the manuscript deny it, place it out of scope, or say nothing? |
| 23 | Q3 | [Parameters Elsewhere](Q3/Lesson_23_Parameters_Elsewhere.md) | How do other models get numbers for their parameters? |
| 24 | Q3 | [Two Records Fix the Weights](Q3/Lesson_24_Two_Records_Fix_The_Weights.md) | When do records pin down the classroom weights, and what does that show? |
| 25 | Q4 | [Anatomy of a Structural Argument](Q4/Lesson_25_Anatomy_Of_A_Structural_Argument.md) | How do we argue about a proposed change to the model, step by step? |
| 26 | Q4 | [The Strongest Other Side](Q4/Lesson_26_The_Strongest_Other_Side.md) | Can we write the best case for a proposal we would reject? |
| 27 | Q4 | [Judging with Conclusions Hidden](Q4/Lesson_27_Judging_With_Conclusions_Hidden.md) | How do we judge arguments without being swayed by whether we like the conclusion? |
| 28 | Q4 | [Answering a Challenge](Q4/Lesson_28_Answering_A_Challenge.md) | What makes a reply to a challenge actually answer it? |
| 29 | Q4 | [The Whole Structure on One Page](Q4/Lesson_29_The_Whole_Structure_On_One_Page.md) | Can we lay out the whole formal system, with sources and conventions in their places? |
| 30 | Q4 | [A New Harbour](Q4/Lesson_30_A_New_Harbour.md) | Can we carry the whole method to a case we have not seen, with little support? |
| 31 | Q4 | [Practice Final](Q4/Lesson_31_Practice_Final.md) | Where are our gaps, by item type, and how do we repair them before the final? |
| 32 | Q4 | [Final Assessment](Q4/Lesson_32_Final_Assessment.md) | Administration of the 50-point final, which asks students to use the year's formal system on new invented cases. |

## Assessments

| Assessment | When | Length | Points | Paper | Key or rubric |
|---|---|---|---|---|---|
| Q1 Quiz | Own short period after Lesson 4 | 15 minutes | 20 | [Q1 Quiz](Q1/Quiz/Q1_Quiz.md) | [Key](Q1/Quiz/Q1_Quiz_KEY.md) |
| Q1 Test | Own period after Lesson 8 | 50 minutes | 46 | [Q1 Test](Q1/Test/Q1_Test.md) | [Key](Q1/Test/Q1_Test_KEY.md) |
| Q1 Project — A Model Card for the Kestrel Valley Model | Set Lesson 1; due after Lesson 8, before the test | Across the quarter | 25 | [Q1 Project](Q1/Project/Q1_Project.md) | [Rubric](Q1/Project/Q1_Project_RUBRIC.md) |
| Q2 Quiz | Own short period after Lesson 12 | 15 minutes | 20 | [Q2 Quiz](Q2/Quiz/Q2_Quiz.md) | [Key](Q2/Quiz/Q2_Quiz_KEY.md) |
| Q2 Test | Own period after Lesson 16 | 50 minutes | 46 | [Q2 Test](Q2/Test/Q2_Test.md) | [Key](Q2/Test/Q2_Test_KEY.md) |
| Q2 Project — Trace, Vary, Audit | Set Lesson 9; due after Lesson 16, before the test | Across the quarter | 25 | [Q2 Project](Q2/Project/Q2_Project.md) | [Rubric](Q2/Project/Q2_Project_RUBRIC.md) |
| Q3 Quiz | Own short period after Lesson 20 | 15 minutes | 20 | [Q3 Quiz](Q3/Quiz/Q3_Quiz.md) | [Key](Q3/Quiz/Q3_Quiz_KEY.md) |
| Q3 Test | Own period after Lesson 24 | 50 minutes | 46 | [Q3 Test](Q3/Test/Q3_Test.md) | [Key](Q3/Test/Q3_Test_KEY.md) |
| Q3 Project — Estimating and Bounding | Set Lesson 17; due after Lesson 24, before the test | Across the quarter | 25 | [Q3 Project](Q3/Project/Q3_Project.md) | [Rubric](Q3/Project/Q3_Project_RUBRIC.md) |
| Q4 Quiz | Own short period after Lesson 28 | 15 minutes | 20 | [Q4 Quiz](Q4/Quiz/Q4_Quiz.md) | [Key](Q4/Quiz/Q4_Quiz_KEY.md) |
| Q4 Project — One Proposal, Argued Both Ways | Set Lesson 25; due after Lesson 30, before the test | Across the quarter | 25 | [Q4 Project](Q4/Project/Q4_Project.md) | [Rubric](Q4/Project/Q4_Project_RUBRIC.md) |
| Q4 Test | Own period after Lesson 30 | 50 minutes | 46 | [Q4 Test](Q4/Test/Q4_Test.md) | [Key](Q4/Test/Q4_Test_KEY.md) |
| Final | Lesson 32, after the Q4 Test and the Lesson 31 practice final | 50 minutes | 50 | [Final Exam](Final/Final_Exam.md) | [Key](Final/Final_Exam_KEY.md) |
| Homework | After Lessons 1–31 (none after Lesson 32) | About 25 minutes | 5 each | Each lesson's Homework folder | Answers in each lesson's Homework notes |

The final has seven items (6, 9, 8, 8, 6, 3, 10 points) on new invented cases, built to integrate the year rather than sample it, and prints a strip of eight manuscript passages (two of which settle nothing on the paper), so that marks go to choosing and applying a passage rather than recalling its wording: what the Core states, denies, excludes or leaves silent, including tension 1 and a study group's own citations; a two-record weight estimate followed by the weight shift at which dominance changes; a three-cycle trace and an overclaim about it rewritten, with conditional determinism placed in the model; a proposed two-cycle release rule for the same model, re-run and judged as an adaptation, with the proposer's misused passage; absorption, a free term and a boundary condition; an overclaim from an intensity reading rewritten; and a structural argument with a reply to a challenge.

**Student activities.** [Activity guide](Student_Activities/00_ACTIVITY_GUIDE.md) · [Practice sets](Student_Activities/Practice_Sets.md) · [Reteaching routines M1–M8](Student_Activities/Reteaching.md) · [Extension](Student_Activities/Extension.md) · [Vocabulary](Student_Activities/Vocabulary.md) · [Portfolio guide](Student_Activities/Portfolio_Guide.md).

## Vocabulary

Each term is defined once, in the lesson listed, and used with exactly this meaning everywhere. Examples and non-examples are in [Vocabulary](Student_Activities/Vocabulary.md).

| Term | Definition | Lesson |
|---|---|---|
| declared variable | One of the five quantities the Core names for every cycle: `Input(t)`, `Minfo(t)`, `Sim(t)`, `E(t)`, `F(t)` (Core 2.1). | 1 |
| belief prior | A stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity that operates across cycles; it is not a momentary variable (Core 2.1, 2.4). | 1 |
| integration input | A declared variable that is an argument of integration: `Input(t)`, `Minfo(t)` or `Sim(t)` (Core 2.1 table, "Integration input"). | 1 |
| integration relation | `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`: the Core's compact statement of how the current state is formed (Core 2.5). | 2 |
| argument (of a relation) | A quantity written inside the brackets of a relation; the relation takes it as input. | 2 |
| persistence rule | "Persistence of Sim(t) into the next cycle depends on E(t)" (Core 2.5). | 2 |
| notational summary | The Core's own description of its compact form: a restatement of the prose that commits the framework to nothing more (Core 2.5). | 2 |
| source tension | Two passages in the manuscripts that say incompatible things about the same point. | 2 |
| classroom convention | A number or rule the course adds so that calculation is possible, which the manuscripts do not give; it is always labelled. | 3 |
| classroom model | The weighted-sum version `F(t) = w1·Input(t) + w2·Minfo(t) + w3·Sim(t)` on a 0–10 scale, with weights that are at least 0 and add to 1 (classroom conventions). | 3 |
| integration weight | In the classroom model, the number w1, w2 or w3 that multiplies one integration input; the Core names "relative integration weights" but gives no values (Core 2.5). | 3 |
| contribution | In the classroom model, weight × value for one integration input in one cycle. | 4 |
| dominant contribution | The largest contribution in a cycle. | 4 |
| conditional determinism | The property of the fixed-weight classroom model that the same inputs with the same weights and conventions always give the same `F(t)`; neither edition makes this claim. | 5 |
| model-added assumption | Something true of the classroom model only because the course built it that way. | 5 |
| run | One calculation of the classroom model on one set of inputs, with one set of weights and conventions. | 6 |
| underdetermined | Said of parameter values when the available records fit more than one set of values. | 8 |
| variable closure | The commitment that TFL explains with its declared variables and the belief prior only, adding no undeclared variables or latent stages (Core 2.1, 3.4; Exploratory 3.6). | 9 |
| latent stage | An unnamed extra processing step; the Core says its dynamics do not come from "unspecified latent stages" (Core 1.0). | 9 |
| absorption | Expressing a proposed factor entirely through the declared variables and the belief prior. | 10 |
| testable claim | A claim that some possible record could contradict. | 11 |
| boundary condition | A condition under which the Core says the framework applies; where it falls away, the framework's "explanatory reach becomes limited" (Core 3.4). | 12 |
| trace | A cycle-by-cycle table that computes F(t) and decides what Sim(t+1) is, using rules T1–T3. | 13 |
| propagation | Carrying the cycle's integrated state forward as the prior for the next cycle (Core 2.2). | 13 |
| persistence threshold | The level of E(t) at or above which a simulation is carried into the next cycle; the Core names it (Core 2.5); the value 5 is a classroom convention. | 13 |
| carried error | A mistake in one cycle that changes values in later cycles. | 15 |
| bounded conclusion | A conclusion that says what the evidence shows, under which conventions, and what it does not show. | 16 |
| parameter | One of the controllable dimensions the Core lists in 2.5: relative integration weights, persistence threshold, conditions of fading, conditions of revision, belief-based constraint. | 17 |
| fading rate | In the classroom model, the amount E(t) falls in each cycle without reinforcement (classroom convention modelling Core 2.5 "conditions of fading"). | 18 |
| empirical translation | Turning the framework into a study with records (Core 4.4: "Any later empirical translation of TFL would need some way of making visible…"). | 19 |
| observable sign | Something that could be recorded in a task and that would make one of the Core 4.4 tendencies visible. | 19 |
| simulation strength | In the Core, described "only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior" (Core 5.1). | 20 |
| introspective report | What a participant says about their own active content; it "cannot bear the full interpretive weight of the model on its own" (Core 5.2). | 20 |
| silence | A manuscript is silent on a point when no passage states anything about it. | 21 |
| denial | A passage states that something is not so (e.g. affect "is not an argument of integration", Core 2.5). | 22 |
| scope exclusion | A passage states that the framework does not explain or cover something (e.g. Core 5.4). | 22 |
| estimate | A parameter value worked out from records under a stated model. | 23 |
| structural argument | An argument about a proposed modification with five parts: the change, the manuscript's position, permitted-or-not (Core 4.6, 3.4), cost to testability, bounded conclusion. | 25 |
| permitted adaptation | A change the Core allows "at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels, equivalent measurement channels, and signal-processing settings" (Core 4.6). | 25 |
| steelman | The strongest version of the opposing case, one its supporters would sign. | 26 |
| engaging response | A reply to a challenge that answers the specific point raised. | 28 |

Not used at this grade: the three rival accounts by name (Grade 11); "operationalisation" (Grade 11); "exclusive gating" (Grade 10), and "guarantee" as a term for a set of framework commitments (Grade 10). The everyday word does appear, mainly in claims students learn to correct: Lesson 5's question, misconception M4 and its Reteaching routine, the Vocabulary non-example for conditional determinism, and Final item 3 with its key.

## Predicted misconceptions

| # | Misconception | Why it happens | How the lessons address it | Reteaching |
|---|---|---|---|---|
| M1 | ‘Affect is one of the things combined into `F(t)`.’ | Everyday talk says emotion colours everything, and the second Core 2.1 table says so too (tension 1). | Lesson 2 reads the relation symbol by symbol and sets the two tables against Core 2.3 and 2.5; rule T1 in Lessons 13–14 keeps `E(t)` out of every `F(t)` line. | M1 — Bracket check |
| M2 | ‘The weighted sum (and 0.5, 0.3, 0.2) is TFL's formula.’ | The classroom model is the only place students see numbers. | Lesson 3 introduces every number with its label; Lesson 5's three-column sort separates the Core, the model and silence; Lesson 29 maps them in three bands. | M2 — Three-column sort |
| M3 | ‘The biggest weight always has the most influence.’ | Students compare weights, not weight × value. | Lesson 4's contribution tables, including a set where the largest weight is not dominant. | M3 — Contribution table |
| M4 | ‘Conditional determinism is a manuscript guarantee — or a claim that people have no free will.’ | The name sounds grand; objections are imported from philosophy. | Lesson 5 places it in the model; Lesson 7 locates each objection's target, with Core 5.4 on agency and volition. | M4 — Two runs, three statements to place |
| M5 | ‘Variable closure says nothing else exists / is just stubbornness.’ | Closure is read as a claim about the world, not about the model's explanatory resources. | Lesson 9 (closure is a claim about the model, not about the world); Lesson 10's three verdicts; Lesson 12 tests whether Core 3.4's limits are stated before results. | M5 — Inside or reach-limited |
| M6 | ‘One record is enough to know the weights.’ | One equation feels like an answer. | Lesson 8 shows two weight sets fitting one record; Lesson 24 fixes them with two and finds a record nothing fits. | M6 — Two weight sets, one record |
| M7 | ‘A trace's numbers tell us what a person thinks or will do.’ | Characters in cases read like real people. | Lesson 16 ranks overclaims and rewrites them as bounded conclusions; Lesson 20 shows report and choices disagreeing. | M7 — Headline rewrite |
| M8 | ‘If the manuscript doesn't mention it, the manuscript denies it.’ | Silence, exclusion and denial look alike on a quick read. | Lesson 21 defines silence through routing; Lesson 22's three-way sort with quotes; Lesson 25 (silence is not prohibition). | M8 — Three-way sort |

## Exit outcomes

By the end of Grade 9 students can — and Grade 10 relies on this:

1. Write `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` and the persistence rule, define every symbol, and say which variables appear in each — including disclosing tension 1.
2. Compute with the labelled classroom model, identify the dominant contribution, and trace up to six cycles with rules T1–T3.
3. Separate manuscript commitment, classroom-model addition and manuscript silence — including stating that conditional determinism is a property of the fixed-weight classroom model, not a manuscript claim.
4. State variable closure (Core 3.4; Exploratory 3.6) and its cost: what an added free variable does to testability.
5. Estimate classroom weights from records, and state what the estimate does and does not show.
6. Write a structural argument about a proposed modification, using Core 4.6 and Core 3.4, ending in a bounded conclusion.
