# Lesson 24 Printout — Why Identifiability Matters
**Grade 6** · Naming The System · **Quarter 3** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Two traces of the same four windows: Ines at the Corner Loaf oven.

| Window | Trace A — Sim(t) | Trace B — Sim(t) |
|---|---|---|
| 1 | the loaf will burn if left in past 34 minutes | something about the bread |
| 2 | the loaf will burn if left in past 34 minutes | something about the bread |
| 3 | the loaf will burn if left in past 34 minutes | something about the bread |
| 4 | the loaf will be cooked through when it is cut | something about the bread |

In which trace did Ines's expectation change? In which did it stay the same all four windows? How do you know?

______________________________________________________________________

## Key idea

- **persistence** — a simulation staying active from one window into the next.
- Core 3.4: "The active simulation must remain identifiable so later cycles can be compared against it."
- Core 5.1: "Simulation strength is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior."

To say "the same expectation stayed active", you must be able to say **what** it was in each window. Same vague words ≠ same content.

Inclusive count: windows 1 to 3 = 3 − 1 + 1 = 3 windows.

## Worked example

**Trace A** (E(t) levels low / medium / high are a classroom convention, not a manuscript value)

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) |
|---|---|---|---|---|---|
| 1 | through the oven glass: crust golden; timer at 33 minutes | last Tuesday's batch burned at 35 minutes | the loaf will burn if left in past 34 minutes | golden at 33 minutes, last batch burned at 35, will burn past 34 — get the oven glove | alert (medium) |
| 2 | glove on; crust edges darkening | the recipe card says 32–34 minutes | the loaf will burn if left in past 34 minutes | edges darkening, card says 32–34 minutes, will burn past 34 — open the door | alert (medium) |
| 3 | door open; smell of toasting | not given | the loaf will burn if left in past 34 minutes | door open, toasting smell, will burn past 34 — lift the loaf out | alert (medium) |
| 4 | loaf on the rack; tapping the base gives a hollow sound | the recipe card says a hollow sound means baked through | the loaf will be cooked through when it is cut | hollow sound, card says hollow means baked, will be cooked through — set it to cool | calm (low) |

**Trace B** is identical, except every Sim(t) cell reads *something about the bread*.

Trace A: windows 1→2 same ✓ · 2→3 same ✓ · 3→4 different. The burning expectation stayed active for windows 1–3 = **3 windows**, then was replaced.

Trace B: *persisted for all 4 windows because the Sim(t) is the same in every row* — **not acceptable**. The entries cannot be identified, so no window can be compared with the next. **Persistence cannot be judged.**

**Partly completed.** Neve, keeper of the Harbourtown sea lock, watches a yacht nose in toward the closed lock gate: two traces of the same four windows.

| Window | Trace C — Sim(t) | Trace D — Sim(t) |
|---|---|---|
| 1 | the yacht's bow will touch the lock gate | something with the yacht |
| 2 | the yacht's bow will touch the lock gate | something with the yacht |
| 3 | the yacht's bow will touch the lock gate | something with the yacht |
| 4 | the yacht will stop a metre short of the gate | something with the yacht |

## Practice

| Question | Trace C | Trace D |
|---|---|---|
| Does each Sim(t) pass the identifiability rule? | | |
| Can window 1 be compared with window 2? | | |
| Where does the content change? | | |
| Windows the first simulation stayed active | | |

Frame: *In Trace ___, persistence can be judged because each Sim(t) names ___. In Trace ___, it cannot, because ___.*

## On your own

Tam waits on the lighting desk for the "lights down" cue.

| Window | Sim(t) |
|---|---|
| 1 | the stage manager will call "lights down" within 10 seconds |
| 2 | the stage manager will call "lights down" within 10 seconds |
| 3 | the cue thing |
| 4 | the stage manager will call "lights down" within 10 seconds |

1. Across which windows can we judge that the same simulation stayed active? How many windows? ______________________
2. Can we say it stayed active from window 1 to window 4? Why or why not? ______________________
3. What would a reader need in window 3 to decide? ______________________

## Exit ticket

Hal, four windows. Sim(t): (1) *the pot will slide when the ferry hits the swell* (2) *the pot will slide when the ferry hits the swell* (3) *the pot will slide when the ferry hits the swell* (4) *the next swell will tilt the deck again within a few seconds*.

1. Across which windows did the same simulation stay active, and for how many windows? ______________________
2. If every entry had been *pot stuff*, what could you say about persistence? ______________________
3. Finish: Core 3.4 says the active simulation must remain identifiable so that ______________________.
