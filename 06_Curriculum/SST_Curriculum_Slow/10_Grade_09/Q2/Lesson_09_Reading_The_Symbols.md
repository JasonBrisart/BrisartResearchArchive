# Lesson 9 — Reading the Symbols
**Grade 9** · The SST Proposal · **Quarter 2** · **50 minutes**

| | |
|---|---|
| **Question** | What does each Appendix B.1 symbol say in words, and how do subscripts mark time? |
| **By the end** | Students translate a worded record into B.1 symbols with the right subscripts, translate symbol lines back into full sentences that name who and when, and say what F means in Appendix B.1 versus the Abstract. |
| **Source** | SST Appendix B: Symbolic Loop Formalism — B.1 Core Loop Variables; SST Abstract (the symbol list {S(t), R(t), E(t), F(t), A(t)}) |
| **Before** | [Lesson 8 — Grounded or Validated?](../Q1/Lesson_08_Grounded_Or_Validated.md) |
| **After** | [Lesson 10 — Computing Prediction Error](Lesson_10_Computing_Prediction_Error.md) |
| **Student material** | [Printout](Printouts/Lesson_09_Printout.md) · [Homework](Homework/Lesson_09_Homework.md) · [Q2 Project — A Worked Loop Notebook](Project/Q2_Project.md) (set today) |
| **Materials** | Printout (symbol–word table, Radio Kestrel show 7 and show 8 records, Harrow Point record, exit ticket); one copy of the Q2 Project sheet each; the six B.1 lines written on the board before the lesson, with the word column covered |
| **Timing** | Opening Problem 7 · Mini-Lesson 11 · Workshop 20 · Discussion 8 · Exit and Close 4 = 50 minutes |

## The idea

In Quarter 1 students read SST's loop in words. Appendix B writes part of the same loop in symbols. This lesson is notation literacy only: no calculation yet. Students must be able to read a symbol line aloud as a full sentence and write a worded record as symbols, because every later lesson this quarter depends on it.

SST Appendix B.1 lists six symbols. The words in the right-hand column are the manuscript's own:

| Symbol | Read aloud | SST Appendix B.1 says |
|---|---|---|
| S_t | "S at t" | "Internal identity simulation at time t" |
| F_t | "F at t" | "External emotional feedback sampled at time t" |
| F̂_t | "F-hat at t" | "Predicted emotional feedback at time t" |
| ε_t | "epsilon at t" | "Affective prediction error at time t" |
| ΔS_t | "delta S at t" | "Update to the simulation at time t, based on error signal" |
| α | "alpha" | "Learning rate (affective sensitivity or emotional weighting factor)" |

Today students learn four of these as course terms:

- **time step (t)** — One numbered round of the loop; t + 1 is the next round.
- **S_t** — The internal identity simulation at time step t (SST Appendix B.1).
- **F_t** — The external emotional feedback sampled at time step t (SST Appendix B.1).
- **F̂_t ("F-hat at t")** — The predicted emotional feedback at time step t (SST Appendix B.1).

ε_t, ΔS_t and α are read aloud today but taught in Lessons 10 and 13.

**How a subscript works.** The small t says *which round*. In our records a round is one show, one outing or one tour, numbered 1, 2, 3 … So F_3 is the feedback sampled at show 3, and S_4 is the simulation going into show 4. The manuscript says "at time t" but never says how long a time step is; matching one step to one show is our reading of the records, not a manuscript rule.

**Who supplies the numbers.** The manuscript gives no numbers. In our invented records every feedback value is coded by a named invented coder (at Radio Kestrel, the station archivist) on the feedback scale: whole numbers from −3 (strongly disapproving) to +3 (strongly approving), 0 neutral (classroom convention, not a manuscript value; Lesson 10 defines it formally). F̂ is given directly as the character's stated expectation, on the same scale. Students never supply their own expectations or reactions.

**Source tension (recurrence of Lesson 7).** The Abstract introduces a different symbol list, "{S(t), R(t), E(t), F(t), A(t)}—representing Simulation, Role, Environmental feedback, Feedback valence, and Affective weight" (SST Abstract). There F means "Feedback valence"; in Appendix B.1 F_t is "External emotional feedback sampled at time t". The manuscript gives no crosswalk between the two lists. In this quarter F, S and every other symbol always carry their Appendix B.1 meaning.

**The misunderstanding this lesson prevents:** reading a subscript as a multiplier or a label of size ("F_3 is three times F", "S_4 is a bigger simulation"). A subscript names a round, nothing more.

## Opening Problem (7 minutes)

Write on the board, uncovered:

> F̂_7 = 1    F_7 = 0

Ask: "Without the table, what could these two lines mean? What does the 7 tell you? What does the hat tell you?" Students write a guess in the printout box (2 minutes), then compare in pairs (2 minutes). Take three answers (3 minutes).

Likely answers and what to do:
- "Something at round 7 was 1 and then 0." Good start: keep the "round 7"; ask what *kind* of thing.
- "The hat means it is an estimate / a guess." Strong: it is the predicted feedback. Ask "predicted by whom?" (the simulation; in our records, the character's stated expectation).
- "7 means multiply by 7" or "F_7 is bigger than F_1". Write it up as the error this lesson removes. Show F_1 = 0, F_6 = −1 from next lesson's record: the higher subscript can have the smaller value.
- "F is feedback valence." Ask where that comes from (the Abstract). Say that is exactly the trap Lesson 7 found; today we use Appendix B.1 only.

## Mini-Lesson (11 minutes)

Uncover the word column on the board one row at a time. Script:

> Appendix B.1 opens with "Let the following symbols represent the major components" (SST Appendix B.1). Each symbol has a letter, sometimes a mark on top, and a subscript. The letter says *what*, the hat says *predicted rather than sampled*, the subscript says *when*. So F̂_7 is the predicted emotional feedback at step 7, and F_7 is the external emotional feedback sampled at step 7. Every time you read a line, say all three parts. Notice what B.1 does not tell us: it gives no units, no scale and no length for a time step. Those we must supply ourselves and label.
>
> One more reading rule: S_{t+1} means S at the next step. The braces hold the whole subscript, so S_{t+1} is not S_t plus 1.

### Worked example

Radio Kestrel record, Saturday request show 7 (invented; printed in the printout):

> Before show 7, Pell's stated expectation for the callers was +1. After the show, the station archivist coded the callers' response at 0. Going into show 7, the record gives his simulation as 1.

| Worded part | Symbol line | Why this subscript |
|---|---|---|
| Pell's stated expectation before show 7 was +1 | F̂_7 = 1 | it is a prediction (hat) for show 7 |
| The archivist coded the callers' response at 0 | F_7 = 0 | it is sampled feedback (no hat) at show 7 |
| Going into show 7 his simulation was 1 | S_7 = 1 | the simulation at step 7 |

Answer: F̂_7 = 1, F_7 = 0, S_7 = 1. Read back aloud: "The predicted emotional feedback at step 7 was 1; the external emotional feedback sampled at step 7 was 0; the internal identity simulation at step 7 was 1." (The record happens to give S_7 and F̂_7 the same value. Lesson 12 asks why that is a choice, not a manuscript rule.)

### Non-example

A study sheet writes the same record as:

> F_7 = 1, F̂_7 = 0

This looks complete but swaps the hat. It now says the callers were coded +1 and Pell expected 0, which is a different story. The hat is the only mark that separates expected from sampled feedback; dropping or moving it changes the record.

## Workshop (20 minutes)

### Guided practice

Radio Kestrel, Saturday show 8, symbols to words (printout table with headings *Symbol line · Full sentence · Who supplied the number*):

> F̂_8 = 1    F_8 = 2    F_9 = 1

Sentence starters on the printout: "The predicted emotional feedback at show ___ was ___, which is …"; "The external emotional feedback sampled at show ___ was ___, coded by …".

Expected sentences:
- F̂_8 = 1: The predicted emotional feedback at show 8 was 1; in this record it is Pell's stated expectation before the show.
- F_8 = 2: The external emotional feedback sampled at show 8 was 2, coded by the station archivist (on the feedback scale, classroom convention, not a manuscript value).
- F_9 = 1: The external emotional feedback sampled at show 9 (the next show) was 1. The point of this row: F_8 and F_9 are the same kind of thing at two different steps.

Work the first row together, the second in pairs, the third alone, then check.

### Independent application

Harrow Point Rowing Club (invented), printed in the printout:

> Ilse's May outings (numbered from 1 within the month). Before outing 2, Ilse's stated expectation for the crew was 0. After outing 2, the club coach coded the crew's response at −1. Before outing 3, her simulation stood at −0.5.

Tasks: (a) write the three symbol lines; (b) write F̂_5 = 2 as a full sentence; (c) a crew member's notebook reads "S_3 is bigger than S_2 because 3 is bigger than 2." Say in one sentence what the subscript does and does not tell you.

Expected answers: (a) F̂_2 = 0, F_2 = −1, S_3 = −0.5. (b) "The predicted emotional feedback at outing 5 was 2" (stated expectation before outing 5). (c) The subscript names the outing; it says nothing about the size of the value. Whether S_3 is smaller than S_2 depends on the values, not on the numbers 2 and 3.

## Discussion (8 minutes)

1. "The Abstract uses F(t) and Appendix B uses F_t. Same symbol, same meaning?"
   *Expected reasoning:* Strong: No. The Abstract's F is "Feedback valence" (SST Abstract); B.1's F_t is "External emotional feedback sampled at time t" (SST Appendix B.1). The manuscript gives no crosswalk, so a reader must say which list they are using.
   *Common wrong answer:* "Yes, valence and feedback are the same thing."
   *Response:* Ask what valence would be for a feedback record (its direction, positive or negative) and whether B.1 says "valence" anywhere (it does not). The letters match; the definitions do not.
2. "Appendix B.1 gives no scale. Where did our −3 to +3 come from?"
   *Expected reasoning:* Strong: we chose it so we can write numbers; it is a classroom convention, not a manuscript value, and an archivist with a different scale would produce different numbers for the same show.
   *Common wrong answer:* "It's SST's scale."
   *Response:* Send them to B.1 to look for the number 3; there is none.
3. "Is S_t something anyone can see?"
   *Expected reasoning:* Strong: no; B.1 calls it an "Internal identity simulation". In our records S_t is a number the record supplies (from Lesson 12 we will compute it). Whether any real measurement could capture it is a Quarter 3 question.
   *Common wrong answer:* "S_t is what Pell says about himself."
   *Response:* What he says is a record of speech; the symbol names an internal simulation the manuscript proposes.

## Exit and Close (4 minutes)

**Exit ticket**
1. Write as symbols: "After tour 2, the volunteer coordinator coded the visitors' response at +2."
2. Write as words: S_5 = 0.5.
3. True or false: in this quarter, F means "Feedback valence".

**Answers**
1. F_2 = 2. 2. The internal identity simulation at step 5 was 0.5. 3. False: in Appendix B.1 F_t is the external emotional feedback sampled at time t; "Feedback valence" is the Abstract's meaning.

Close: "Now we can read the symbols. Next lesson we use the one rule B.1 gives in full: the error is the sampled feedback minus the predicted feedback."

Hand out the Q2 Project sheet; read the task aloud. The project uses Dov's choir record and is due after Lesson 16.

## Support and extension

- **Support:** give students who mix up the hat a two-colour card: hat symbols in one colour labelled "expected before", plain F in another labelled "coded after". Let them read the B.1 table aloud with a partner before the guided practice.
- **Support:** for subscript errors, write a three-row timeline (show 3 · show 4 · show 5) and have students place each symbol on its row before translating.
- **Extension:** the Abstract also lists R(t) and A(t). Ask students to search Appendix B.1 for any symbol that could stand for role or affective weight and write what they found, with section numbers. (Expected: no symbol for role; α is glossed as "affective sensitivity or emotional weighting factor", so A(t) may possibly correspond to α, but B.1 never says so, and α carries no subscript t.)

## Homework notes

Homework: Tollmere Community Theatre (invented), Wren, the new front-of-house manager; the box-office clerk codes the interval audience.

- Task 1 (2 points): F̂_2 = 2; F_2 = −1; S_4 = 0.5. Award 2 for all three, 1 for two; a hat on F_2 or a missing hat on F̂_2 loses that line.
- Task 2 (2 points): F_3 = 0 → "The external emotional feedback sampled at performance 3 was 0 (coded by the box-office clerk)"; F̂_5 = 1 → "The predicted emotional feedback at performance 5 was 1." 1 point each; the sentence must name the step.
- Task 3 (1 point): the study sheet's "F_t means Feedback valence" uses the Abstract's meaning; in SST Appendix B.1 F_t is "External emotional feedback sampled at time t". Full mark needs the correction and a section.
