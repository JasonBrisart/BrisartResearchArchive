# Lesson 7 — The Technical Word
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | When is "persistence" the course's technical term, and when is it everyday English? |
| **By the end** | Students sort sentences into technical and everyday uses of *persistence* with a two-question test, rewrite everyday uses without the word, and explain from Core 5.4 why the technical term never describes a person's character, a week of thinking, or a reason to see a doctor. |
| **Source** | Core 2.3 Affective Salience as Gain Control ("remains active across temporal windows"); Core 5.4 Scope and Interpretive Limits ("local mechanistic framework describing short-timescale recursive integration"; "Nor does it prescribe therapeutic methods, behavioral interventions, or clinical protocols.") |
| **Before** | [Lesson 6 — A Fair Comparison](Lesson_06_A_Fair_Comparison.md) |
| **After** | [Lesson 8 — Checking A Run Calculation](Lesson_08_Checking_A_Run_Calculation.md) |
| **Student material** | [Printout](Printouts/Lesson_07_Printout.md) · [Homework](Homework/Lesson_07_Homework.md) |
| **Materials** | Printout (eight sentences; the two-question test; the sort table; the rewrite lines; the Core 5.4 sentences); two sorting mats per pair labelled TECHNICAL and EVERYDAY; eight sentence strips per pair cut from the printout |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Since Grade 6 the class has used **persistence** with one meaning: "a simulation staying active from one window into the next". In everyday English the same word means something else: going on for a long time (persistent rain), or refusing to give up (a persistent seller). When the two meanings blur, students start saying things the course never claims — that a person "is persistent", or that a worry that lasts a week is a TFL persistence run, or that persistence means something is wrong with someone.

**Definition taught today.** A **technical term** is a word the course uses with one fixed meaning, which may differ from its everyday meaning.

**The two-question test** (for any sentence that uses *persist*, *persistent* or *persistence*, or describes something lasting):
1. Is the thing that lasts a `Sim(t)`?
2. Is the lasting counted in windows (or windows converted under a stated convention)?
Both yes → the technical sense. Otherwise → everyday sense. A sentence can use the technical idea without the word ("Marisol's Sim(t) was carried into window 4") or the everyday idea without the word ("Nell kept thinking about the barge all week").

The scope of the technical sense comes from the Core. Core 2.3 speaks of content that "remains active across temporal windows". Core 5.4 calls TFL a "local mechanistic framework describing short-timescale recursive integration", says it does not on its own explain "identity formation" or "developmental trajectories", and says: "Nor does it prescribe therapeutic methods, behavioral interventions, or clinical protocols." So the technical term is about simulations across windows — never about a character's personality, a week of thinking, or whether someone needs help. The course never uses its technical term to describe a person, and never applies TFL to a real person at all.

Everyday uses are not mistakes in English. They are only out of place when we are doing the course's work.

**The misunderstanding this lesson prevents (M5).** "Persistence means you can't stop thinking about it" or "something is wrong with the person". Both come from the everyday and clinical senses of *persistent*, not from the Core.

## Opening Problem (6 minutes)

Board:

> (i) *The persistent rain closed the Fernmouth market.*
> (ii) *Otto's simulation persisted from window 2 to window 5.*

Ask: "Same word family. Does it mean the same thing in both? What is persisting in each, and how would you measure how long?"

Likely answers:
- "Both mean lasting a long time." Push: what lasts in (i)? (Rain.) In (ii)? (A `Sim(t)`.) How long in (i)? (Hours, a day.) In (ii)? (4 windows.)
- "(ii) is the course meaning, (i) is normal English." Good — ask what told them. Draw out the two questions: *what* lasts, and *what* it is counted in.

## Mini-Lesson (10 minutes)

Script (teacher's words):

> In this course *persistence* is a technical term: a word with one fixed meaning. It means a simulation staying active from one window into the next. Two questions check it: Is the thing that lasts a Sim(t)? Is it counted in windows? Both yes — technical. Anything else — everyday. Core 5.4 says TFL is a 'local mechanistic framework describing short-timescale recursive integration'. Short-timescale. Weeks and personalities are not what it describes. And Core 5.4 says the framework does not 'prescribe therapeutic methods, behavioral interventions, or clinical protocols' — so the technical word never means *someone needs help*.

### Worked example

| Sentence | Q1: a `Sim(t)`? | Q2: counted in windows? | Sense | Note |
|---|---|---|---|---|
| Otto's simulation persisted from window 2 to window 5. | yes | yes (windows 2–5, run 4) | technical | |
| The persistent rain closed the Fernmouth market. | no (rain) | no (hours) | everyday | rewrite: *The rain that kept falling all morning closed the Fernmouth market.* |

### Non-example

*Felix's persistent simulations show that he is a determined player.*

It starts with a `Sim(t)`, so it looks technical. But it ends with a claim about Felix's character — *determined* — which is the everyday sense (refusing to give up) attached to a person. The technical term describes how long a simulation stayed active in a record; it says nothing about what kind of person someone is, and the course never uses it that way. Repair: keep the technical part and drop the character claim — *Felix's simulation "my opponent will castle" persisted for 4 windows at θ = 5.*

## Workshop (18 minutes)

### Guided practice

Pairs sort sentences 2, 4 and 5 onto the TECHNICAL / EVERYDAY mats with the teacher. Support: the two-question test is printed on each mat; for each sentence students write the answer to both questions on the strip.

| # | Sentence | Q1 | Q2 | Sense | Why |
|---|---|---|---|---|---|
| 2 | Priya is a persistent seller. | no (a person) | no | everyday | describes a person's character; the technical term never does |
| 4 | Nell kept thinking about the barge all week. | no `Sim(t)` named; a person's thinking | no (a week) | everyday | the everyday idea without the word; a week is not counted in windows, and Core 5.4 describes a short-timescale framework |
| 5 | Marisol's Sim(t) was carried into window 4. | yes | yes | technical | the technical idea without the word |

Discuss sentence 4 aloud: "No *persist* in it at all, but it is the everyday idea: going on and on. Our records count windows of a simulation; nothing in a window record counts a week."

### Independent application

Students sort sentences 6, 7 and 8 alone, then rewrite two of the everyday sentences from the whole set (any two of 1, 2, 4, 6, 8) without *persist* or *persistent*.

| # | Sentence | Expected sense | Expected reason |
|---|---|---|---|
| 6 | Newspaper headline: *Persistent worries need a doctor.* | everyday | about a person's worries over time; the course never diagnoses anyone, and Core 5.4 says TFL does not "prescribe therapeutic methods, behavioral interventions, or clinical protocols" |
| 7 | Arlo's Sim(t) "the depot gate will be open" persisted for 3 windows at θ = 5. | technical | a `Sim(t)`, counted in windows, with the convention named |
| 8 | Felix persisted with the same opening for the whole tournament. | everyday | a habit across days of games, not a `Sim(t)` across windows |

Model rewrites (accept any that keep the meaning and drop the word):
- 1: *The rain that kept falling all morning closed the Fernmouth market.*
- 2: *Priya keeps calling out offers even when customers walk past.*
- 6: *Worries that go on for a long time can be worth talking to a doctor about.* (Students should note the course has nothing to add to this sentence either way.)
- 8: *Felix played the same opening in every game of the tournament.*

## Discussion (7 minutes)

1. "Why can't we use TFL's persistence to support the headline *Persistent worries need a doctor*?"
   *Expected reasoning:* The headline uses the everyday sense (worries lasting over days or weeks). The technical term is about a `Sim(t)` across windows on a short timescale (Core 5.4), and Core 5.4 says the framework does not "prescribe therapeutic methods, behavioral interventions, or clinical protocols". The course never uses TFL to judge whether anyone needs help.
   *Common wrong answer:* "TFL says long persistence is bad, so the headline agrees with it."
   *Response:* Ask where the Core says persistence is bad. It does not; it describes when a simulation stays active. Then read the Core 5.4 sentence aloud. The headline may or may not be good advice; the course has nothing to say about it.
2. "Nell kept thinking about the barge all week. Isn't that just a very long persistence run?"
   *Expected reasoning:* No. A persistence run is counted in windows in a record of one simulation; a week of thinking is described in everyday terms and is not a window record. Core 5.4 describes TFL as a short-timescale framework; stretching a run to a week is not something our records or our rules do.
   *Common wrong answer:* "Yes — a week is just lots of windows."
   *Response:* Ask the student to write the record: which `Sim(t)`, which windows, which E(t) values? There is no such record; the sentence is an everyday description. We do not turn everyday descriptions into technical claims.
3. "Is the sentence *Priya is a persistent seller* wrong?"
   *Expected reasoning:* Not as English. It is an ordinary sentence in the everyday sense. It would be wrong only if someone used it as a course claim — for example, to say Priya's simulations last longer *because* she is persistent.
   *Common wrong answer:* "Yes, we're not allowed to say persistent."
   *Response:* We are allowed; we just keep the senses apart. In our work, *persistence* has one meaning. Outside it, English carries on as normal.

## Exit and Close (4 minutes)

**Exit ticket**
1. Technical or everyday? *Otto's Sim(t) "the ramp will lower first" was active in windows 1–3 at θ = 5.*
2. Technical or everyday? *The persistent fog delayed the ferry all morning.* Rewrite it without the word.
3. Give the two questions of the test.

**Answers**
1. Technical (a `Sim(t)`, counted in windows) — even though the word itself is not used.
2. Everyday. E.g. *The fog, which lasted all morning, delayed the ferry.*
3. Is the thing that lasts a `Sim(t)`? Is it counted in windows?

Close: "We now have the tools — rule, threshold, fading, endings, fair comparison, and the word. Next lesson we use all of them to check someone else's calculation, line by line."

## Support and extension

- **Support.** Give the two questions as a two-step flow strip with a picture cue: a speech-bubble labelled `Sim(t)` for question 1 and a row of numbered window boxes for question 2. For rewrites, give a word bank: *kept, went on, lasted, carried on, all morning, every game, did not stop*.
- **Extension.** Find the word *persistent* in Core 4.1's heading ("Affective Salience and Persistent Thought"). Write a paragraph on whether the Core's own phrase "persistent thought" is used in the technical or the everyday sense in Core 4.1's first sentence ("Persistent thought emerges when affective support stabilizes a simulation strongly enough for it to continue shaping interpretation across multiple windows."), using the two-question test.

## Homework notes

New sentences about Iris Cole at the allotments.

- **Task 1 (2 points).** (a) *Iris is a persistent gardener.* — everyday; (b) *The persistent slugs ate the lettuces again.* — everyday; (c) *Iris's Sim(t) "the hose will kink at the gate" persisted for 2 windows at θ = 5.* — technical; (d) seed-packet slogan *Persistent weeds? Try our tonic.* — everyday. 2 points for all four; 1 point for three.
- **Task 2 (2 points).** Two rewrites without the word, meaning kept, e.g. (a) *Iris keeps working on her plot whatever the weather.* (b) *The slugs came back and ate the lettuces again.* (d) *Weeds that keep coming back? Try our tonic.* 1 point each.
- **Task 3 (1 point).** (c) passes both questions: the thing that lasts is a `Sim(t)`, and it is counted in windows (2, at a stated θ).
