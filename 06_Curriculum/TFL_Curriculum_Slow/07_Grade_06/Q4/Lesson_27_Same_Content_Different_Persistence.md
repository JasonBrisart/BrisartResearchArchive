# Lesson 27 — Same Content, Different Persistence
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | If only E(t) changes, what should change in the trace and what should not? |
| **By the end** | Students predict, before seeing it, how a trace changes when only E(t) is raised (the persistence run lengthens; Sim(t) content does not change), check the prediction, reject a paired trace in which E(t) changes the content, and say whether a given pair isolates E(t) at all. |
| **Source** | Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 4.1 Affective Salience and Persistent Thought (Persistence bullet) |
| **Before** | [Lesson 26 — Finding Persistence In A Trace](Lesson_26_Finding_Persistence_In_A_Trace.md) |
| **After** | [Lesson 28 — Checking The Notation](Lesson_28_Checking_The_Notation.md) |
| **Student material** | [Printout](Printouts/Lesson_27_Printout.md) · [Homework](Homework/Lesson_27_Homework.md) |
| **Materials** | Printout (Bram practice-kick trace; Bram final-kick trace with Sim(t) and F(t) columns folded under; non-example trace; Ansel pair; Jory pair); a sheet of paper per student to cover columns; "fair pair" checklist on the board |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

In Lesson 4 students met Bram's two penalties as a thought experiment: same input, same memory, same expectation, different E(t). Now they have traces and run-counting, so the claim can be checked row by row.

Core 4.1 states the prediction precisely: "When affective support attached to an active simulation increases while ambiguity is held constant, the model is expected to maintain that simulation across more successive windows and for longer durations." Two parts of that sentence matter today:

- **What changes:** the number of successive windows the simulation is maintained (the persistence run).
- **"while ambiguity is held constant":** the comparison only isolates E(t) if the input is just as unclear in both traces. If the input differs, a difference in run length could come from the input.

And Core 2.3 says what must **not** change: affective intensity "does not contribute representational content to the integrated state and does not alter integration weighting." So when only E(t) differs, Sim(t) may stay active for more or fewer windows, but what it *says* is not E(t)'s doing.

A subtle point for the teacher: F(t) can differ between the two traces from the moment one simulation fades and the other carries on, because F(t) is integrated from whichever Sim(t) is active. That is a difference in which Sim(t) persists, not E(t) entering integration: E(t) never enters F(t) and sets neither what Sim(t) says nor what F(t) contains (Core 2.3; Core 2.5). The course states it one way everywhere: F(t) is built from Input(t), Minfo(t) and Sim(t) only; when two traces differ only in E(t), F(t) can differ in a later window only because a different Sim(t), or none, is active there. Core 2.5 keeps the two apart: `F(t) = Integration[Input(t), Minfo(t), Sim(t)]` and, separately, `Persistence of Sim(t) into the next cycle depends on E(t)`.

This is the first time students use a **controlled comparison**: two records that differ in one thing only. They also learn to refuse a comparison that is not controlled.

**The misunderstanding this lesson prevents.** "Strong feeling builds the prediction" (a high-E(t) trace should show a bigger, bolder or different expectation). The non-example trace, in which high E(t) turns "left" into "top corner", makes that belief visible so it can be rejected with Core 2.3.

## Opening Problem (6 minutes)

Board:

> Bram faced the same striker twice: a practice kick in the warm-up before the final, and the final penalty itself. Same run-up, same memory, same expectation ("the ball will go to my left"). In practice, E(t) was low. In the final, E(t) was high.
> Write one thing you expect to be **different** in a trace of the final and one thing you expect to be the **same**.

Students write, then compare with a partner. Collect three answers on the board without judging yet; they are checked in the Mini-Lesson.

Likely answers:
- "The expectation lasts longer in the final." Keep: this is the prediction being tested.
- "In the final he expects something more extreme, like top corner." Keep on the board as a prediction to test; it will meet the non-example.
- "F(t) would include the pressure." Note it; Core 2.5's relation will settle it.

## Mini-Lesson (10 minutes)

Script: "Here is the practice-kick trace. Now fold your sheet so you can see only the Window, Input(t), Minfo(t) and E(t) columns of the final-kick trace. Before you unfold, write your prediction: in which windows will Sim(t) 'ball to my left' be active? What will Sim(t) say?" Give one minute, then unfold.

### Worked example

Both traces: the six windows of the striker's run-up, before she plants her standing foot. 200 ms windows (classroom convention, not a manuscript value); E(t) low / medium / high (classroom convention, not a manuscript value). Belief prior: not given in either account.

**Trace P — practice kick.** The narration says that after two windows Bram "lets the thought go and waits to see the kick".

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | striker starts her run-up, hips square | she shot left in both her semi-final penalties | the ball will go to my left | run-up starting, hips square, she shot left in both semi-final penalties, ball coming left: weight edging left | low |
| 2 (0.2–0.4 s) | hips start to open toward his left | not given | the ball will go to my left | hips opening, ball coming left: weight on left foot | low |
| 3 (0.4–0.6 s) | hips open toward his left | not given | no simulation active (he lets it go) | hips open, waiting to see the kick: balanced | low |
| 4 (0.6–0.8 s) | head down over the ball | not given | no simulation active | head down, waiting: balanced | low |
| 5 (0.8–1.0 s) | shoulders turn slightly left | not given | no simulation active | shoulders turning, waiting: balanced | low |
| 6 (1.0–1.2 s) | last stride before the plant | not given | no simulation active | last stride, waiting: balanced, on toes | low |

**Trace F — final penalty.**

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | striker starts her run-up, hips square | she shot left in both her semi-final penalties | the ball will go to my left | run-up starting, hips square, she shot left in both semi-final penalties, ball coming left: weight edging left | high |
| 2 (0.2–0.4 s) | hips start to open toward his left | not given | the ball will go to my left | hips opening, ball coming left: weight on left foot | high |
| 3 (0.4–0.6 s) | hips open toward his left | not given | the ball will go to my left | hips open, ball coming left: left knee bending | high |
| 4 (0.6–0.8 s) | head down over the ball | not given | the ball will go to my left | head down, ball coming left: left knee bent | high |
| 5 (0.8–1.0 s) | shoulders turn slightly left | not given | the ball will go to my left | shoulders turning left, ball coming left: ready to push left | high |
| 6 (1.0–1.2 s) | last stride before the plant | not given | the ball will go to my left | last stride, ball coming left: set to dive left | high |

Check, step by step:
1. Input(t) and Minfo(t): identical in every window. The input is equally unclear in both (hips open, no kick yet), so ambiguity is held constant.
2. Sim(t) content: "the ball will go to my left" in both. Nothing new or bolder appears in the final.
3. Runs: Trace P windows 1–2 = 2 windows = 0.4 s at 200 ms; Trace F windows 1–6 = 6 windows = 1.2 s (at least 6: the trace ends at window 6). Difference: 4 windows = 0.8 s.
4. F(t): identical in windows 1–2; different from window 3 because in Trace P no simulation is active to be integrated. E(t) did not go into F(t): it affected whether Sim(t) stayed active, and F(t) was built from whichever Sim(t) was active. No F(t) cell contains E(t).

Conclusion in a bounded form: in this invented pair, raising only E(t) goes with a longer run of the same content, as Core 4.1's Persistence bullet expects, and the content does not change, as Core 2.3 requires.

### Non-example

Rory's version of Trace F, windows 3–4:

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 3 | hips open toward his left | not given | the ball will go into the top-left corner | hips open, top corner coming: get high | high |
| 4 | head down over the ball | not given | the ball will go into the top-left corner | head down, top corner coming: arms up | high |

Rory's note: "In the final the pressure made his expectation more extreme."

Why it is wrong: Input(t) and Minfo(t) are the same as Trace P, and nothing in them mentions height. The only thing that differs is E(t), and Core 2.3 says affective intensity "does not contribute representational content". So E(t) cannot be why Sim(t) now says "top-left corner". Either the narration supplies a new input (it does not) or the entry is invented. (It also breaks the run: "top-left corner" is made true by a different outcome from "left" alone, so even by Rory's own trace the "left" run would end at window 2.)

## Workshop (18 minutes)

### Guided practice

Ansel keeps the lock on the Harbourtown canal. The narration is on the printout. Same five windows of input on two foggy evenings: a low horn somewhere in the fog, which might be the coal barge or the lighthouse foghorn. Same memory in window 1: yesterday the barge reached the lock at twenty past six. Same Sim(t): "the barge will reach the lock gate before half past six". Evening A: E(t) low. Evening B: E(t) medium.

Use the "fair pair" checklist on the board, ticking each line together:
- ☐ Input(t) the same in every window?
- ☐ Minfo(t) the same?
- ☐ Sim(t) content the same wherever it is active?
- ☐ Only E(t) differs?

Then find each run.

Answers: all four boxes ticked. Evening A run: windows 1–2 = 2 windows = 0.4 s at 200 ms. Evening B run: windows 1–4 = 4 windows = 0.8 s. The content is the same in both; only the run length differs. F(3) and F(4) differ between the evenings only because a simulation is still active on Evening B and none is on Evening A. This matches what Core 4.1 expects; it does not show that Ansel, or anyone, works this way (Lesson 29 returns to this).

### Independent application

Jory drops into the bowl at the Harbourtown skate park on two different days (printout). Day A: the bowl is dry; E(t) medium; Sim(t) "my wheels will grip all the way round the turn" in windows 1–6. Day B: a puddle lies across the bottom of the bowl after rain; E(t) high; Sim(t) "my back wheels will slide out on the wet patch" in windows 1–3.

Task: Anya says, "Day B had higher E(t) but a shorter run, so this proves Core 4.1 is wrong." Use the fair-pair checklist and write three sentences in reply.

Expected answer: The pair is not a controlled comparison. Input(t) differs (a dry bowl versus a puddle across the bottom), so ambiguity is not held constant as Core 4.1's Persistence bullet requires. Sim(t) content differs too ("grip all the way round" versus "slide out on the wet patch"), so the runs are not runs of the same simulation. The pair cannot test what E(t) does to persistence, so it neither supports nor counts against Core 4.1. Full credit in discussion needs all three points: input differs, content differs, therefore no conclusion either way.

## Discussion (7 minutes)

1. "In Bram's pair, F(t) is different from window 3 onward. Does that mean E(t) went into F(t)?"
   *Expected reasoning:* No. F(t) differs because a different Sim(t) is being integrated (in Trace P none is active). E(t) affected whether Sim(t) stayed active, and F(t) was built from whichever Sim(t) was active. Core 2.5 keeps E(t) out of `Integration[...]`.
   *Common wrong answer:* "Yes, the pressure is in F(t)."
   *Response:* Point to the F(t) cells: none mentions pressure. Then read Core 2.5's two lines side by side: integration of Input(t), Minfo(t) and Sim(t); persistence of Sim(t) depending on E(t).
2. "Why did Core 4.1 bother to say 'while ambiguity is held constant'?"
   *Expected reasoning:* Because unclear input can itself keep different readings alive, so a change in input could change how long a simulation stays. Holding it constant leaves E(t) as the only difference.
   *Common wrong answer:* "To make the test harder."
   *Response:* Turn to Jory's two days in the bowl: when the input changed as well as E(t), nothing could be concluded about E(t).
3. "Evening B's run is longer. Is Evening B's simulation 'more correct'?"
   *Expected reasoning:* Run length says how long the content stayed active, not whether it was right. Whether the barge reached the gate before half past six is a separate question the trace may not even answer. (A later grade studies the difference between staying and being right; there is no need to name it now.)
   *Common wrong answer:* "Yes: it lasted longer, so Ansel must have been surer and more right."
   *Response:* Ask what in the trace says whether the barge arrived before half past six. Nothing does; a run counts windows of the same content, and a long run can belong to an expectation that turns out false (Lesson 17: passing is not coming true).

## Exit and Close (4 minutes)

**Exit ticket**
1. Two traces of Hal on the ferry are identical except that E(t) is high in one and low in the other. Name one column that may differ in run length and one column whose content must not differ because of E(t).
2. A second pair differs in E(t) **and** in Input(t). Can it show what E(t) does to persistence? One sentence.

**Answers**
1. Sim(t) may stay active for more or fewer windows (and F(t) may then differ in later windows, only because a different Sim(t), or none, is active there; E(t) never enters F(t)); what Sim(t) says must not differ because of E(t) (Core 2.3: E(t) "does not contribute representational content").
2. No: with input different, ambiguity is not held constant (Core 4.1), so a difference in the run could come from the input.

Close: "You can now read runs and compare them fairly. Next lesson we check that every symbol in a trace is used the way the Core defines it, before anyone draws a conclusion from it."

## Support and extension

- **Support.** Give the fair-pair checklist as a strip students lay across the two traces, row by row, ticking each column. For the prediction, offer two choices to circle: "Sim(t) will say something different / the same" and "Sim(t) will stay active for fewer / the same / more windows".
- **Extension.** Write a third trace of Bram's run-up (Trace M) with E(t) medium in every window that respects both Core 2.3 and Core 4.1's Persistence bullet. Students must decide what they can and cannot fix: the content (fixed: "left") and the input (fixed); the run length is free but, if they want it to fit Core 4.1's ordering, it should fall between 2 and 6 windows. Then explain why Core 4.1 does not tell them the exact number (no numbers are given in the Core; any number is a classroom choice).

## Homework notes

The homework gives Ravi fishing from the end of Harbourtown pier on two evenings, eight windows each, identical Input(t) and Minfo(t), Sim(t) "a fish will pull the float under", E(t) low on Monday and high on Thursday.

1. *(2 points)* Runs: Monday windows 2–4 = 3 windows = 0.6 s at 200 ms; Thursday windows 2–8 = 7 windows = 1.4 s (at least 7 in this trace). 1 point each with the convention labelled.
2. *(1 point)* Fair pair: yes; Input(t) and Minfo(t) identical in every window, Sim(t) content identical, only E(t) differs.
3. *(2 points)* Correcting Jem's claim "On Thursday his high E(t) made him expect a fish": 1 point for saying the content "a fish will pull the float under" is the same on both evenings and was formed in window 2 from the double dip and the remembered mackerel, so E(t) did not supply it (Core 2.3); 1 point for saying what E(t) did change: how many windows that content stayed active (Core 2.5 or Core 4.1).
