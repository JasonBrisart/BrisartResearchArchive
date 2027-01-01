# Lesson 14 Printout — F Becomes The Prior
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

| Window | Input(t) | Sim(t) | F(t) |
|---|---|---|---|
| 1 | the ball clips the net cord and drops on Kofi's side | the ball will roll along the net toward the post | ball dropped on my side, the last net-cord ball rolled to the post, rolling to the post expected — run toward the post |
| 2 | the ball is slowing about 2 m from the post; Kofi is already running | ? | ? |

Why is Kofi ‘already running’ at the start of window 2? ____________________________

What might he expect in window 2? _______________________________________________

## Key idea

- Core 2.2: "The resulting state is then propagated forward as a prior that conditions subsequent simulation and updating."
- **Trace:** a record of consecutive windows, one row per window.
- **Prior:** the state carried forward from one window that shapes the next.
- To show it: draw an arrow from F(n) into window n + 1 and name the entry at the tip.

| | Prior (from F(t)) | Belief prior |
|---|---|---|
| Made when? | in each window | over many cycles |
| Changes? | every window | stays steady |
| Written with (t)? | comes from F(t) | no (t) |

## Worked example

Kofi, the ball boy:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | the ball clips the net cord and drops on Kofi's side | earlier in this match, a ball that dropped off the net cord rolled slowly along the net to the post | the ball will roll along the net toward the post | ball dropped on my side, the last net-cord ball rolled to the post, rolling to the post expected — run toward the post |
| 2 | the ball is slowing about 2 m from the post; Kofi is already running | the post has a raised base that stops balls | the ball will stop against the post base | ball slowing near the post, the base stops balls, stop at the base expected — slow down and crouch |
| 3 | the ball stops against the post base; Kofi is crouched beside it | the umpire wants the court clear before the next serve | I can scoop the ball up in one move | ball still at the post, Kofi crouched, court must be clear before the serve, one-move scoop expected — scoop it and run back |

- **F(1) → window 2:** F(1) says ‘run toward the post’. In window 2 this shows in Input(2) ‘Kofi is already running’ and in Sim(2), which is about the post.
- **F(2) → window 3:** F(2) says ‘slow down and crouch’. In window 3 this shows in Input(3) ‘Kofi is crouched beside it’ and in Sim(3) ‘I can scoop the ball up in one move’.

**Not like this:** Rory wrote, *The prior for window 2 is Minfo(2), because memory is what comes from before.* Minfo(2) is stored knowledge about tennis posts. The prior for window 2 is F(1).

## Practice (partly completed)

Mara at the Pier Road stop, 8:08 on a morning of heavy rain (a different morning from Lesson 5's foggy 8:04).

**Mara's belief prior:** the 12 is always the first vehicle round the bend after 8:00.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | a large pale shape comes round the bend through the rain, about 80 m away | the 12 is painted cream | the 12 is coming round the bend | pale shape in the rain, the 12 is cream, the 12 expected — get ready |
| 2 | the shape is about 40 m away; its headlights are low and wide | yesterday the 12 slowed right down about 30 m before the stop | it will slow and pull in at the stop | shape at 40 m, the 12 slowed here yesterday, pulling in expected — step towards the kerb |
| 3 | the shape slows; a red stripe shows along its side | the 12 has a red stripe | the doors will open in front of me | slowing, red stripe like the 12's, doors expected in front of me — bag up, ready to board |

**F(1) → window 2:** F(1) says ‘the 12 expected — get ready’. In window 2 this shows in the Sim(t) entry: ‘it will slow and pull in at the stop’.

**F(2) → window 3:** F(2) says ______________________. In window 3 this shows in the ______ entry: ______________________.

Where does the belief prior's arrow go? ______________________________________________

## On your own

Ines at the Corner Loaf, opening the oven:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) |
|---|---|---|---|---|
| 1 | the oven door swings open; one corner of the loaf's crust is dark brown | the back left corner of this oven runs hot | the dark corner will be burnt underneath | dark corner at the hot spot, burnt underneath expected — check underneath first |
| 2 | Ines tilts the tray; the underside of that corner is black | a burnt corner can be cut off and the loaf still sold | the rest of the loaf will be fine once the corner is cut off | corner black underneath, burnt corners can be cut off, rest expected fine — tray out onto the rack |
| 3 | the loaf is on the rack; the rest of the base is golden | the bread knife hangs on the hook by the rack | one cut will remove the burnt part | rest of base golden, knife on the hook by the rack, one cut expected to do it — one cut, then shelf |

1. **F(1) → window 2:** F(1) says ______________. In window 2 this shows in the ______ entry: ______________.

   **F(2) → window 3:** F(2) says ______________. In window 3 this shows in the ______ entry: ______________.

2. A note says: *Ines's belief prior that the back left corner runs hot changed in window 2.* Name two things wrong with it.

   (a) ______________________________________________________________

   (b) ______________________________________________________________

## Exit ticket

1. Define *prior*. ______________________________________________________

2. In Kofi's trace, which entry in window 3 shows the effect of F(2)? ________________

3. True or false: the belief prior is updated at the end of each window. Reason: ______________
