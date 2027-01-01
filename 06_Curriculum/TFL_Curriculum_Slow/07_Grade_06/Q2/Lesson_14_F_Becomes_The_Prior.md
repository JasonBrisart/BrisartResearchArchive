# Lesson 14 — F Becomes The Prior
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

| | |
|---|---|
| **Question** | How does one window's outcome shape the next window? |
| **By the end** | Students read a three-window trace, draw the arrow from each F(t) into the next window, name the entry in the next window that shows it, and tell the window-to-window prior apart from the belief prior. |
| **Source** | Core 2.1 Core Variables (F(t) bullet and table row); Core 2.2 Loop Structure; Core 2.4 Belief as Structural Prior (for the contrast) |
| **Before** | [Lesson 13 — Inside One Window](Lesson_13_Inside_One_Window.md) |
| **After** | [Lesson 15 — Evaluating A Window Claim](Lesson_15_Evaluating_A_Window_Claim.md) |
| **Student material** | [Printout](Printouts/Lesson_14_Printout.md) · [Homework](Homework/Lesson_14_Homework.md) |
| **Materials** | Printout (three three-window traces: Kofi, Mara, Ines; arrow boxes; the ‘prior or belief prior?’ sort); coloured pencils (one colour for arrows) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Lesson 13 ended a window at F(t). Core 2.2 says what happens next: "The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating." The Core 2.1 table says the same thing about F(t): it is the state of the present cycle "serving as the prior for what follows". In the loop summary these are the words *propagate*, *update* and *reloop*.

Terms taught today:
- **trace** — a record of consecutive windows, one row per window.
- **prior** — the state carried forward from one window that shapes the next.

What ‘shapes the next window’ looks like in a trace: something in F(n) shows up as the starting point for window n + 1 — most often in what Sim(n + 1) expects (Core 2.2 names "subsequent simulation"), and sometimes in what the character is doing as window n + 1 begins. Students learn to point to the exact entry.

Two things that are **not** the prior:
- **Minfo(t)** is memory content brought forward because it is relevant now. It can come from long ago; it is not the outcome of the window just before. ("Brought forward" in both phrases is a word trap; name it.)
- **The belief prior** is "a stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity, operating across cycles rather than within any single one" (Core 2.1). It is built up over many cycles and does not change window to window, which is why it has no (t). The prior from F(t) is new every window. Same word, different job; this is the misunderstanding the lesson exists to prevent.

Times. Today's traces do not put seconds on the windows. Under our 200 ms convention (classroom convention, not a manuscript value) three windows would be 0.6 s, which may feel short for some of these events. That is a reminder that the convention is a practice number; today the question is only what carries from one window to the next, which does not depend on the window length.

E(t) is left out of today's traces on purpose: it governs whether Sim(t) persists (Core 2.5), which is a Quarter 4 topic for traces. Nothing in today's arrows comes from E(t).

## Opening Problem (6 minutes)

Board, two rows only:

| Window | Input(t) | Sim(t) | F(t) |
|---|---|---|---|
| 1 | the ball clips the net cord and drops on Kofi's side | the ball will roll along the net toward the post | ball dropped on my side, the last net-cord ball rolled to the post, rolling to the post expected — run toward the post |
| 2 | the ball is slowing about 2 m from the post; Kofi is already running | ? | ? |

Ask: ‘Why is Kofi 'already running' at the start of window 2? And what might he expect in window 2?’

Likely answers and responses:
- *‘Because F(1) said run.’* — Yes: window 1's outcome is the starting point of window 2.
- *‘He expects to get the ball.’* — Ask for something checkable that follows from where window 1 left off: the ball stopping at the post.
- *‘Because he's a good ball boy.’* — Ask which entry in the trace says that. None; the trace gives F(1).

## Mini-Lesson (10 minutes)

Script:

> A window ends with F, the single outcome. That outcome doesn't vanish. Core 2.2 says it is propagated forward as a prior that conditions what comes next. A prior is just the state you start the next window from. Today we draw that as an arrow, and we always name the entry at the arrow's tip.

Write the definitions of **trace** and **prior**. Then on the board, write "prior" and "belief prior" side by side with three rows: *made when?* (each window / over many cycles), *changes?* (every window / steady), *has (t)?* (comes from F(t) / no).

### Worked example

Kofi's full trace:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | the ball clips the net cord and drops on Kofi's side | earlier in this match, a ball that dropped off the net cord rolled slowly along the net to the post | the ball will roll along the net toward the post | ball dropped on my side, the last net-cord ball rolled to the post, rolling to the post expected — run toward the post |
| 2 | the ball is slowing about 2 m from the post; Kofi is already running | the post has a raised base that stops balls | the ball will stop against the post base | ball slowing near the post, the base stops balls, stop at the base expected — slow down and crouch |
| 3 | the ball stops against the post base; Kofi is crouched beside it | the umpire wants the court clear before the next serve | I can scoop the ball up in one move | ball still at the post, Kofi crouched, court must be clear before the serve, one-move scoop expected — scoop it and run back |

Arrows, each with the entry at the tip:
- **F(1) → window 2.** F(1) ‘rolling to the post expected — run toward the post’ shows in Input(2) ‘Kofi is already running’ and in Sim(2), which is about the *post* — the place F(1) settled on. Without F(1), Sim(2) could have been about any part of the net.
- **F(2) → window 3.** F(2) ‘slow down and crouch’ shows in Input(3) ‘Kofi is crouched beside it’, and Sim(3) ‘scoop the ball up in one move’ only makes sense for someone already crouched at the ball.

Stated answer: each window starts from the last window's F(t); the clearest tip of each arrow is the next Sim(t), as Core 2.2's "conditions subsequent simulation" says.

### Non-example

Rory (fictional classmate) writes: *The prior for window 2 is Minfo(2), ‘the post has a raised base’, because memory is what comes from before.*

It looks right because Minfo is "brought forward" and is about the past. It is wrong because Minfo(2) is stored knowledge about tennis posts that Kofi could have had for years; it is not the outcome of window 1. The prior for window 2 is F(1). Minfo(2) and F(1) both feed window 2, but only F(1) is ‘the resulting state … propagated forward’ (Core 2.2).

## Workshop (18 minutes)

### Guided practice

**Mara at the Pier Road stop, 8:08 on a morning of heavy rain.** This is a different morning from Lesson 5's 8:04 fog, when the pale shape turned out to be the laundry van; say so when you hand out the trace. Written once above the table (not a column): *Mara's belief prior: the 12 is always the first vehicle round the bend after 8:00.*

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | a large pale shape comes round the bend through the rain, about 80 m away | the 12 is painted cream | the 12 is coming round the bend | pale shape in the rain, the 12 is cream, the 12 expected — get ready |
| 2 | the shape is about 40 m away; its headlights are low and wide | yesterday the 12 slowed right down about 30 m before the stop | it will slow and pull in at the stop | shape at 40 m, the 12 slowed here yesterday, pulling in expected — step towards the kerb |
| 3 | the shape slows; a red stripe shows along its side | the 12 has a red stripe | the doors will open in front of me | slowing, red stripe like the 12's, doors expected in front of me — bag up, ready to board |

Support (printout): arrow boxes with the frame ‘F(__) says ___. In window __ this shows in the ___ entry: ___.’

Do F(1) → window 2 together: *F(1) says ‘the 12 expected — get ready’. In window 2 this shows in the Sim(t) entry: ‘it will slow and pull in at the stop’ — an expectation about a bus, not a van.*

Then pairs do F(2) → window 3: *F(2) says ‘step towards the kerb’. In window 3 this shows in the Sim(t) entry ‘the doors will open in front of me’ — she expects them in front of her because she has stepped to the kerb.* Accept Input(3) if the student explains it (the shape slowing is consistent with what F(2) expected), but press for Sim(3).

Then ask: ‘Where is the belief prior's arrow?’ Expected: it does not go from one row to the next. It sits above the whole trace and bears most clearly on window 1, where the input is unclear — a pale shape through heavy rain (Core 2.4: it constrains retrieval and simulation "under ambiguity"). It was there before window 1 and is still there after window 3.

### Independent application

**Ines at the Corner Loaf**, opening the oven:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | the oven door swings open; one corner of the loaf's crust is dark brown | the back left corner of this oven runs hot | the dark corner will be burnt underneath | dark corner at the hot spot, burnt underneath expected — check underneath first |
| 2 | Ines tilts the tray; the underside of that corner is black | a burnt corner can be cut off and the loaf still sold | the rest of the loaf will be fine once the corner is cut off | corner black underneath, burnt corners can be cut off, rest expected fine — tray out onto the rack |
| 3 | the loaf is on the rack; the rest of the base is golden | the bread knife hangs on the hook by the rack | one cut will remove the burnt part | rest of base golden, knife on the hook by the rack, one cut expected to do it — one cut, then shelf |

Tasks:
1. Draw and complete both arrows (F(1) → window 2, F(2) → window 3) using the frame.
2. A note says: *Ines's belief prior that the back left corner runs hot changed in window 2.* Two things are wrong. Name them.

Expected answers:
1. *F(1) says ‘check underneath first’. In window 2 this shows in the Input(t) entry ‘Ines tilts the tray’, and Sim(2) builds on what she found underneath.* Strongest: the tilting in Input(2) is what F(1) set up. *F(2) says ‘tray out onto the rack’. In window 3 this shows in Input(3) ‘the loaf is on the rack’ and in Sim(3) ‘one cut will remove the burnt part’, which builds on F(2)'s ‘rest expected fine’.* Either entry, with the quoted words, earns credit; the strongest answers name both.
2. (a) ‘The back left corner runs hot’ is in the trace as Minfo(1), memory content, not a belief prior; the account gives no belief prior for Ines. (b) A belief prior operates across cycles and does not change window to window (Core 2.1), so ‘changed in window 2’ is the wrong kind of claim even if one existed.

## Discussion (7 minutes)

1. **‘If F(t) is the prior for the next window, is every window's F just a copy of the last one?’**
   *Expected reasoning:* No. The next window also samples new Input(t) and brings forward new Minfo(t); F(n) shapes the start, and the new window can move away from it (Mara's F changes from ‘the 12 expected — get ready’ to ‘doors expected in front of me — bag up, ready to board’).
   *Common wrong answer:* ‘The prior decides the next F.’
   *Response:* Point to a row where new input changed the outcome.

2. **‘Mara's belief prior and her F(1) both shape window 2. What is the difference?’**
   *Expected reasoning:* F(1) is made in window 1 and replaced in window 2; the belief prior was built up over two years and is the same in every window.
   *Common wrong answer:* ‘The belief prior is just a strong F.’
   *Response:* Answer with the Core 2.1 table: "Cross-cycle constraint, not a momentary variable".

3. **‘Why do we not need a window length to answer today's questions?’**
   *Expected reasoning:* Carrying F forward is about the order of windows, not their length in seconds. A trace at 200 ms or 250 ms (both classroom conventions, not manuscript values) would have the same arrows. This links back to Lesson 9: the manuscripts give the order and the carry-forward but no length.
   *Common wrong answer:* ‘A longer window would carry more forward.’
   *Response:* ‘Relabel Kofi's trace at 250 ms instead of 200 ms. Which arrow moves, and which entry changes?’ None: only the seconds beside the window numbers would change.

## Exit and Close (4 minutes)

**Exit ticket**
1. Define *prior*.
2. In Kofi's trace, which entry in window 3 shows the effect of F(2)?
3. True or false: the belief prior is updated at the end of each window. Give the reason.

**Answers**
1. The state carried forward from one window that shapes the next.
2. Input(3) ‘Kofi is crouched beside it’ or Sim(3) ‘I can scoop the ball up in one move’ (either, with the reason that F(2) said ‘crouch’).
3. False: it operates across cycles, not within any single one (Core 2.1).

Closing sentence: ‘Each window's F(t) becomes the starting point for the next; the belief prior stays steady across them all.’ Next lesson uses careful source reading again, this time to test a claim about how long windows last.

## Support and extension

- **Support.** Give students a strip of three paper rows they can physically overlap: the F(t) cell of row 1 is folded over to sit above row 2. If a student cannot find the tip of an arrow, ask: ‘Which entry in the next row would be different if F(1) had been different?’
- **Extension.** Rewrite Kofi's Sim(1) as *the ball will bounce off the net toward the umpire's chair* and F(1) as *ball dropped on my side, the last net-cord ball rolled to the post, but this one heading for the chair expected — run toward the chair*. Students rewrite window 2's Sim(t) to fit, keeping Input(2) and Minfo(2) the same where possible, and explain which entries had to change and why. This shows the prior conditioning "subsequent simulation" (Core 2.2) by changing one thing at a time.

## Homework notes

New invented case: Sol the lifeguard watching a swimmer beyond the yellow buoy, three windows (printed on the homework). F(1): *arm raised beyond the buoy, swimmers sometimes wave to the beach, arm down and swim on expected — binoculars up, keep watching her*. Window 2: Input(2) *through the binoculars, she is treading water with her arm still up, facing the tower*; Sim(2) *she will keep the arm up until someone responds*; F(2) *arm held up facing the tower, that is the beach help signal, arm kept up till someone comes expected — a call for help; grab the rescue board*. Window 3: Input(3) *arm still up; the rescue board is in Sol's hands*; Sim(3) *I will reach her in under a minute from the north steps*.

- **Task 1 (2 points).** F(1) → window 2: F(1) ‘binoculars up’ shows in Input(2) ‘through the binoculars…’ (1 point for naming F(1)'s relevant words, 1 point for the entry in window 2 with its words). Accept Sim(2) if explained as built on ‘keep watching her’.
- **Task 2 (2 points).** F(2) → window 3: F(2) ‘grab the rescue board’ shows in Input(3) ‘the rescue board is in Sol's hands’; Sim(3) about reaching her builds on F(2)'s ‘a call for help’. 1 point for F(2)'s words, 1 point for the entry and its words.
- **Task 3 (1 point).** *Swimmers beyond the buoy are usually strong club swimmers* (held by Sol for years) is a belief prior, not the prior from F(1): it is built across many cycles and does not change window to window. The point needs the classification and the reason.
