# Grade 6 — Naming The System
**Grade 6** · Naming The System · **32 lessons of 45 minutes** · **Four quarters**

## What this year teaches

In Grade 5 students learned that expectations are invisible until something breaks them, that contradiction revises rather than deletes, and that more than one explanation can fit a result. Grade 6 gives that thinking its names. Students learn the five declared variables of the Temporal Feedback Loop (TFL) — `Input(t)`, `Minfo(t)`, `Sim(t)`, `E(t)` and `F(t)` — and the belief prior, and use them to record invented moments as maps and then as five-column traces.

The year has four steps. **Quarter 1** attaches the names to plain ideas, keeps E(t) out of the integration (it governs whether a simulation persists, not what anything says), and builds the habit of writing "not given" instead of inventing. **Quarter 2** reads what the Core says about windows — bounded cycles, with no length given — and teaches students to use a number (200 ms) only as a labelled classroom convention, to keep update rate apart from content duration, and to put the steps of one cycle in Core 2.2's order. **Quarter 3** turns Core 3.4's requirement that the active simulation "must remain identifiable" into a classroom test and applies it to vague entries, feelings, reports and public forecasts. **Quarter 4** brings everything into the five-column trace: finding persistence runs, comparing traces that differ only in E(t), auditing notation, and writing bounded conclusions about what a trace cannot show.

Every case is an invented character in the invented town of Harbourtown. Lessons are 45 minutes: `Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes`.

## Scope and sources

TFL is a proposed framework that has not been validated. The lessons use its vocabulary to practise careful recording and reasoning about invented cases; they illustrate ideas and do not show how any real mind works. No student is graded on agreeing with TFL or on predicting correctly: marks go to reasoning, and a well-argued disagreement can earn full marks. No lesson, homework, project or assessment asks students about their own expectations, feelings or experiences. The only student-collected data all year is an optional, unscored, teacher-approved class demonstration in Lesson 11 (timing a ball rolling down a ramp).

**Manuscripts.** The Core Edition (*The Temporal Feedback Loop*, Core Edition v1, September 2026, Brisart Research Archive) is the authority all year. The Exploratory Edition appears in three places only, always as "the Exploratory Edition describes…": the Lesson 9 extension (Exploratory 3.1, its opening sentence only, "The loop operates over discrete temporal windows", to show that the second edition adds no window length either); Lesson 15 (Exploratory 3.2, the phrase about propagation "across timescales ranging from sub-second micro-loops to reactivation that surfaces only after days or longer", read as a claim about timescales, not a window length) and the Quarter 2 extension task (Exploratory 3.2's four phases set beside Core 2.2). No SST material is used.

| Quarter | Core sections used | What they supply |
|---|---|---|
| 1 | 1.0, 2.1, 2.2 (briefly), 2.3, 2.4, 2.5, 3.4 (Simulation coding row, as a first look), 4.2 (Retrieval bias bullet) | the declared variables, `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`, E(t) as persistence control, the belief prior |
| 2 | 2.1 (opening paragraph), 2.2, 2.3, 2.4, 2.5, 3.4 (Temporal cycle row), 4.1 (Persistence bullet), 4.6 (adaptations paragraph), 5.4; Exploratory 3.1 (opening sentence, Lesson 9 extension only), Exploratory 3.2 (Lesson 15 only) | bounded cycles with no stated length, order within a cycle, F(t) carried forward as a prior |
| 3 | 1.0, 2.1, 2.3, 2.4, 3.4, 4.1 (last paragraph), 5.1, 5.2 | content-identifiable simulation, feeling versus content, limits of report, boundary conditions |
| 4 | 2.1, 2.2, 2.3, 2.4, 2.5, 3.4, 4.1 (Persistence bullet), 4.6, 5.1, 5.2 | persistence in traces, same content with different persistence, what a rendering can and cannot show |

**Source tensions taught this year.**
- *Affect in the Core 2.1 tables.* The first table marks `E(t)` "Persistence control only — not an integration input", but the second says the current state "reflects the best available integration of input, memory, simulation, and affect", while Core 2.3 and Core 2.5 keep affect out of integration ("Affective state is deliberately absent from this relation."). Taught in Lesson 4; the course uses the Core 2.5 relation as the declared rule. Assessed in the Quarter 1 quiz (item 5) and test (item 5).
- *No numbers.* Neither edition gives a window length, and Core 2.5 calls its compact relation "offered only as a notational summary". Taught in Lessons 9, 10 and 15 and used in 11, 12 and 16. Assessed in the Quarter 2 quiz (items 1–2) and test (items 2 and 8) and in Final items 3 and 7.
- The other TFL tensions (edition scope, Exploratory anatomy, felt experience) belong to Grades 11–12 and above and are not taught here.

**Classroom conventions** (labelled "classroom convention, not a manuscript value" at first use in each file):
- One window = 200 ms, from Quarter 2 onward; Lesson 11 also uses 250 ms to show that counts depend on the convention. Window *n* covers (*n* − 1) × 0.2 s to *n* × 0.2 s, and windows are counted inclusively (windows 4 to 10 = 7 windows). Window-edge rule: a moment at time *t* seconds falls in window (whole-number part of *t* ÷ 0.2) + 1; a moment exactly on an edge belongs to the window that starts there (0.4 s is in window 3, not window 2). End-of-stretch rule (Lesson 11): a stretch that runs *until* an edge time ends in the window that finishes there (end time ÷ 0.2, with no 1 added), so a Sim(t) active from 1.6 s until 3.6 s covers windows 9 to 18.
- E(t) recorded as low / medium / high; the manuscripts give no scale.
- The map (Lesson 6), "not given" (Lesson 7), and the five-column trace layout (Lesson 25: `Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only)`, with the belief prior written once above the table, never as a column).
- The F test (Lesson 3) and the F test with a gap (Lesson 7): an F(t) entry must contain something from every integration input the record fills in (Input(t), Minfo(t), Sim(t)); a row marked *not given* is the only row F(t) may leave out.
- The identifiability rule (Lesson 17), a classroom test for Core 3.4's "Simulation coding" requirement ("The active simulation must remain identifiable so later cycles can be compared against it."). It is never presented as a manuscript rule.
- The sharpening rule (Lesson 18): sharpen a vague Sim(t) entry only to an outcome the account gives as the character's own expectation, on the same topic as the draft entry, keeping only the details the account gives; otherwise write "not given". *Same topic* means the expectation is about the thing, place or event the entry is about; an entry whose only subject is a stretch of time ("tonight", "the afternoon") is sharpened only if the account says what it expects of that stretch in the entry's own terms. A rewrite that still fails the identifiability rule is not a sharpening, nor is a rewrite built on someone else's forecast; a checkable rewrite of the character's own expectation that adds or leaves out a detail is only partly right. Every key, rubric and the final apply this one reading and this one marking.

**Not taught at this level** (a later grade studies them): persistence threshold, decay and accuracy (Grade 7); recurrence, revision, suppression, the regimes of Core 3.1 and delayed reentry (Grade 8); integration weights and the integration function as a calculation (Grade 9); rival accounts (Grade 11).

## Entry check

Grade 5 should have secured four ideas, on invented cases. Lesson 1's Opening Problem uses items a and b; give c and d in the first week as a quick oral check.

Ines opens the Corner Loaf oven door and it swings smoothly, as always.

| Item | Expected answer | If it does not come, reteach in `../06_Grade_05/` |
|---|---|---|
| a. Why did nobody notice that Ines expected the door to open smoothly? | correct expectations are invisible: nothing happened to show it | Grade 5 Lessons 4–5 (The Invisible Everywhere, Why Invisible) |
| b. How would a break test show the expectation existed? | the door sticks and Ines is surprised | Grade 5 Lesson 2 (The Break Test) |
| c. The next day the door sticks again. Does Ines's old expectation vanish at once? | no: contradiction revises or replaces an expectation rather than deleting it | Grade 5 Lesson 10 (Revise Not Delete) |
| d. Ines says "the door stuck because it's cold". Give one other explanation that would produce the same result. | any alternative that fits, e.g. a swollen hinge or a crumb in the seal | Grade 5 Lessons 20–21 (Stating The Alternative, Choosing Between Explanations) |

## The year

| Quarter | Title | Lessons | What students can do by the end | Guide |
|---|---|---|---|---|
| 1 | The Five Names | 1–8 | name and separate the five declared variables and the belief prior; map one described moment; write "not given"; settle two maps with the account's words | [Quarter 1 Guide](Q1/00_QUARTER_GUIDE.md) |
| 2 | Bounded Cycles | 9–16 | say what the manuscripts do and do not say about windows; count windows under a labelled convention; keep update rate apart from content duration; order one cycle; check a window claim against the sources | [Quarter 2 Guide](Q2/00_QUARTER_GUIDE.md) |
| 3 | Can The Simulation Be Identified? | 17–24 | apply the identifiability rule; sharpen only from evidence; split feeling from expected outcome; weigh report against behaviour; find where Core 3.4 says the model stops; audit a trace | [Quarter 3 Guide](Q3/00_QUARTER_GUIDE.md) |
| 4 | Reading and Writing Traces | 25–32 | build a five-column trace; find persistence runs; compare traces that differ only in E(t); audit notation; write bounded conclusions; sit the practice final and the final | [Quarter 4 Guide](Q4/00_QUARTER_GUIDE.md) |

## Every lesson

| # | Quarter | Lesson | Question | Terms introduced |
|---|---|---|---|---|
| 1 | Q1 | [Why Name The Parts](Q1/Lesson_01_Why_Name_The_Parts.md) | Why does a careful description of a moment need a separate name for each part? | declared variable |
| 2 | Q1 | [Input And Minfo](Q1/Lesson_02_Input_And_Minfo.md) | Is this coming in now, or brought back from before? | Input(t), Minfo(t) |
| 3 | Q1 | [Sim And F](Q1/Lesson_03_Sim_And_F.md) | Which entry is the expectation, and which is the window's single outcome? | Sim(t), F(t) |
| 4 | Q1 | [What E Does Not Do](Q1/Lesson_04_What_E_Does_Not_Do.md) | What does E(t) do, and what does it not do? | integration input, E(t), persistence |
| 5 | Q1 | [The Belief Prior](Q1/Lesson_05_The_Belief_Prior.md) | What is the sixth declared element, and why does it have no (t)? | belief prior, ambiguity |
| 6 | Q1 | [Mapping A Described Moment](Q1/Lesson_06_Mapping_A_Described_Moment.md) | How do we turn a paragraph into a record of one window? | map |
| 7 | Q1 | [Only What The Account Gives](Q1/Lesson_07_Only_What_The_Account_Gives.md) | What do we write when the account does not say? | not given |
| 8 | Q1 | [Two Maps, One Moment](Q1/Lesson_08_Two_Maps_One_Moment.md) | When two maps of one moment disagree, where exactly do they disagree, and which is better supported? | supported entry |
| 9 | Q2 | [Bounded Cycles](Q2/Lesson_09_Bounded_Cycles.md) | What do the manuscripts say about TFL's windows, and what do they leave out? | temporal window |
| 10 | Q2 | [Classroom Conventions](Q2/Lesson_10_Classroom_Conventions.md) | When we need a number the manuscripts do not give, how do we use one honestly? | classroom convention |
| 11 | Q2 | [Counting Windows](Q2/Lesson_11_Counting_Windows.md) | How many windows fit in a stretch of time, and what happens to the count if the convention changes? | window count |
| 12 | Q2 | [Update Rate Is Not Duration](Q2/Lesson_12_Update_Rate_Is_Not_Duration.md) | Is 'how often the system updates' the same as 'how long an expectation lasts'? | update rate, content duration |
| 13 | Q2 | [Inside One Window](Q2/Lesson_13_Inside_One_Window.md) | In what order does Core 2.2 say things happen within one cycle? | loop summary |
| 14 | Q2 | [F Becomes The Prior](Q2/Lesson_14_F_Becomes_The_Prior.md) | How does one window's outcome shape the next window? | trace, prior |
| 15 | Q2 | [Evaluating A Window Claim](Q2/Lesson_15_Evaluating_A_Window_Claim.md) | Does either manuscript say how long a window lasts? | source check |
| 16 | Q2 | [Windows In Other Systems](Q2/Lesson_16_Windows_In_Other_Systems.md) | How is TFL's window different from cycles in systems whose length is stated? | — |
| 17 | Q3 | [The Identifiability Rule](Q3/Lesson_17_The_Identifiability_Rule.md) | Could someone else decide whether this expectation came true? | identifiability rule |
| 18 | Q3 | [Sharpening A Vague Sim](Q3/Lesson_18_Sharpening_A_Vague_Sim.md) | How can a vague entry be made checkable without inventing anything? | sharpen |
| 19 | Q3 | [Feeling Or Simulation](Q3/Lesson_19_Feeling_Or_Simulation.md) | Is this sentence a feeling, an expected outcome, or both? | content-specific |
| 20 | Q3 | [What A Character Says They Expected](Q3/Lesson_20_What_A_Character_Says_They_Expected.md) | Does what a character says they expected settle what their Sim(t) was? | report |
| 21 | Q3 | [Checking Public Forecasts](Q3/Lesson_21_Checking_Public_Forecasts.md) | Do forecasts written for the public pass the identifiability rule? | — |
| 22 | Q3 | [Where The Model Stops](Q3/Lesson_22_Where_The_Model_Stops.md) | When does Core 3.4 say TFL stops applying? | boundary condition |
| 23 | Q3 | [Auditing A Trace](Q3/Lesson_23_Auditing_A_Trace.md) | Where does this record break the rules we have built, and what is the fix? | audit |
| 24 | Q3 | [Why Identifiability Matters](Q3/Lesson_24_Why_Identifiability_Matters.md) | Why can't persistence be judged when the Sim(t) entries are vague? | — |
| 25 | Q4 | [The Five Column Trace](Q4/Lesson_25_The_Five_Column_Trace.md) | How do we record several windows so that E(t)'s separate role is visible? | five-column trace |
| 26 | Q4 | [Finding Persistence In A Trace](Q4/Lesson_26_Finding_Persistence_In_A_Trace.md) | In which windows did the same simulation stay active? | persistence run |
| 27 | Q4 | [Same Content, Different Persistence](Q4/Lesson_27_Same_Content_Different_Persistence.md) | If only E(t) changes, what should change in the trace and what should not? | — |
| 28 | Q4 | [Checking The Notation](Q4/Lesson_28_Checking_The_Notation.md) | Is every symbol in this trace used the way the Core defines it? | — |
| 29 | Q4 | [What A Trace Cannot Show](Q4/Lesson_29_What_A_Trace_Cannot_Show.md) | What may we conclude from a finished trace, and what not? | overclaim, bounded conclusion |
| 30 | Q4 | [Explaining To A Newcomer](Q4/Lesson_30_Explaining_To_A_Newcomer.md) | Can you correct a wrong explanation and write a right one on a new case? | — |
| 31 | Q4 | [Practice Final](Q4/Lesson_31_Practice_Final.md) | Where are the gaps before the final? | — |
| 32 | Q4 | [Final Assessment](Q4/Lesson_32_Final_Assessment.md) | What can each student do, on new cases, with the five names, bounded cycles, the identifiability rule and the five-column trace? | — |

## Assessments

| Quarter | Assessment | When | Length | Points | Paper | Key or rubric |
|---|---|---|---|---|---|---|
| 1 | Quiz — The Five Names | own short period after Lesson 4 | 15 minutes | 20 | [Q1 Quiz](Q1/Quiz/Q1_Quiz.md) | [Key](Q1/Quiz/Q1_Quiz_KEY.md) |
| 1 | Test — The Five Names | own period after Lesson 8 | 45 minutes | 46 | [Q1 Test](Q1/Test/Q1_Test.md) | [Key](Q1/Test/Q1_Test_KEY.md) |
| 1 | Project — A Field Guide to Market Morning | set Lesson 1; due at the Q1 test | across the quarter | 25 | [Brief](Q1/Project/Q1_Project.md) | [Rubric](Q1/Project/Q1_Project_RUBRIC.md) |
| 2 | Quiz — Bounded Cycles | own short period after Lesson 12 | 15 minutes | 20 | [Q2 Quiz](Q2/Quiz/Q2_Quiz.md) | [Key](Q2/Quiz/Q2_Quiz_KEY.md) |
| 2 | Test — Bounded Cycles | own period after Lesson 16 | 45 minutes | 46 | [Q2 Test](Q2/Test/Q2_Test.md) | [Key](Q2/Test/Q2_Test_KEY.md) |
| 2 | Project — The Cliff Lift Window Report | set Lesson 9; due at the Q2 test | across the quarter | 25 | [Brief](Q2/Project/Q2_Project.md) | [Rubric](Q2/Project/Q2_Project_RUBRIC.md) |
| 3 | Quiz — Can The Simulation Be Identified? | own short period after Lesson 20 | 15 minutes | 20 | [Q3 Quiz](Q3/Quiz/Q3_Quiz.md) | [Key](Q3/Quiz/Q3_Quiz_KEY.md) |
| 3 | Test — Can The Simulation Be Identified? | own period after Lesson 24 | 45 minutes | 46 | [Q3 Test](Q3/Test/Q3_Test.md) | [Key](Q3/Test/Q3_Test_KEY.md) |
| 3 | Project — The Harbour Master's Log | set Lesson 17; due at the Q3 test | across the quarter | 25 | [Brief](Q3/Project/Q3_Project.md) | [Rubric](Q3/Project/Q3_Project_RUBRIC.md) |
| 4 | Quiz — Reading and Writing Traces | own short period after Lesson 28 | 15 minutes | 20 | [Q4 Quiz](Q4/Quiz/Q4_Quiz.md) | [Key](Q4/Quiz/Q4_Quiz_KEY.md) |
| 4 | Test — Reading and Writing Traces | own period after Lesson 30 | 45 minutes | 46 | [Q4 Test](Q4/Test/Q4_Test.md) | [Key](Q4/Test/Q4_Test_KEY.md) |
| 4 | Project — The Lighthouse Relay Trace | set Lesson 25; due at the Q4 test | across the quarter | 25 | [Brief](Q4/Project/Q4_Project.md) | [Rubric](Q4/Project/Q4_Project_RUBRIC.md) |
| 4 | Practice final (unscored) | Lesson 31 (Workshop; items 3–4 marked in the Discussion, items 1–2 at home; the final is set up in Exit and Close) | 17 minutes inside the lesson | 22 (not recorded) | in the [Lesson 31 printout](Q4/Printouts/Lesson_31_Printout.md) | element tables in [Lesson 31](Q4/Lesson_31_Practice_Final.md) |
| 4 | Final Exam | Lesson 32, the whole period, in four timed sections | 45 minutes | 50 | [Final Exam](Final/Final_Exam.md) | [Key](Final/Final_Exam_KEY.md) |

Homework follows every lesson: about 20 minutes, 5 points, on a new invented case, with answers in each lesson's Homework notes. The Lesson 32 homework is an optional bridge task and is not scored.

Student_Activities: [Activity guide](Student_Activities/00_ACTIVITY_GUIDE.md) · [Practice sets](Student_Activities/Practice_Sets.md) · [Reteaching](Student_Activities/Reteaching.md) · [Extension](Student_Activities/Extension.md) · [Vocabulary](Student_Activities/Vocabulary.md) · [Portfolio guide](Student_Activities/Portfolio_Guide.md).

## Vocabulary

Each term is used with exactly this meaning in every file of the year.

| Term | Definition | Lesson |
|---|---|---|
| declared variable | one of the five named kinds of information that TFL keeps separate in every cycle | 1 |
| Input(t) | the sensory evidence available from the surroundings in the current window | 2 |
| Minfo(t) | memory content brought forward because it is relevant to the current window | 2 |
| Sim(t) | the expectation, formed in the current window, of what may happen next | 3 |
| F(t) | the integrated current state: the single combined outcome of the current window | 3 |
| integration input | one of the three things combined into F(t): Input(t), Minfo(t) and Sim(t) | 4 |
| E(t) | the affective intensity of the current window; it affects whether Sim(t) carries into the next window and adds nothing to what F(t) contains | 4 |
| persistence | a simulation staying active from one window into the next | 4 |
| belief prior | a steady constraint, built up across many cycles, on which memories are brought forward and which simulations are formed when input is unclear; it is not a momentary variable, so it has no (t) | 5 |
| ambiguity | input that fits more than one reading | 5 |
| map | a record of one window from a described moment, with one entry for each of the five declared variables | 6 |
| not given | the entry written when the account does not supply a variable | 7 |
| supported entry | a map entry that can be pointed to in the words of the account | 8 |
| temporal window | one bounded cycle of updating; neither edition gives it a length | 9 |
| classroom convention | a number or rule chosen for practice that the manuscripts do not give, always labelled as such | 10 |
| window count | the number of windows in a stretch of time under a stated convention: time ÷ window length | 11 |
| update rate | how many windows happen in one second under the stated convention | 12 |
| content duration | how long one particular simulation stays active, counted in windows (or in seconds under a stated convention) | 12 |
| loop summary | Core 2.2's list "encode, retrieve, simulate, integrate, propagate, update, and reloop" | 13 |
| trace | a record of consecutive windows, one row per window | 14 |
| prior | the state carried forward from one window that shapes the next | 14 |
| source check | comparing a claim with the manuscript sections it relies on and saying whether the manuscripts make it | 15 |
| identifiability rule | our classroom rule: a Sim(t) entry passes only if a second reader, given the record and what happened next, could decide whether it came true | 17 |
| sharpen | rewrite a vague Sim(t) entry more specifically, using only details the account supplies | 18 |
| content-specific | tied to a particular expected outcome, not only to a level of feeling | 19 |
| report | what a character says they expected | 20 |
| boundary condition | a condition Core 3.4 says must hold for TFL to apply | 22 |
| audit | checking a record entry by entry against stated rules and writing a specific fix for each fault | 23 |
| five-column trace | a trace with the columns Window, Input(t), Minfo(t), Sim(t), F(t) and E(t), with E(t) set apart as persistence only | 25 |
| persistence run | the number of consecutive windows in which the same identifiable Sim(t) stays active | 26 |
| overclaim | a conclusion that says more than the evidence or the manuscripts support | 29 |
| bounded conclusion | a conclusion that states what the evidence shows and what it does not show | 29 |

Examples and non-examples for every term are in [Vocabulary](Student_Activities/Vocabulary.md).

## Predicted misconceptions

| # | Misconception | Why it happens | Where the lessons address it | Reteaching routine |
|---|---|---|---|---|
| M1 | "Strong feeling builds the prediction" / E(t) is mixed into F(t) | the most vivid element feels like the driver; Core 2.2 lists affect being registered before the simulation is formed; the second Core 2.1 table mentions affect | Lesson 4 (main), Lessons 13 and 27 | "Same cards, different dial" |
| M2 | "A window is how long a thought lasts" | update rate and content duration are both "time"; a half-learned film-frame picture | Lesson 12 (main), Lesson 26 | "Frames and scenes" |
| M3 | "The manuscripts say a window lasts N milliseconds" | the convention is used so often that it starts to sound like a source | Lessons 10 and 15 | "Find the sentence" |
| M4 | "Minfo(t) and Sim(t) are the same — both are in the head" | both are internal and both concern events that are not present | Lessons 2, 3 and 8 | "Arrow card" |
| M5 | "The belief prior is a sixth variable with a new value every window" | the other five all carry (t); belief sounds like a momentary thought | Lessons 5 and 28 | "House rules" |
| M6 | "A feeling counts as a simulation" ("a bad feeling about it") | everyday speech treats a hunch as a prediction | Lesson 19 (main), Lesson 17 | "What would count?" |
| M7 | "Filling the gaps makes a better map" | students want complete tables and supply plausible backstory | Lesson 7 (main), Lessons 18 and 23 | "Highlighter proof" |
| M8 | "A tidy trace proves TFL is true / proves how a mind works" | a completed table looks like data, and the 200 ms count looks measured | Lesson 29 (main), Lesson 15 | "Claim ladder" |

The routines are in [Reteaching](Student_Activities/Reteaching.md). Lesson 31's error labels (N, E, C, I, B) point students to the same routines.

## Exit outcomes

By the end of Grade 6 a student can, for an invented case:

1. Name and define the five declared variables and the belief prior, and record a described moment as a map with "not given" where the account is silent.
2. State that E(t) governs whether a simulation persists and is not an integration input, citing Core 2.3 or Core 2.5, and name the Core 2.1 table row that appears to disagree.
3. State that TFL runs in bounded cycles whose length neither edition gives; do window arithmetic under a labelled convention; distinguish update rate from content duration.
4. Apply the identifiability rule to accept, sharpen or reject a Sim(t) entry.
5. Build a five-column trace, find persistence in it, and write a bounded conclusion about what it does not show.

Grade 7 begins by checking these five outcomes with the wording above.
