# Lesson 24 — Why Identifiability Matters
**Grade 6** · Naming The System · **Quarter 3** · **45 minutes**

| | |
|---|---|
| **Question** | Why can't persistence be judged when the Sim(t) entries are vague? |
| **By the end** | Given two traces of the same event, students say in which one it can be decided whether the same simulation stayed active, count the windows it stayed active where that can be decided, and explain the difference using Core 3.4 and Core 5.1. In a mixed trace they find exactly where the comparison breaks. |
| **Source** | Core 3.4 Variable Closure and Boundary Conditions ("so later cycles can be compared against it"); Core 5.1 Quantifying Simulation Strength; Core 2.3 Affective Salience as Gain Control |
| **Before** | [Lesson 23 — Auditing A Trace](Lesson_23_Auditing_A_Trace.md) |
| **After** | [Lesson 25 — The Five Column Trace](../Q4/Lesson_25_The_Five_Column_Trace.md) |
| **Student material** | [Printout](Printouts/Lesson_24_Printout.md) · [Homework](Homework/Lesson_24_Homework.md) |
| **Materials** | Printout (Colan traces A and B; Neve traces C and D; Tam's mixed trace; the comparison table) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

All quarter the identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement) has been applied to one entry at a time. Today shows what it is *for*.

Core 3.4's "Simulation coding" row ends: "The active simulation must remain identifiable so later cycles can be compared against it." Core 5.1 says: "Simulation strength is described only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior. Where neither of these remains visible, the notion loses its interpretive footing within the present account."

Join those to two ideas from earlier quarters:

- **persistence** — a simulation staying active from one window into the next (Lesson 4).
- E(t) affects whether Sim(t) carries into the next window (Lesson 4; Core 2.5: "Persistence of Sim(t) into the next cycle depends on E(t)").

So TFL's central question about any moment — did this expectation carry on into the next window, or was it replaced? — can only be asked of a record if each window's Sim(t) is identifiable. With vague entries, the same words in every row might hide one expectation that stayed active, or several that came and went. Nobody can tell.

The counting is Lesson 12's inclusive count: an entry active from window 1 to window 3 is active for 3 windows (3 − 1 + 1). No seconds are needed today; if a teacher converts, any window length is a classroom convention, not a manuscript value.

**The misunderstanding this lesson exists to prevent:** "The same words in every row means the same simulation stayed active." Repeated vague words show nothing; only repeated *identifiable* content can be compared.

## Opening Problem (6 minutes)

Show the two Sim(t) columns side by side, nothing else (printout):

| Window | Trace A — Sim(t) | Trace B — Sim(t) |
|---|---|---|
| 1 | the tower will fall if I pull this block out | something about the tower |
| 2 | the tower will fall if I pull this block out | something about the tower |
| 3 | the tower will fall if I pull this block out | something about the tower |
| 4 | the tower will stand until the next player's turn | something about the tower |

Ask: **In which trace did Colan's expectation change? In which trace did it stay the same all four windows?**

- *"A changes at window 4; B stays the same all four windows."* This is the answer to work on. Ask: *How do you know B stayed the same?* Students will say the words are the same. Ask: *Could "something about the tower" in window 4 be about the tower standing until the next turn, like in A?* Yes. *Could window 1's be about falling?* Yes.
- *"We can't tell in B."* Hold this up as the lesson's claim.

## Mini-Lesson (10 minutes)

**Script (teacher's voice).** *TFL is about expectations staying active or being let go across windows — that's persistence. Core 3.4 says the active simulation must stay identifiable so later cycles can be compared against it. Core 5.1 says simulation strength is described only through the persistence of identifiable content. Identifiable is the key word. To say that the same expectation was active in windows 1 to 3, you have to be able to say what it was in each window and see that it matched. Vague entries can't be matched — not because they're different, but because you can't tell.*

Show the full traces (printout). Both are traces of the same event: Colan playing the block-tower game at the Harbourtown games club, over four consecutive windows.

**Trace A**

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) |
|---|---|---|---|---|---|
| 1 | the tower sways as he slides out a block near the bottom | last week a tower fell when he pulled a block from a swaying row | the tower will fall if I pull this block out | tower swaying, one fell last week from a swaying row, will fall if pulled — stop pulling | alert (medium) |
| 2 | block halfway out; the sway slows | the club's rule: push a sticking block back rather than pull it | the tower will fall if I pull this block out | sway slowing, push-back rule, will fall if pulled — push the block back in | alert (medium) |
| 3 | block back in; the tower still | not given | the tower will fall if I pull this block out | tower still, will fall if pulled — choose a block higher up | alert (medium) |
| 4 | a top-row block slides out cleanly; the tower stands straight | the club's rule: a straight tower is safe for one more turn | the tower will stand until the next player's turn | block out cleanly, straight towers safe for a turn, will stand — pass the turn | calm (low) |

(E(t) levels: low / medium / high, classroom convention, not a manuscript value.)

**Trace B** — identical except every Sim(t) cell reads *something about the tower*.

### Worked example

Question: **In Trace A, across which windows did the same simulation stay active?**

1. Read each Sim(t) and check it passes the identifiability rule: windows 1–3 pass (outcome: the tower falls; condition: pulling this block out); window 4 passes (outcome: the tower stands until the next player's turn).
2. Compare window to window: 1 → 2 same content ✓; 2 → 3 same content ✓; 3 → 4 different content — the falling expectation was replaced.
3. Count inclusively: windows 1 to 3 = 3 − 1 + 1 = **3 windows**.

Answer: the simulation *the tower will fall if I pull this block out* stayed active for 3 windows (1–3) and was replaced in window 4 by *the tower will stand until the next player's turn*. Window 4's simulation is active for 1 window in this record.

### Non-example

A fictional classmate writes about Trace B: *Colan's simulation persisted for all 4 windows, because the Sim(t) is the same in every row.*

The words are the same; the content cannot be identified. "Something about the tower" fails the identifiability rule in every row, so no row can be compared with the next. Whether one expectation stayed active for four windows, or two or more came and went, the record cannot say. The honest statement: **in Trace B, persistence cannot be judged.**

Note what this is **not** saying: it is not saying Colan's expectation changed in Trace B. Trace A and Trace B describe the same event. The difference is in the records, not in Colan.

## Workshop (18 minutes)

### Guided practice

Neve, keeper of the Harbourtown sea lock, watches a yacht nose in toward the closed lock gate: two traces of the same four windows (printout — Sim(t) columns shown; other columns identical).

| Window | Trace C — Sim(t) | Trace D — Sim(t) |
|---|---|---|
| 1 | the yacht's bow will touch the lock gate | something with the yacht |
| 2 | the yacht's bow will touch the lock gate | something with the yacht |
| 3 | the yacht's bow will touch the lock gate | something with the yacht |
| 4 | the yacht will stop a metre short of the gate | something with the yacht |

Fill the comparison table together:

| Question | Trace C | Trace D |
|---|---|---|
| Does each Sim(t) pass the identifiability rule? | yes, all four | no, none |
| Can window 1 be compared with window 2? | yes — same content | no — content cannot be identified |
| Where does the content change? | window 4 | cannot tell |
| Windows the first simulation stayed active | 1–3 = 3 windows | cannot be judged |

Support frame: *In Trace ___, persistence can be judged because each Sim(t) names ___. In Trace ___, it cannot, because ___.*

### Independent application

Tam's trace (printout), one trace with mixed entries: Tam waits on the lighting desk for the "lights down" cue.

| Window | Sim(t) |
|---|---|
| 1 | the stage manager will call "lights down" within 10 seconds |
| 2 | the stage manager will call "lights down" within 10 seconds |
| 3 | the cue thing |
| 4 | the stage manager will call "lights down" within 10 seconds |

Questions:
1. Across which windows can we judge that the same simulation stayed active? How many windows?
2. Can we say it stayed active from window 1 to window 4? Why or why not?
3. What would a reader need in window 3 to decide?

Expected:
1. Windows 1–2: 2 − 1 + 1 = **2 windows**, judged.
2. **No.** Window 3 fails the identifiability rule, so 2 → 3 and 3 → 4 cannot be compared. Window 4 has the same content as windows 1–2, but the record cannot show whether it stayed active through window 3 or was replaced and later formed again. Students who say "1–4, 4 windows" have been fooled by the matching ends — the error to listen for.
3. An identifiable Sim(t) for window 3, taken from the account (sharpened, Lesson 18) — or, if the account gives none, "not given", which still leaves the question open.

## Discussion (7 minutes)

1. *Trace A and Trace B describe the same four windows. So did Colan's expectation persist or not?*
   *Expected reasoning:* According to Trace A, the falling expectation stayed active for windows 1–3; Trace B cannot answer either way; the event is the same, only the records differ.
   *Common wrong answer:* "B shows it persisted 4 windows"
   *Response:* Return to the non-example: same words are not the same identifiable content.
2. *Core 5.1 says that where persistence of identifiable content isn't visible, the notion of simulation strength "loses its interpretive footing". What does that mean for Trace B?*
   *Expected reasoning:* With Trace B we cannot say anything about how strongly or how long Colan's expectation held, because there is nothing identifiable to follow.
   *Common wrong answer:* "it means the simulation is weak"
   *Response:* Weak and unreadable are different; Trace B is unreadable.
3. *E(t) affects whether Sim(t) carries into the next window. In Trace A, E(t) drops to low in window 4, the same window the content changes. Does the trace show the drop caused the change?*
   *Expected reasoning:* No; the trace shows the two happened in the same window, not that one caused the other (a top-row block slid out cleanly and the tower stood straight, which also fits the new expectation); and only because Sim(t) is identifiable can we even see when the change happened.
   *Common wrong answer:* "yes, calm made it stop"
   *Response:* *What else changed in window 4?* Point to Input(4). A later grade studies how E(t) and the length of time a simulation stays active go together.

## Exit and Close (4 minutes)

**Exit ticket**
Hal, four windows. Sim(t): (1) *the pot will slide when the ferry hits the swell* (2) *the pot will slide when the ferry hits the swell* (3) *the pot will slide when the ferry hits the swell* (4) *the next swell will tilt the deck again within a few seconds*.
1. Across which windows did the same simulation stay active, and for how many windows?
2. If every entry had been *pot stuff*, what could you say about persistence?
3. Finish the sentence: Core 3.4 says the active simulation must remain identifiable so that ___.

**Answers**
1. Windows 1–3; 3 windows.
2. Nothing — persistence cannot be judged, because no entry can be compared with the next.
3. later cycles can be compared against it.

**Close.** "Identifiable entries are what let us follow an expectation from window to window. Next quarter we build full traces — the five-column trace — and use them to find exactly how long each simulation stayed active."

The **Q3 Test** (45 minutes, 46 points) follows this lesson in its own period. The **Q3 Project** is due at the test.

## Support and extension

- **Support.** Give each pair coloured strips: one colour per distinct identifiable Sim(t). Students lay a strip beside each window; a run of the same colour is persistence that can be judged. Vague entries get a grey strip — and grey cannot be matched to anything, including grey.
- **Support.** For students who still count Trace B as 4 windows, ask them to write two different stories about Colan that both fit Trace B (for example: one expectation all the way; or falling for 3 windows, then standing until the next turn). If both fit, the trace cannot choose.
- **Extension.** Rewrite Trace B so that it can be judged across windows 1–3 but **not** across 3–4. What does that show about where identifiability has to hold? (Strong answer: windows 1–3 sharpened to match each other, window 4 left vague; persistence can be judged only between consecutive identifiable entries.) The sharpened entries must still come from an account; here, use Trace A's account.

## Homework notes

New case: Hal, two traces of the same four windows on the *Marigold*.

Trace P Sim(t): *the 11:15 crossing will dock at Pier 2* in all four windows. Trace Q Sim(t): *the docking thing* in all four.

- **Task 1 (2 points)** — In which trace can persistence be judged? **P** (1 point). Over which windows, and how many? **1–4, 4 windows** (1 point).
- **Task 2 (2 points)** — Why not in Q? 1 point for: the entries fail the identifiability rule / cannot be identified; 1 point for: so no window can be compared with the next — the same words could hide one expectation or several (or Core 3.4's "so later cycles can be compared against it").
- **Task 3 (1 point)** — A classmate says Trace Q shows the expectation persisted for 4 windows. Correct it: persistence cannot be judged in Q; matching vague words are not matching identifiable content.
