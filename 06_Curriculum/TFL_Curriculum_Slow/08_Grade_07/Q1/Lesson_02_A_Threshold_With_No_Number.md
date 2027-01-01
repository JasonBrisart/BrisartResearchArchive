# Lesson 2 — A Threshold With No Number
**Grade 7** · Persistence Is Not Accuracy · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | How can we use a threshold the Core names but never sets? |
| **By the end** | Students code described intensity levels as numbers with a given coding card, apply a stated persistence threshold with the "at or above" rule and the run-counting rule to find a persistence run, convert it to seconds under the 200 ms convention, and label every number the Core does not give as a classroom convention. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure ("A persistence threshold determines whether a simulation remains active into the next cycle."; "offered only as a notational summary"); Core 4.6 Scope of Empirical Specification ("parameter values") |
| **Before** | [Lesson 1 — Reading The Persistence Rule](Lesson_01_Reading_The_Persistence_Rule.md) |
| **After** | [Lesson 3 — Which Way The Threshold Goes](Lesson_03_Which_Way_The_Threshold_Goes.md) |
| **Student material** | [Printout](Printouts/Lesson_02_Printout.md) · [Homework](Homework/Lesson_02_Homework.md) |
| **Materials** | Printout (the Core 2.5 paragraph; the conventions box C1–C3 and C6; three coding cards; Arlo's, Priya's and Felix's window descriptions; run tables with headings); a strip of card per student to slide down the windows; board space for a number line 0–10 with a marker at θ |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Core 2.5 lists the "minimal parameter structure" of TFL. One item is a threshold: "A persistence threshold determines whether a simulation remains active into the next cycle." The Core gives it no value, and gives no scale for E(t) either. The compact form of the rules "is offered only as a notational summary" (Core 2.5) — there is no equation with numbers in either edition. This is source tension 2 (no numbers): the Core names the parts but gives no values.

To work with records we must choose numbers ourselves and say so every time. Core 4.6 permits adaptations "at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels" — so choosing a value is allowed, but the value is ours, not the Core's.

**Definitions taught today.**
- **coding scale**: a classroom convention that turns a described level into a number; this year E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case).
- **persistence threshold**: the level of E(t) at or above which a simulation is carried into the next window; Core 2.5 names it but gives no value.

**Conventions introduced today** (the wording students copy):
- **C1 Coding scale.** "E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case)." (classroom convention, not a manuscript value) Each case comes with a coding card that gives the number for each description.
- **C2 Threshold.** "The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ." (classroom convention, not a manuscript value) θ is our symbol; the Core has none.
- **C3 Run-counting rule.** "A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active." (classroom convention, not a manuscript value) Records show E(t) only for windows in which the simulation is active.
- **C6 Seconds** (carried from Grade 6). "One window is treated as 200 ms; seconds = windows × 0.2." (classroom convention, not a manuscript value)

One more case the rule must cover, applied the same way in every later key: if a record stops while the last recorded E(t) is still at or above θ, the simulation would be carried on, but the record does not show it; write the run as "at least *n* windows in this record".

**The misunderstanding this lesson prevents.** Two of them. First, M8: after an hour of θ = 5, students start saying "the Core says the threshold is 5". It does not; every use of 5 gets its label. Second, a counting slip: the window whose E(t) falls below θ is still *in* the run — the simulation is active there, because it was carried in from the window before; it is simply not carried *out*.

## Opening Problem (6 minutes)

Board:

> Core 2.5: "A persistence threshold determines whether a simulation remains active into the next cycle."
>
> *Arlo Penn, tram Line 2. Window 1 of his expectation "the tram ahead will be held at Mill Junction": he is described as **tense**.*

Ask: "Will Arlo's expectation be carried into window 2? Use only the Core sentence and the record."

Likely answers:
- "Yes, tense is quite high." Ask: high compared with what? Where in the Core is the line?
- "Can't tell — the Core doesn't say where the threshold is." This is the answer to build on. Write on the board: *named, not numbered*.
- "It depends on the person." Acknowledge that Core 5.3 does talk about differences between people (Lesson 27 comes back to it), but the question is whether the Core gives us a number — it does not.

## Mini-Lesson (10 minutes)

Script (teacher's words):

> The Core names a threshold and gives it no number. So we will choose numbers, write them down, and label them. Three choices. First, a coding scale: each case comes with a card that turns words like *tense* into a number from 0 to 10. Second, a threshold θ, which we set at 5 unless a task says otherwise, and a word that matters: *at or above*. E(t) of exactly 5 carries. Third, one counting rule. A simulation is active in the window where it forms. It is carried into the next window if E(t) in this window is at or above θ. When E(t) drops below θ, the simulation is still active in *that* window — it was carried in — but it is not carried out. The run is the number of active windows.

Draw a number line 0–10 with a flag at 5. Every one of these choices is ours. Say aloud: "classroom convention, not a manuscript value".

### Worked example

Arlo, tram Line 2. `Sim(t)`: "the tram ahead will be held at Mill Junction". θ = 5 (classroom convention, not a manuscript value).

Coding card for Arlo's shift (C1, classroom convention, not a manuscript value): 0 no intensity described · 2 calm · 4 watchful · 5 uneasy · 6 tense · 7 very tense · 8 alarmed · 10 the sharpest alarm in his shift account (a cyclist crossing the rails at Beacon Stop earlier that morning).

| Window | Described | E(t) coded | At or above θ = 5? | Active in this window? | Carried into the next? |
|---|---|---|---|---|---|
| 1 | alarmed | 8 | yes | yes (forms here) | yes |
| 2 | very tense | 7 | yes | yes | yes |
| 3 | tense | 6 | yes | yes | yes |
| 4 | uneasy | 5 | yes (at) | yes | yes |
| 5 | watchful | 4 | no | yes (carried in from 4) | no |

Run = 5 windows (windows 1–5). In seconds: 5 × 0.2 = 1.0 s (C6, classroom convention, not a manuscript value). The record shows no E(t) for window 6 because the simulation is not active there.

### Non-example

A student writes: *Run = 4, because in window 5 E(t) is 4, which is below the threshold, so window 5 doesn't count.*

Why it is wrong: θ decides whether the simulation is **carried into the next window**, not whether it is active in this one. Window 4 had E(t) = 5, at θ, so the simulation was carried into window 5 and is active there. E(5) = 4 only means it is not carried into window 6. The student has counted carries (4) instead of active windows (5).

## Workshop (18 minutes)

### Guided practice (partly completed)

Priya Desai, cheese seller at the Saturday market. `Sim(t)`: "the cheese wire will snap on the next cut". θ = 5 (classroom convention, not a manuscript value).

Coding card for Priya's morning (C1, classroom convention, not a manuscript value): 0 no intensity described · 3 settled · 5 edgy · 6 nervous · 8 very nervous · 10 the strongest moment in her morning account (a stack of crates toppling at 8:10).

| Window | Described | E(t) coded | At or above θ? | Active? | Carried into the next? |
|---|---|---|---|---|---|
| 1 | nervous | 6 | yes | yes (forms) | yes |
| 2 | nervous | 6 | yes | yes | ___ |
| 3 | edgy | ___ | ___ | yes | ___ |
| 4 | settled | ___ | ___ | ___ | ___ |

Do row 3 together ("edgy is 5 on Priya's card; 5 is at θ, so carried"). Pairs finish row 4 and write the run and seconds. Sentence starter: *The simulation is active in window __ because E(__) = __ is at or above θ. It is not carried out of window __ because E(__) = __ is below θ. Run = __ windows = __ s at 200 ms (classroom convention, not a manuscript value).*

Answers: row 2 carried yes; row 3 E = 5, at or above yes, carried yes; row 4 E = 3, no, active yes (carried in from 3), carried no. **Run = 4 windows; 4 × 0.2 = 0.8 s.**

### Independent application

(a) Felix Moreau, 12, at Fernmouth Junior Chess Club, 10 minutes on his clock. `Sim(t)`: "the clock will be pressed before I write my move". Coding card for Felix's game (C1, classroom convention, not a manuscript value): 0 no intensity described · 2 relaxed · 4 a little uneasy · 7 anxious · 10 the strongest moment in his game account (his flag nearly falling in the last round). Window 1: *a little uneasy*. θ = 5.

(b) Priya again, later that morning. `Sim(t)`: "the next customer will ask to taste the blue cheese". Windows 1–3 described *edgy*, *edgy*, *nervous*; the record ends after window 3. Use Priya's card above. θ = 5.

Expected answers:
- (a) E(1) = 4, below θ. The simulation forms and is active in window 1, and is not carried into window 2. **Run = 1 window** (0.2 s at 200 ms, classroom convention, not a manuscript value). A run is never 0 for a simulation that formed.
- (b) E = 5, 5, 6: all at or above θ, so it is carried out of every recorded window. **Run = at least 3 windows in this record** (at least 0.6 s). Writing "3" with no "at least" loses the point in later keys.

## Discussion (7 minutes)

1. "A classmate's notes say: *Core 2.5 sets the persistence threshold at 5.* What should the note say?"
   *Expected reasoning:* Core 2.5 names "A persistence threshold" and gives no value. 5 is our classroom convention; Core 4.6 permits choosing "parameter values". The note should read: *θ = 5 (classroom convention, not a manuscript value); Core 2.5 names the threshold.*
   *Common wrong answer:* "It's fine — we use 5 all the time, so it must be the real one."
   *Response:* Hand out the Core 2.5 paragraph and ask the class to find any digit in it. There is none. Using a number often does not move it into the source.
2. "Priya's coding card puts *edgy* at 5. If another coder put *edgy* at 4, what would change in the guided practice?"
   *Expected reasoning:* E(3) would be 4, below θ, so the simulation would be active in window 3 but not carried into window 4. The run would be 3, not 4. The coding card is part of the result, which is why it is labelled.
   *Common wrong answer:* "Nothing changes; the words are the same."
   *Response:* Run the rule again on the board with E(3) = 4. Same words, different card, different run. That is exactly why we print the card with every record.
3. "Felix's run is 1. Does that mean his E(t) did nothing?"
   *Expected reasoning:* No. E(t) did its one job: below θ, it did not support carrying the simulation forward. The simulation still formed and still said what it said; E(t) never decided that.
   *Common wrong answer:* "His simulation didn't really happen because it was below the threshold."
   *Response:* Point to C3: a simulation is active in the window where it forms. The threshold is about the next window, not about whether the simulation exists.

## Exit and Close (4 minutes)

**Exit ticket**
1. E(t) by window: 7, 5, 6, 2. θ = 5. Which windows carry the simulation forward? What is the run?
2. Fill the label: "θ = 5 ( ____________________ )."
3. A record ends after window 3 with E(3) = 6 and θ = 5. How do we write the run?

**Answers**
1. Windows 1, 2 and 3 carry it forward (7, 5, 6 are at or above 5); window 4 is active but does not carry it. Run = 4.
2. classroom convention, not a manuscript value (Core 2.5 names a threshold but gives no value).
3. "At least 3 windows in this record."

Close: "Today the threshold was fixed at 5. Next lesson we move it — and find out which way the run goes."

## Support and extension

- **Support.** Give the number line 0–10 with a strip of red card covering 0–4 and green covering 5–10 (θ = 5). Students place a counter for each window's E(t): green means *carried out*, red means *not carried out*. Then they count every window that has a counter: that is the run.
- **Extension.** Core 2.5 calls the threshold "a persistence boundary for simulation carry-over" in its second paragraph. Our rule says "at or above". Write the rule a second way, "above" (strictly). Recompute Arlo's run with "above 5". (E(4) = 5 would no longer carry: active windows 1–4, run 4.) Explain why the class must pick one wording and keep it, and why neither wording is in the Core.

## Homework notes

New case: Dov Brenner, library van driver, expects "the van's left rear tyre will need air before the first stop". Coding card for Dov's day: 0 no intensity described · 3 calm · 5 uneasy · 6 worried · 8 very worried · 9 alarmed · 10 the strongest moment in his day account (a lorry pulling out at the Fern Road bridge). Windows: worried, alarmed, uneasy, calm. θ = 5.

- **Task 1 (2 points).** Coded values 6, 9, 5, 3. 2 points for all four; 1 point for three correct.
- **Task 2 (2 points).** Carried out of windows 1, 2, 3; window 4 active (carried in from 3, E(3) = 5 is at θ) but not carried out. Run = 4 windows; 4 × 0.2 = 0.8 s at 200 ms. 1 point for the run, 1 point for the seconds with the convention labelled. Error carried forward: a wrong code in Task 1 followed by a correct run from that code earns the Task 2 points.
- **Task 3 (1 point).** Conventions: the coding card / 0–10 scale, θ = 5, 200 ms. From the Core: only that a persistence threshold exists (Core 2.5). All three conventions named for the point.
