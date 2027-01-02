# Lesson 26 Printout — Finding Persistence In A Trace
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Look at Kerra's trace of the 100 m start from last lesson (Sim(t) "the gun will not fire until at least two seconds after 'set'" in windows 1–4).

For how many windows did the "not for two seconds" simulation stay active in that trace? How long is that in seconds under our 200 ms convention? Can the trace tell us whether it stayed active after window 4?

______________________________________________________________________

## Key idea

A **persistence run** is the number of consecutive windows in which the same identifiable Sim(t) stays active.

- Read the **Sim(t) column only**. Cover the E(t) column.
- **Same content?** Ask: *would the same outcome make both entries come true?* Yes → the run continues. No, or "not given" → the run ends.
- **Count inclusively:** windows 2 to 6 = 6 − 2 + 1 = 5 windows.
- **Seconds** = windows × 0.2 under the 200 ms classroom convention (not a manuscript value). Window n covers (n−1)×0.2 s to n×0.2 s.
- A run at the bottom of a trace may go on after the trace ends: say "at least … windows in this trace".

## Worked example — Bram, semi-final shoot-out

200 ms windows (classroom convention, not a manuscript value). Belief prior: not given.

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

| Run | Sim(t) content | Windows | Length (windows) | Length at 200 ms (classroom convention) | Covers |
|---|---|---|---|---|---|
| A | ball to my left | 2–6 | 6 − 2 + 1 = 5 | 5 × 0.2 = 1.0 s | 0.2–1.2 s |
| B | ball to my right | 7–8 | 8 − 7 + 1 = 2 | 2 × 0.2 = 0.4 s | 1.2–1.6 s (at least 2 windows in this trace) |

Window 4, "it's going left", is the same content: the ball going to Bram's left makes both true.

**Not like this.** Rory: "Run A is windows 2–7, 6 windows (1.2 s), because E(t) was still high in window 7." Rory read the E(t) column. In window 7 the content changed to "right", so a different simulation was active.

## Practice — Tam at the lighting desk (partly completed)

200 ms windows (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | actor walks to centre stage | not given | not given | watching centre stage, hand near the fader | low |
| 2 | actor takes a breath to speak | in rehearsal the cue line was "Goodnight, Harbourtown" | the lights will go down when the actor says "Goodnight, Harbourtown" | breath taken, rehearsal cue on "Goodnight, Harbourtown", lights down on that line: fingers on the fader | medium |
| 3 | actor says "Good…" | not given | the lights will go down when the actor says "Goodnight, Harbourtown" | "Good…" spoken, lights down on "Goodnight, Harbourtown": ready to slide | medium |
| 4 | actor pauses | not given | lights down on "Goodnight" | actor pausing, lights down on "Goodnight": holding still | medium |
| 5 | actor looks at the floor | not given | the lights will go down when the actor says "Goodnight, Harbourtown" | actor looking down, lights down on the line still expected: holding | medium |
| 6 | actor steps forward and starts to bow | not given | the actor will skip the line and the cue will come on the bow | bow starting, line skipped: move to the bow cue | high |
| 7 | actor bowing | not given | the actor will skip the line and the cue will come on the bow | bowing, cue now: sliding the fader | high |

Test: *Would the same outcome make both come true?*

| Run | Sim(t) content | Windows | Length (windows) | Length at 200 ms | Covers |
|---|---|---|---|---|---|
| A | lights down on "Goodnight, Harbourtown" | 2– | | | |
| B | | | | | |

Window 4 — same content or new? Because: ____________________________________________

## On your own — Meraud at the science club

200 ms windows (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | the balloon on the tank's nozzle starts to swell | not given | not given | balloon swelling: watching | low |
| 2 | the balloon is the size of a football | the club leader's rule: stop filling at the size of a football | not given | football-sized, stop-at-football rule: keep watching | low |
| 3 | the balloon's skin stretches thin and shiny | last week a balloon this shiny burst at the club | the balloon will burst within the next few seconds | thin and shiny, one this shiny burst last week, burst soon: cover ears | medium |
| 4 | the skin shinier still | not given | the balloon will burst within the next few seconds | shinier, burst soon: ears covered | medium |
| 5 | the balloon creaks as it grows | not given | it'll pop any second now | creaking, burst soon: step back | medium |
| 6 | the balloon keeps growing | not given | the balloon will burst within the next few seconds | still growing, burst soon: step further back | medium |
| 7 | the balloon's size holding | not given | the balloon will burst within the next few seconds | size holding, burst still expected: waiting | medium |
| 8 | the tank's hiss stops | the tank ran empty at last week's club | the balloon will stay this size because the tank is empty | hiss stopped, tank ran empty last week, balloon staying this size: uncover ears | medium |
| 9 | the nozzle stays silent | not given | the balloon will stay this size because the tank is empty | nozzle silent, balloon staying this size: tie the balloon | medium |

1. Is window 5 the same content as window 4? Use the test. ________________________________

2. Fill the run table.

| Run | Sim(t) content | Windows | Length (windows) | Length at 200 ms | Covers |
|---|---|---|---|---|---|
| A | | | | | |
| B | | | | | |

3. Why did run A end? (Look at the Sim(t) and Input(t) columns, not E(t).) ________________________________

## Exit ticket

1. Sim(t) "the 12 will come round the bend first" is active in windows 4–12. How many windows is that, and how long at 200 ms (label the convention)?

   ____________________________________________________________________

2. Window 7 says "the bus round the bend will be the 12". Is that the same content as the entry above? Give the test.

   ____________________________________________________________________

3. E(t) is high in windows 4–15. Does that make the run 12 windows long? Why or why not?

   ____________________________________________________________________
