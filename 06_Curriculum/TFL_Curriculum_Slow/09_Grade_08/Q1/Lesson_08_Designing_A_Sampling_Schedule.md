# Lesson 8 — Designing a Sampling Schedule
**Grade 8** · Contradiction and Limits · **Quarter 1** · **45 minutes**

| | |
|---|---|
| **Question** | How often must a record be sampled to catch the gaps we care about, and what does sampling more cost? |
| **By the end** | Students choose an interval that is sure to catch every gap of at least a stated length, count the samples it needs, compare schedules in a trade-off table, explain how taking a sample by asking about an expectation can change the record it measures (new input and a possible cue, Core 3.2), and write a sampling schedule that states what it guarantees and what it may miss. |
| **Source** | Core 3.2 Time-Displaced Reentry (second sentence); Core 3.3 Conditions of Discernibility (second paragraph); Core 4.4 Minimal Empirical Outline; Core 4.6 Scope of Empirical Specification (first sentence) |
| **Before** | [Lesson 7 — Reading a Sampled Log](Lesson_07_Reading_A_Sampled_Log.md) |
| **After** | [Lesson 9 — The Prior Behind the Reading](../Q2/Lesson_09_The_Prior_Behind_The_Reading.md) (the Quarter 1 test comes first, in its own period) |
| **Student material** | [Printout](Printouts/Lesson_08_Printout.md) · [Homework](Homework/Lesson_08_Homework.md) |
| **Materials** | Printout (the three opening schedules, the design rule, the 60-window worked example, Tobi's partly completed trade-off table and study plan, Hollis's design task, exit ticket); a number line 1–36 per pair. Optional, only with the teacher's approval under school procedures: a desk lamp and the 24-step lamp pattern below (teacher copy only) |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

**The plain idea.** Looking more often catches more. But looking costs something: time and effort, and sometimes the looking changes what is being looked at. A coach who shouts "watch the ball!" every few seconds has put the ball into the player's head.

**The design rule.** From Lesson 6, rule (i): sampling every k windows, from a window no later than window k, always catches a gap of k or more windows. Turned round, it is a design rule (classroom convention, not a manuscript value): *to be sure of catching every gap of at least g windows, sample every k windows with k no larger than g, starting no later than window k.* The largest allowed interval, k = g, needs the fewest samples. A record of N windows sampled every k windows from window k needs N ÷ k samples, rounded down.

**The term.** *Sampling schedule*: a stated plan of which windows will be sampled — the first window and the interval.

**The cost table** for a 60-window record (computed; samples counted from window k):

| Interval k | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Samples needed | 60 | 30 | 20 | 15 | 12 | 10 |
| Every gap of at least … windows is caught | 1 | 2 | 3 | 4 | 5 | 6 |

**A cost that is not a number.** If a sample is taken by asking someone what they expect, the question is itself new Input(t) in that window, and it can work as a cue. Core 3.2 says reentry is expected to depend on "the degree of cue overlap at reactivation" — and a question that names the old content overlaps with it closely. So sampling often by asking could bring back, or keep going, the very simulation whose gaps and returns it is trying to count. The invented study of Tobi Fenwick's robotics-club record, in the Workshop, is built to show this.

**What the Core says and does not say.** The Core fixes no schedule: "The present account does not fix a single observational scheme, exclusion logic, or comparison procedure." (Core 4.6). It says what any rendering would need: "some way of keeping recurrence of content, ambiguity-sensitive response, and shifts in affective intensity conceptually in view" (Core 4.4), and that tracing "must remain available in principle" (Core 3.3). So the schedule is the investigator's choice, and it must be stated, with what it can and cannot catch.

**The misunderstanding this lesson prevents.** Reading the rule backwards ("to catch gaps of 3, sample every 4 — a bigger interval is safer"), and treating more sampling as free.

## Opening Problem (6 minutes)

Board (also on the printout):

> A record will have 24 windows. We want to catch every gap of **3 or more** windows. Three schedules are offered: every 2 windows from window 2; every 4 windows from window 4; every 8 windows from window 8. Which would you choose, and why?

Pairs for two minutes, then share.

Likely answers and what to do:
- *‘Every 2.’* It works: any 3 windows in a row contain a sample. Ask how many samples it takes (12) and whether any schedule would work with fewer. (Every 3 from window 3: 8 samples.)
- *‘Every 4 — it's still more than 3, so it's safe.’* Ask the pair to draw samples at windows 4 and 8 and shade a gap at windows 5–7. Three windows, wholly between two samples: missed.
- *‘Every 8 — fewest samples.’* Fewest, but a gap of up to 7 windows can hide. Ask what the log would look like if the record had a 5-window gap at windows 9–13. (The sample at window 8 shows A, the one at 16 shows A: no gap visible.)
- *‘None of them is exactly right.’* Yes. The best schedule here is every 3, and that is today's rule.

## Mini-Lesson (10 minutes)

Script: ‘Lesson 6 gave us a rule for reading: sampling every k windows always catches a gap of k or more. Today we turn it round to design. Say which gaps matter — "every gap of at least g windows" — then choose k no larger than g, and start no later than window k. Choose k equal to g if you want the fewest samples.’ Show the counter-example from the opening on the board (samples at 4 and 8, gap at 5–7). Then introduce the term *sampling schedule*, and the cost that is not a number: ‘If each sample means asking "what are you expecting now?", every question is new input, and it may be a cue.’

### Worked example

A 60-window record. The question needs every gap of at least 3 windows.
1. Gap condition: k must be no larger than 3.
2. Fewest samples: k = 3, from window 3 → windows 3, 6, 9, … 60 → 60 ÷ 3 = **20 samples**. (From window 1 or 2 it is also 20.)
3. What it guarantees: every gap of 3 or more windows is caught. What it may miss: gaps of 1 or 2 windows.
4. Budget check: if only 12 samples can be afforded, the cost table gives k = 5. Then only gaps of 5 or more are sure to be caught, and the question as set (gaps of 3) cannot be answered with certainty. Say so; do not quietly change the question.
5. The schedule, written out: ‘Sample every 3 windows from window 3 (20 samples). Every gap of 3 or more windows is caught; gaps of 1 or 2 windows may be missed.’

### Non-example

‘To catch every gap of at least 3 windows, sample every 4 windows — a bigger interval is safer.’

It sounds cautious. It is backwards: with samples at windows 4 and 8, a 3-window gap at windows 5–7 lies wholly between them and is missed. The interval must be no *larger* than the shortest gap that has to be caught. A bigger interval is cheaper, not safer.

## Workshop (18 minutes)

### Guided practice

Tobi's study (printout), in pairs, 8 minutes. The first two rows of the table are done.

> *The Larkfield Robotics Club plans an invented study of Tobi Fenwick's expectation during one practice run of 36 windows. Sim A ‘the robot will turn left at the blue marker’. The study wants every gap of A that is at least 4 windows long. Its plan: at each sample, a club helper asks Tobi, ‘Are you still expecting the robot to turn left at the blue marker?’*

| Interval k | Samples needed (36 windows, from window k) | Every gap of at least … windows is caught |
|---|---|---|
| 1 | 36 | 1 (given) |
| 2 | 18 | 2 (given) |
| 3 | | |
| 4 | | |
| 6 | | |
| 9 | | |

Questions: (a) complete the table; (b) which interval meets the study's need with the fewest samples? (c) Using Core 3.2, explain how the helper's question could change the record the study is measuring; (d) suggest one change to the plan that lowers that risk, and say why it helps.

Expected: (a) k = 3: 12, 3; k = 4: 9, 4; k = 6: 6, 6; k = 9: 4, 9. (b) Every 4 windows from window 4: 9 samples. (c) The question is new input in that window, and it names the content of A (turning left at the blue marker): high cue overlap. Core 3.2 expects reentry to depend on "the degree of cue overlap at reactivation", so the question could bring A back after a gap, or keep it going — creating some of the returns the study is trying to count. (d) Accept any change that removes the content cue or gives it less often, with its reason: ask a question that does not name the content (‘What are you expecting now?’); record what Tobi does at the marker instead of asking; or sample no more often than the study needs — and in every case state in the write-up that sampling may have affected the record.

### Independent application

Hollis's design task (printout), alone, 10 minutes.

> *The Larkfield Model Railway Society plans an invented study of a 40-window record of its timetable keeper, Hollis Dray, on the society's open day. Sim A ‘the branch-line train will miss its slot at the junction’. The study must catch every gap of A of at least 4 windows. Each sample means stopping the layout to ask Hollis, so the society can afford at most 12 samples.*

Tasks: (a) which intervals does the gap condition allow? (b) for each allowed interval, how many samples are needed, starting at window k? (c) which interval meets both conditions? (d) write the sampling schedule, with what it guarantees and what it may miss; (e) name one cost of the chosen schedule other than the number of samples, with a reason from the Core.

Expected answers:
- (a) k = 1, 2, 3 or 4 (k no larger than 4).
- (b) 1 → 40; 2 → 20; 3 → 13 (windows 3, 6, … 39); 4 → 10.
- (c) k = 4 (10 samples); every smaller interval needs more than 12.
- (d) ‘Sample every 4 windows from window 4 (10 samples). Every gap of 4 or more windows is caught; gaps of 1 to 3 windows may be missed.’ (Starting at window 1, 2 or 3 is also correct and also needs 10 samples.)
- (e) Each stop to ask Hollis is new input and a possible cue: if the question names the branch line or the junction, its cue overlap with A is high, and Core 3.2 expects reentry to depend on cue overlap, so the questions could bring A back. Accept also: stopping the layout changes what Hollis is watching, so the input in the sampled windows is not the input of an ordinary open day.

### Optional lamp demonstration

Only with the teacher's approval under school procedures; nothing is scored and nothing about anyone is recorded. It can replace the guided practice. The teacher stands a desk lamp at the front and works through this 24-step pattern (teacher copy only; 1 = on, 0 = off), saying each step number aloud:

`1 1 1 1 0 1 1 1 0 0 1 1 1 1 1 0 1 1 1 1 0 0 0 1`

Three groups look up only on their own steps — every 2 steps from step 2, every 3 from step 3, every 6 from step 6 — and log on or off. Then the pattern goes on the board. Truth: off-runs at step 5 (1 step), steps 9–10 (2), step 16 (1) and steps 21–23 (3); the lamp comes back on 4 times. Every 2 sees off at 10, 16 and 22 (3 returns) and misses step 5. Every 3 sees off at 9 and 21 (2 returns) and misses steps 5 and 16. Every 6 sees the lamp on every time (0 returns). The lamp has no expectations: the demonstration is about sampling only.

## Discussion (7 minutes)

1. ‘Why not just sample every window?’
   *Expected reasoning:* It catches every gap, but it costs the most samples (60 in the worked example). And when a sample means asking, every question is new input and a possible cue (Core 3.2), so the record may change because it is being taken. The right schedule depends on the shortest gap the question needs.
   *Common wrong answer:* ‘More data is always better.’
   *Response:* Go back to Tobi's study: 36 questions that each name the blue marker. Ask what those questions might do to the gaps the study is counting.
2. ‘The Core gives no sampling interval. Is that a gap in the Core?’
   *Expected reasoning:* The Core leaves it open on purpose: it "does not fix a single observational scheme" (Core 4.6), while Core 4.4 says what any rendering would need. The interval depends on the question (which gaps matter), so a single number fixed in advance would not suit records with very different gaps. A student may still argue that this leaves real work undone; that is fair, as long as the student does not claim the Core says something it does not.
   *Common wrong answer:* ‘Yes — the Core should say to sample every 3 windows.’
   *Response:* Ask: ‘Why 3, and not 2 or 5?’ The answer depends on which gaps matter, which the Core cannot know in advance. ‘What the Core does ask is that recurrence be kept in view. Our job is to state how our schedule does that.’
3. ‘A team sampled every 3 windows and saw no gaps at all. Their report says: "Our schedule guarantees there were no gaps." What should it say?’
   *Expected reasoning:* The schedule guarantees only that there were no gaps of 3 or more windows; gaps of 1 or 2 windows could lie between samples (rule ii). The report should say: ‘No gap of 3 or more windows; gaps of 1 or 2 windows cannot be ruled out.’
   *Common wrong answer:* ‘That's fine — no gaps were seen.’
   *Response:* Ask the student to draw two samples 3 windows apart with a 2-window gap between them. ‘Seen nothing is not the same as nothing there.’

## Exit and Close (4 minutes)

**Exit ticket**
1. A 50-window record: to catch every gap of at least 5 windows, what is the largest interval, and how many samples does it need from window 5?
2. Name one cost of sampling every window other than the number of samples.
3. Write the sampling schedule for question 1, saying what it guarantees and what it may miss.

**Answers**
1. 5; 10 samples (windows 5, 10, … 50).
2. If each sample is a question about the expectation, it is new input and a possible cue (Core 3.2, cue overlap), so it can bring the simulation back or keep it going and change the record.
3. ‘Sample every 5 windows from window 5 (10 samples). Every gap of 5 or more windows is caught; gaps of 1 to 4 windows may be missed.’

Close: ‘This quarter: what counts as a contradiction, what can follow it, returns after a gap and what they depend on, and what a record can and cannot show. The Quarter 1 project is due now, and the Quarter 1 test is next, in its own period. Quarter 2 asks what shapes the simulation that forms when input is unclear: the belief prior.’

## Support and extension

- **Support.** Give the number line 1–36 with four rows of boxes (every 2nd, 3rd, 4th and 6th cell boxed), so students count boxes instead of dividing; and the design rule on a card: "gaps of g or more → interval no bigger than g, starting no later than window g". Students who reverse the rule test their interval by shading a gap of g windows between two boxes.
- **Extension.** A team has 10 samples for a 40-window record and expects short gaps early on. Write a schedule with 6 samples in windows 1–12 and 4 samples in windows 13–40, and say which gap lengths it is sure to catch in each part. (For example: every 2 windows from window 2 up to window 12 catches every gap of 2 or more inside windows 1–12; then windows 19, 26, 33 and 40 catch every gap of 7 or more inside windows 13–40. Strong answers say that an uneven schedule must state its guarantee part by part.)

## Homework notes

New case: Esther Quaye is planning an invented study for the Larkfield Canal Trust: a 48-window record of a narrowboat steerer's expectation ‘the swing bridge will open before the boat reaches it’. Each sample means radioing the steerer to ask, ‘Do you still expect the bridge to open before you reach it?’

- **Task 1 (2 points).** To catch every gap of at least 4 windows: largest interval 4 (1 point); 12 samples from window 4 (1 point).
- **Task 2 (2 points).** With a budget of 8 samples: interval 6 (48 ÷ 6 = 8), from window 6 (1 point); it is sure to catch only gaps of 6 or more, so gaps of 1 to 5 windows — including the 4- and 5-window gaps the study wanted — may be missed (1 point).
- **Task 3 (1 point).** The radio question is new input that names the content (the bridge opening before the boat arrives): high cue overlap, and Core 3.2 expects reentry to depend on cue overlap, so the questions could bring the expectation back or keep it going. Credit the point for the effect plus either the Core 3.2 reason or a sensible fix (a question that does not name the content; recording what the steerer does instead).
