# Lesson 26 — Finding Persistence In A Trace
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | In which windows did the same simulation stay active? |
| **By the end** | Students mark every persistence run in a finished trace, decide with a stated test whether a reworded Sim(t) is the same content, give each run's length in windows and in seconds under a labelled convention, and refuse to use E(t) to decide where a run ends. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 5.1 Quantifying Simulation Strength |
| **Before** | [Lesson 25 — The Five Column Trace](Lesson_25_The_Five_Column_Trace.md) |
| **After** | [Lesson 27 — Same Content, Different Persistence](Lesson_27_Same_Content_Different_Persistence.md) |
| **Student material** | [Printout](Printouts/Lesson_26_Printout.md) · [Homework](Homework/Lesson_26_Homework.md) |
| **Materials** | Printout (Bram's eight-window semi-final trace; Tam's seven-window trace; Ines's nine-window trace; run-marking table); a highlighter per student; the board trace of Kerra from Lesson 25 |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lesson 25 built traces. This lesson reads them for one thing: **persistence**, a simulation staying active from one window into the next (Lesson 4). Core 2.3 says affect's role is "restricted to determining whether simulated content remains active across temporal windows or is released, replaced, or allowed to decay", and Core 2.5 states the rule `Persistence of Sim(t) into the next cycle depends on E(t)`. A trace makes persistence countable.

**Definition taught today.** A **persistence run** is the number of consecutive windows in which the same identifiable Sim(t) stays active.

Three decisions make up the skill:

1. **Is this the same content?** Use one test: *would the same outcome make both entries come true?* "The ball will go to my left" and "it's going left" are both made true by the ball going to Bram's left, so they are the same content in different words. "The ball will go to my right" is made true by a different outcome, so it is new content and starts a new run. This test only works on entries that pass the identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement, Lesson 17); that is why Core 5.1 describes simulation strength "only through the persistence of identifiable content across windows".
2. **Where does the run start and end?** At the first and last consecutive windows holding that content. A "not given" window or a window with different content ends a run.
3. **How long is it?** Count windows inclusively: windows 2 to 6 is 6 − 2 + 1 = 5 windows. Under the 200 ms classroom convention (classroom convention, not a manuscript value), 5 windows = 5 × 0.2 = 1.0 s, covering 0.2 s to 1.2 s. The seconds figure belongs to the convention; the window count is what the trace itself shows.

**The misunderstanding this lesson prevents.** Students look at the E(t) column to decide where a run ends: "E(t) was still high in window 7, so the simulation was still going." But E(t) is the persistence *condition*, not a record of which content was active. A run is read from the Sim(t) column only. High E(t) with changed content means a new simulation is active, not that the old one continued. This also prevents the Lesson 12 slip, "a window is 200 ms, so the simulation lasted 200 ms": a run is counted in windows, and its length in seconds is windows × window length.

## Opening Problem (6 minutes)

Put Kerra's trace of the 100 m start from Lesson 25 back on the board (four windows, Sim(t) "the gun will not fire until at least two seconds after 'set'" in every row). Ask:

> "For how many windows did Kerra's 'not for two seconds' simulation stay active in this trace? How long is that in seconds under our convention? Can this trace tell us whether it stayed active after window 4?"

Likely answers:
- "4 windows, 0.8 s." Correct, with the convention label. Ask them to say where 0.8 s comes from (4 × 0.2).
- "200 ms." This is the Lesson 12 slip: the window length is not the simulation's duration. Ask: how many windows had the entry?
- "It probably carried on." Push: the trace stops at window 4. A trace shows only the windows it records; anything after is not given.

## Mini-Lesson (10 minutes)

Script: "To find a run, read down the Sim(t) column only. For each entry ask: would the same outcome make this come true as the entry above? If yes, the run continues. If the outcome is different, or the cell is 'not given', the run stops. Then count inclusively and convert under our convention."

### Worked example

Bram, the semi-final shoot-out, his second penalty of the evening. 200 ms windows (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | striker jogs to her mark, eyes on the ball | she took her first-round penalty to his left | not given | striker at her mark, she went left in the first round: watching, balanced | medium |
| 2 (0.2–0.4 s) | her shoulders dip toward his left as she sets off | not given | the ball will go to my left | shoulders dipping left, ball coming left: weight onto left foot | high |
| 3 (0.4–0.6 s) | she leans toward his left as she runs in | not given | the ball will go to my left | leaning left on the run, ball coming left: left knee bending | high |
| 4 (0.6–0.8 s) | standing foot lands with toes toward his left | not given | it's going left | toes toward his left, ball going left: ready to push off left | high |
| 5 (0.8–1.0 s) | kicking leg swings through | not given | the ball will go to my left | leg swinging through, ball coming left: starting to push left | high |
| 6 (1.0–1.2 s) | her ankle turns at the last moment | not given | the ball will go to my left | ankle turning, ball still coming left: push-off left begun | high |
| 7 (1.2–1.4 s) | ball struck, heading to his right | not given | the ball will go to my right | ball struck toward his right, ball going right: trying to check the dive, reaching right | high |
| 8 (1.4–1.6 s) | ball low to his right | not given | the ball will go to my right | ball low on his right, ball going right: stretching right with one hand | high |

Steps:
1. Window 1: Sim(t) not given → no run.
2. Window 2: "the ball will go to my left" → run A starts.
3. Window 4: "it's going left". Same outcome (ball to his left) makes it true → same content; run A continues.
4. Windows 5 and 6: same content → run A continues. (Window 6's input, the turning ankle, did not change the Sim(t) entry; that is the trace's record, and we do not add to it.)
5. Window 7: "the ball will go to my right". A different outcome → run A ends at window 6; run B starts.
6. Window 8: same as 7 → run B continues to the end of the trace.

| Run | Sim(t) content | Windows | Length (windows) | Length at 200 ms (classroom convention) | Covers |
|---|---|---|---|---|---|
| A | ball to my left | 2–6 | 6 − 2 + 1 = 5 | 5 × 0.2 = 1.0 s | 0.2–1.2 s |
| B | ball to my right | 7–8 | 8 − 7 + 1 = 2 | 2 × 0.2 = 0.4 s | 1.2–1.6 s |

Run B may continue after window 8; the trace does not say. Write it as "at least 2 windows in this trace" if asked how long it lasted.

### Non-example

Rory writes: "Run A is windows 2–7, 6 windows (1.2 s), because E(t) was still high in window 7, so Bram's simulation was still going."

Why it is wrong: Rory read the run from the E(t) column. In window 7 the Sim(t) content changed to "right". Same E(t) with different content shows a *different* simulation active, not the same one continuing. A run is read from Sim(t); E(t) is what Core 2.5 says persistence "depends on", not the record of what persisted.

## Workshop (18 minutes)

### Guided practice

Tam, stage crew at the Harbourtown School play, waits at the lighting desk for the "lights down" cue. 200 ms windows (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | actor walks to centre stage | not given | not given | watching centre stage, hand near the fader | low |
| 2 | actor takes a breath to speak | in rehearsal the cue line was "Goodnight, Harbourtown" | the lights will go down when the actor says "Goodnight, Harbourtown" | breath taken, rehearsal cue on "Goodnight, Harbourtown", lights down on that line: fingers on the fader | medium |
| 3 | actor says "Good…" | not given | the lights will go down when the actor says "Goodnight, Harbourtown" | "Good…" spoken, lights down on "Goodnight, Harbourtown": ready to slide | medium |
| 4 | actor pauses | not given | lights down on "Goodnight" | actor pausing, lights down on "Goodnight": holding still | medium |
| 5 | actor looks at the floor | not given | the lights will go down when the actor says "Goodnight, Harbourtown" | actor looking down, lights down on the line still expected: holding | medium |
| 6 | actor steps forward and starts to bow | not given | the actor will skip the line and the cue will come on the bow | bow starting, line skipped: move to the bow cue | high |
| 7 | actor bowing | not given | the actor will skip the line and the cue will come on the bow | bowing, cue now: sliding the fader | high |

Supports: a run table with headings already printed (Run · Sim(t) content · Windows · Length in windows · Length at 200 ms); the test written at the top: "Would the same outcome make both come true?"

Do window 4 together: "lights down on 'Goodnight'" is made true by the lights going down on that line, the same outcome as windows 2–3, so the run continues. Pairs finish.

Answers:

| Run | Sim(t) content | Windows | Length (windows) | Length at 200 ms | Covers |
|---|---|---|---|---|---|
| A | lights down on "Goodnight, Harbourtown" | 2–5 | 4 | 0.8 s | 0.2–1.0 s |
| B | line skipped, cue on the bow | 6–7 | 2 | 0.4 s | 1.0–1.4 s |

### Independent application

Ines at the Corner Loaf, watching a loaf through the oven door (nine windows on the printout). Students mark the runs, decide on the reworded window, and give lengths.

The trace (as printed): Sim(1) and Sim(2) not given; Sim(3) "the crust will turn dark brown within the next minute"; Sim(4) same; Sim(5) "it'll be dark brown in under a minute"; Sim(6), Sim(7) same as window 3; Sim(8) "the crust will stay golden because the oven has cooled"; Sim(9) same as window 8. Input(8) is "the oven light flickers off". E(t) is medium in windows 3–9.

Expected answer:
- Window 5 is the same content: the crust reaching dark brown within the minute makes both true.
- Run A: windows 3–7 = 5 windows = 1.0 s at 200 ms (0.4–1.4 s).
- Run B: windows 8–9 = 2 windows = 0.4 s at 200 ms (1.4–1.8 s), at least 2 in this trace.
- Run A ends at window 8 because the content changed (with new input, the light flickering off, and a new memory brought forward), not because E(t) changed: E(t) is medium from window 3 to window 9.

## Discussion (7 minutes)

1. "In Ines's trace E(t) stays medium from window 3 to window 9, but the simulation changes at window 8. What does that tell us about using E(t) to find runs?"
   *Expected reasoning:* A run's end is read from the content. Content can change while E(t) stays the same (here, because new input arrived).
   *Common wrong answer:* "Then E(t) doesn't do anything."
   *Response:* Core 2.3 gives E(t) a job (whether content stays active); this trace shows content being *replaced* by new content, which Core 2.3 also names ("released, replaced, or allowed to decay").
2. "If we switched to the 250 ms convention, which numbers in Bram's run table would change and which would not?"
   *Expected reasoning:* The window counts (5 and 2) stay; the seconds change to 1.25 s and 0.5 s. The window count is what the trace records; seconds depend on the chosen convention.
   *Common wrong answer:* "The number of windows would change too."
   *Response:* That happens when we divide a stretch of *time* into windows (Lesson 11); here the windows are already fixed in the trace, so only the conversion to seconds changes.
3. "Anya says Tam's window 4, 'lights down on "Goodnight"', is too short to count. Is she right?"
   *Expected reasoning:* Length of wording does not matter; the test is whether one outcome makes both entries true. It passes the identifiability rule (a second reader could check whether the lights went down on that line).
   *Common wrong answer:* "Yes: a shortened entry might mean something else, so the run should end."
   *Response:* Agree that an entry like "something with the lights" would fail and end the run; then apply the same-outcome test aloud: the lights going down on that line makes both entries true, so window 4 stays in the run.

## Exit and Close (4 minutes)

**Exit ticket**
1. Sim(t) "the 12 will come round the bend first" is active in windows 4–12. How many windows is that, and how long at 200 ms (label the convention)?
2. Window 7 says "the bus round the bend will be the 12". Is that the same content as the entry above? Give the test.
3. E(t) is high in windows 4–15. Does that make the run 12 windows long? Why or why not?

**Answers**
1. 12 − 4 + 1 = 9 windows; 9 × 0.2 = 1.8 s under the 200 ms classroom convention.
2. Yes: the same outcome (the 12 being the first vehicle round the bend) makes both true.
3. No. The run is read from Sim(t); E(t) staying high does not show which content was active in windows 13–15.

Close: "A run tells us how long one simulation stayed active in this record. Next lesson we hold everything else still and change only E(t), to see what that does to the run."

## Support and extension

- **Support.** Give students a ruler and have them slide it down the Sim(t) column only, covering the E(t) column with a folded strip of paper. For the same-content test, provide a two-box card: "Entry above comes true if …" / "This entry comes true if …"; same outcome → same run.
- **Extension.** Core 5.1 says that where neither persistence of identifiable content nor influence on ambiguity-sensitive behaviour "remains visible, the notion loses its interpretive footing". Take Bram's trace and replace every Sim(t) with "something about the ball". Explain in three sentences why no run can now be found, and what that does to any claim about how strong his simulation was.

## Homework notes

The homework gives a ten-window trace of Otto, a safety spotter at the Harbourtown kite festival, watching the red kite in a gusty wind.

1. *(2 points)* Runs: Sim(t) "the red kite will dive into the sea" windows 3–8 (window 6 reads "it's going to end up in the water": the same outcome, the kite in the sea, makes both true, so it is the same content); Sim(t) "the red kite will land on the sand dunes" windows 9–10. 1 point per correctly bounded run, with window 6 kept in run A.
2. *(2 points)* Lengths: run A 6 windows = 1.2 s at 200 ms; run B 2 windows = 0.4 s (at least 2 in this trace). 1 point each; the convention must be labelled once for full marks.
3. *(1 point)* Under 250 ms (classroom convention): run A = 6 × 0.25 = 1.5 s; the count of 6 windows does not change.
