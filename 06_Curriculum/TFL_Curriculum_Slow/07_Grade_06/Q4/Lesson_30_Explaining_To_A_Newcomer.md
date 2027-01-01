# Lesson 30 — Explaining To A Newcomer
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | Can you correct a wrong explanation and write a right one on a new case? |
| **By the end** | Students correct each of four errors in a fictional newcomer's paragraph with the Core section that settles it, then write an explanation of the system of at most 150 words on a new case (Hettie bidding at an auction) that uses all five declared variables and the belief prior correctly, labels any convention, and keeps E(t) out of F(t). |
| **Source** | Core 2.1 Core Variables; Core 2.3 Affective Salience as Gain Control; Core 2.5 Core Integration and Persistence Structure; Core 3.4 Variable Closure and Boundary Conditions |
| **Before** | [Lesson 29 — What A Trace Cannot Show](Lesson_29_What_A_Trace_Cannot_Show.md) |
| **After** | [Lesson 31 — Practice Final](Lesson_31_Practice_Final.md) |
| **Student material** | [Printout](Printouts/Lesson_30_Printout.md) · [Homework](Homework/Lesson_30_Homework.md) |
| **Materials** | Printout (Nico's paragraph; correction table; Hettie narration; explanation checklist; word-count boxes); the class vocabulary wall |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

Explaining a system to someone new is a test of whether each part is understood well enough to be said simply *and* correctly. Today students do it twice: first by correcting a wrong explanation, then by writing their own.

Nico (fictional, new to Harbourtown School) has read some notes and written:

> "TFL has six variables including Belief, each window is 200 ms, E(t) is mixed into F(t), and a hunch is a simulation."

Each clause is wrong in a different way, and each is a misconception the year has worked on:

| Nico's clause | What is wrong | What settles it |
|---|---|---|
| six variables including Belief | Five declared variables; the belief prior is declared too, but is not a momentary variable | Core 2.1: "five kinds of information remain conceptually distinct", and the belief prior is a "Cross-cycle constraint, not a momentary variable" (Core 2.1 table) |
| each window is 200 ms | The Core gives no window length; 200 ms is a classroom convention (classroom convention, not a manuscript value) | Core 2.1: "discrete temporal windows that may be understood as bounded cycles of updating"; no number anywhere (Lessons 9, 10, 15) |
| E(t) is mixed into F(t) | E(t) is not an integration input; it governs whether Sim(t) persists | Core 2.5: "Affective state is deliberately absent from this relation."; Core 2.3: "Affective intensity functions exclusively as a persistence condition." |
| a hunch is a simulation | Only if it says what may happen next in a way someone could check; a hunch with no outcome is a feeling (E(t)) or not given | the identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement: "The active simulation must remain identifiable so later cycles can be compared against it."); Lesson 19 |

A note on the fourth clause: some hunches *do* pass. "I had a hunch the 12 would be first round the bend" names an outcome and passes the rule. The correction is not "hunches are never simulations" but "a hunch counts only if it says what will happen, checkably".

**The misunderstanding this lesson prevents.** Over-correction. Students who know Nico is wrong often swing to a new error ("TFL has four variables because E isn't really one"; "hunches are never simulations"; "TFL windows have no length so they can't be counted"). The non-example and the discussion target these.

## Opening Problem (6 minutes)

Board: Nico's paragraph. "Nico is new and has asked for help. Underline every part you think is wrong. Do not fix anything yet."

Likely answers:
- Most students underline "E(t) is mixed into F(t)" and "six variables". Good.
- Fewer underline "each window is 200 ms", because the class has used 200 ms all year. Ask: "Is 200 ms in the Core?" This is the point of the lesson: the convention has become so familiar that it sounds like a source.
- Some will underline "a hunch is a simulation" and others will defend it. Leave the disagreement open; it is settled in the Workshop.

## Mini-Lesson (10 minutes)

Script: "A good correction does three things: it says what is wrong, says what is right, and points to the sentence in the Core that settles it. It does not make a new mistake on the way. Watch."

### Worked example

Clause 1: "TFL has six variables including Belief."

1. **What is wrong:** it counts the belief prior as a variable like the others.
2. **What is right:** TFL keeps five kinds of information separate in every cycle: Input(t), Minfo(t), Sim(t), E(t), F(t). The belief prior is also part of the declared set, but it is a steady constraint across many cycles, not a momentary variable, so it has no (t).
3. **Settled by:** Core 2.1, "five kinds of information remain conceptually distinct", and the Core 2.1 table's belief prior row, "Cross-cycle constraint, not a momentary variable".
4. **Corrected sentence for Nico:** "TFL has five declared variables (Input(t), Minfo(t), Sim(t), E(t), F(t)) plus a belief prior, which works across many cycles and so has no (t)."

### Non-example

Rory's correction of clause 1: "No, TFL has four variables, because E(t) isn't really a variable; it's just a dial."

Why it is wrong: Rory has mixed up "not an integration input" with "not a variable". E(t) is one of the five kinds of information Core 2.1 keeps distinct; the Core 2.1 table gives it the role "Persistence control only — not an integration input". It is a declared variable with a limited job. A correction that removes one error by adding another fails the test.

## Workshop (18 minutes)

### Guided practice

Clauses 2 and 3 together, using the correction table on the printout (columns: What is wrong · What is right · Settled by (section) · Corrected sentence for Nico).

Teacher answers:
- **Clause 2.** Wrong: states a window length as a fact about TFL. Right: TFL runs in bounded cycles; neither edition gives a length; the class uses 200 ms as a classroom convention for counting. Settled by: Core 2.1 ("bounded cycles of updating", no number); Core 3.4 Temporal cycle row ("Processing unfolds in repeatable bounded cycles."). Corrected sentence: "TFL runs in bounded cycles, but the Core gives no length; in class we use 200 ms as a convention so we can count windows."
- **Clause 3.** Wrong: puts E(t) into integration. Right: `F(t) = Integration[Input(t), Minfo(t), Sim(t)]`; E(t) decides whether Sim(t) carries into the next window. Settled by: Core 2.5, "Affective state is deliberately absent from this relation." Corrected sentence: "F(t) is made from Input(t), Minfo(t) and Sim(t); E(t) is not mixed in, but it affects whether Sim(t) carries on into the next window."

Point to probe: in clause 3, some students will write "E(t) does nothing to F(t)". Ask them to recall Lesson 27: E(t) never enters F(t), but it affects whether a Sim(t) stays active, and F(t) is built from whichever Sim(t) is active; so in a later window F(t) can differ between two traces that differ only in E(t). The correction should say "not mixed in", not "no effect on the trace at all".

### Independent application

Two parts, alone.

**Part A.** Correct clause 4. Expected: Wrong: treats any hunch as a simulation. Right: a hunch counts as Sim(t) only if it says what may happen next so that a second reader, given the record and what happened next, could decide whether it came true; "I've got a bad feeling about this" says nothing that could come true, so it is E(t) or not given. Settled by: the identifiability rule, our classroom test for Core 3.4's "Simulation coding" requirement; Lesson 19 (content-specific versus a feeling; Core 4.1 keeps "content-specific recurrence distinct from generic autonomic activation"). Corrected sentence: "A hunch is a simulation only if it says what will happen in a way someone could check; a bad feeling on its own is E(t)."

**Part B.** Write an explanation of TFL for Nico, at most 150 words, using this new case (printed on the printout):

> Hettie is bidding for an old ship's clock at the auction in the Harbourtown Town Hall. Hettie has long held that when this auctioneer lowers his voice, his hammer is about to fall. His voice drops, but he glances round the room; it is not clear whether he is about to bring the hammer down or wait for another bid. Hettie remembers that last month she lost a brass telescope by bidding a second too late. She expects the hammer to fall on his next word. Her nerves are at their highest. She raises her bidding card at once.

Checklist on the printout (the marking points for feedback): all five variables named and matched to the case; belief prior named, with no (t), shown working where the input is unclear; E(t) shown as governing persistence, not as part of F(t); 200 ms (if used) labelled as a classroom convention; no claim that the case proves anything; at most 150 words.

Model explanation (148 words; read aloud after students finish):

> TFL describes thinking as a loop of short, bounded cycles called windows. The Core gives no length for a window. Each window keeps five kinds of information apart. For Hettie: Input(t) is what she hears and sees, the auctioneer's voice dropping as he glances round. Minfo(t) is what she remembers: bidding too late for the telescope last month. Sim(t) is what she expects next: the hammer will fall on his next word. F(t) combines those three into one state: voice low, too late last time, hammer coming, card up. E(t) is the window's intensity: her nerves are at their highest. E(t) is not mixed into F(t); it affects whether her expectation carries into the next window. Hettie also has a belief prior, a steady view built over many auctions: a lowered voice means the hammer is coming. It shapes her expectation because his glance leaves the moment unclear.

## Discussion (7 minutes)

1. "Clause 2 is the one most of us missed at first. Why?"
   *Expected reasoning:* Because the class used 200 ms all year, it started to sound like a fact. A convention used often still has to be labelled.
   *Common wrong answer:* "Because 200 ms is roughly right."
   *Response:* The Core gives no number to be roughly right about (Core 2.1: "bounded cycles of updating", with no length).
2. "Anya's explanation says 'Hettie's nerves made her expect the hammer to fall.' One sentence: what is wrong, and what should it say?"
   *Expected reasoning:* E(t) does not supply content (Core 2.3); her expectation came from what she heard, what she remembered and her belief prior while the moment was unclear. It should say her nerves affect whether that expectation stays active.
   *Common wrong answer:* "Nothing is wrong: nerves do make you expect bad things."
   *Response:* Separate the two jobs on the board: what Hettie expects (Sim(t), from input, memory and the belief prior) and whether that expectation carries on (E(t)). Ask which cell of Hettie's trace says "the hammer will fall on his next word" and what supplied it.
3. "Why does the model explanation say 'the Core gives no length for a window' instead of giving none?"
   *Expected reasoning:* A newcomer who meets 200 ms later in class needs to know it is a classroom number, not TFL's. Leaving it out would let Nico keep his clause 2 error.
   *Common wrong answer:* "It's extra; an explanation should only say what TFL does say."
   *Response:* Ask what Nico would believe after the explanation if the sentence were missing and he then saw 200 ms on every worksheet. Saying what the source does not give is part of explaining it accurately.

## Exit and Close (4 minutes)

**Exit ticket**
1. Nico writes a new sentence: "The belief prior changes every window, like Sim(t)." Correct it with a section.
2. Which of these hunches passes the identifiability rule? (a) "I had a hunch something would go wrong." (b) "I had a hunch the ferry would be at least 10 minutes late."

**Answers**
1. The belief prior is a "Cross-cycle constraint, not a momentary variable" (Core 2.1 table); it works across many cycles and is written once, not per window. (Core 2.4, "does not function as an independent stage within each cycle", also accepted.)
2. (b) passes: a second reader could check whether the ferry was at least 10 minutes late. (a) fails: nothing in it could be checked.

Close: "That is the whole year in one paragraph. Next lesson is a practice final: you will sit a short paper under time and mark it yourselves, so you know exactly what to practise." The Q4 test follows this lesson in its own period; the Q4 project is due at the test.

## Support and extension

- **Support.** For Part B, give a paragraph frame with one sentence-starter per variable ("Input(t) is what Hettie …", "Minfo(t) is …", etc.) and a word-count box after each sentence. Students who need it may write 120 words using the frame plus one sentence on E(t)'s role.
- **Extension.** Core 3.4 says the framework "remains coherent only if its defining conditions are preserved" and lists five. Ask students to check which of the five their Hettie explanation mentions, and to add one sentence that brings in one more without exceeding 150 words.

## Homework notes

The homework gives a second note from Nico about a new case (Ida, a postwoman, hearing a dog behind a gate) with three statements, two of which are wrong, and asks for an explanation of at most 80 words.

1. *(2 points)* The two errors, 1 point each for naming the error and giving the correction with a section: "Ida's worry was mixed into F(t)" (wrong: Core 2.5, "Affective state is deliberately absent from this relation."; her worry is E(t), which affects whether her Sim(t) carries on) and "the Core says Ida's windows lasted 200 ms" (wrong: Core 2.1 gives bounded cycles with no length; 200 ms is a classroom convention).
2. *(1 point)* The correct statement left alone, with the reason: "Ida's memory of last week's gate is Minfo(t)" is right, because it is stored context brought forward in the present window (Core 2.1).
3. *(2 points)* An explanation of at most 80 words: 1 point for naming all five variables, each with an example from Ida's case; 1 point for stating E(t)'s role correctly (persistence, not part of F(t)) with any number labelled as a classroom convention.
