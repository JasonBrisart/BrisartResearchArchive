# Reteaching
**Grade 7** · Persistence Is Not Accuracy · **All four quarters** · **Eight short routines for the teacher**

One routine for each of the year's predicted misconceptions (M1–M8 in the [level overview](../00_GRADE_OVERVIEW.md)). Each takes about 10 minutes with a small group, uses a fresh invented case from the Fernmouth Post Office, and ends with a two-item check. Edie Marsh (she) works the sorting machine; Ravi Kumar (he) drives the post van. These cases appear nowhere else in the year.

Every routine uses the year's rules as printed in the lessons: θ = 5 unless stated, "at or above" carries, the run-counting rule, the fading rule, the accuracy rule, the prospective rule, the 4-window cut-off and row rates to the nearest whole percent — each a classroom convention, not a manuscript value. Print the rule a routine needs on the card you hand out.

| Routine | Misconception | Use it when a student… |
|---|---|---|
| "Two dials" | M1 "If it lasted, it must have been right." | reads accuracy off a run, either way round |
| "Pass mark" | M2 "Raising the threshold gives more persistence." | moves a run the wrong way, or miscounts at θ |
| "Two columns" | M3 "High E(t) means the character was sure." | treats E(t) as sureness |
| "Before the outcome" | M4 "Being right is what keeps a simulation going; wrong ones stop at once." | overcorrects M1, or misreads Core 2.1's table |
| "Dictionary versus course" | M5 "Persistence means you can't stop thinking about it / something is wrong with the person." | uses "persistent" in its everyday or clinical sense |
| "Which claim?" | M6 "A row rate tells you whether this episode was right." | turns a rate into a verdict on one card |
| "Clock check" | M7 "Writing it down afterwards is just as good." | keeps back-filled entries in a table or rate |
| "Find the sentence" | M8 "The Core says the threshold is 5 (and the cut-off is 4 windows)." | gives a convention a Core section |

## M1 — "Two dials"

**Case.** Edie has two expectations at the start of the Monday sort, both with E(1) = 8, fading rate 2, θ = 5.
- A: *the sorting machine will jam on the large envelopes.* E(t) 8, 6, 4 → run 3. Outcome record: it jammed at 06:40.
- B: *the sorting machine will reject the parcels with torn labels.* E(t) 8, 6, 4 → run 3. Outcome record: the torn-label parcels went through.

**Script (10 minutes).**
1. (2 min) Show only the runs. Ask: "Which of Edie's expectations was right?" Let students guess; write the guesses down.
2. (3 min) Draw two dials on the board. Dial 1 is E(t): it decides how long a simulation stays active. Dial 2 is the outcome record: it decides whether what the simulation said happened. Read Core 2.3 aloud: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
3. (3 min) Reveal the outcomes. A was accurate, B inaccurate — with identical E(t) and identical runs. Ask: "What could the run have told you about which one was right?" (Nothing: the runs are the same, the accuracy differs.)
4. (2 min) Students write: "A run tells me ___; the outcome record tells me ___."

**Check.**
1. Ravi has two expectations on his round, both with E(1) = 6, fading rate 2, run 2: *the Hill Farm parcel will need a signature* and *the Mill Lane gate will be locked.* From the runs alone, which is more likely to be accurate?
2. A student writes: *"Edie's simulation stayed active for 7 windows, so the machine must have jammed."* Correct the sentence.

**Answers.**
1. Neither: the runs are identical and a run is not, by itself, evidence of accuracy; only each outcome record can tell.
2. "Edie's simulation stayed active for 7 windows; that shows how long it persisted, not whether the machine jammed. The outcome record decides that."

## M2 — "Pass mark"

**Case.** One column of E(t) values for Edie's `Sim(t)` *the second sorting run will finish before 07:30*: E(1) = 9, fading rate 2, no reinforcement — 9, 7, 5, 3, 1.

**Script (10 minutes).**
1. (2 min) Write the column on the board. Explain the pass mark: θ is the pass mark a window's E(t) must reach (at or above) to carry the simulation into the next window.
2. (4 min) Mark the same column three times, against pass marks 4, 6 and 8. For each, students tick the windows that carry and count the active windows. θ = 4: carried after 9, 7, 5 → run 4. θ = 6: carried after 9, 7 → run 3. θ = 8: carried after 9 → run 2.
3. (2 min) Ask: "The pass mark went up. Did more windows pass, or fewer?" (Fewer.) "So did the run get longer or shorter?" (Shorter.) A higher pass mark means fewer pass.
4. (2 min) Stress the counting: the last active window counts even though it does not carry.

**Check.**
1. Ravi's `Sim(t)`: *the van will reach the depot before the rain.* E(1) = 10, fading rate 4. Find the run at θ = 2, θ = 5 and θ = 7.
2. A student writes: *"To keep Ravi's simulation going longer, raise the threshold."* Correct it.

**Answers.**
1. θ = 2: 10, 6, 2, 0 → carried after windows 1–3 (2 is at θ) → run 4. θ = 5: 10, 6, 2 → run 3. θ = 7: 10, 6 → run 2.
2. Raising the threshold can only keep the run the same or make it shorter: fewer E(t) values reach a higher threshold. A longer run would need a lower threshold (or a slower fading rate).

## M3 — "Two columns"

**Case.** Six Post Office moments, each with E(t) and what the character said about how sure they were.

| Moment | E(t) | Stated sureness |
|---|---|---|
| Edie, first morning on the new sorting machine, expecting it to jam | 10 | "no idea whether it will" |
| Ravi, an ordinary Tuesday, expecting the Hill Farm gate to be open | 1 | "certain" |
| Edie, expecting the 6:00 mail bags to be late | 7 | "fairly sure" |
| Ravi, expecting a queue at the parcel counter | 6 | "fairly sure" |
| Edie, expecting a misprinted postcode on the green envelopes | 3 | "unsure" |
| Ravi, expecting the van's tyre pressure light to come on | 8 | "certain" |

**Script (10 minutes).**
1. (2 min) Read Core 2.1: E(t) is "the felt intensity attached to the current cycle". Confidence is how sure a character says they are that a `Sim(t)` will come true; it is not one of TFL's declared variables.
2. (4 min) Students mark each row: do the two columns point the same way (both high or both low) or opposite ways? Rows 1 and 2 point opposite ways: very intense but no idea; hardly intense but certain.
3. (2 min) Ask: "If E(t) and sureness were the same thing, could rows 1 and 2 exist?" (No.)
4. (2 min) Students relabel a column headed *E(t) (how sure)* as *E(t)* and add a separate *stated sureness* column.

**Check.**
1. Sort: *"Ravi's E(t) was 8 as the dog ran at the van."*
2. Sort: *"Edie's E(t) was low, so she can't have been sure the bags would be late."*

**Answers.**
1. Intensity (an E(t) value).
2. Confuses the two: a low E(t) says the moment was not intense; it says nothing about how sure Edie was.

## M4 — "Before the outcome"

**Case.** Ravi's `Sim(t)`: *the parcel for the Quay Road shop will be signed for by 11:00.* E(1) = 8, fading rate 1, θ = 7: E(t) 8, 7, 6 → run 3. The simulation is not active in window 4. The outcome record (signed for at 10:52) was known 20 minutes after the simulation formed.

**Script (10 minutes).**
1. (3 min) Draw a timeline. Mark windows 1–3 at the left; mark "outcome known" 20 minutes later at the far right. Under the classroom convention of 200 ms per window, the run lasted 0.6 s.
2. (3 min) Ask: "Could being right have ended the simulation?" (No: when it stopped, nothing had happened yet; the parcel was signed for 20 minutes later.) What ended it, by the rules? (E(3) = 6 is below θ = 7.)
3. (2 min) Ask the reverse: "Do wrong simulations stop at once?" Show Edie's B card from "Two dials" if the group has seen it, or any long-running inaccurate card from the year: wrong simulations can run long.
4. (2 min) Read Core 2.1's second table row: "When prior state and incoming information align, the expectation is maintained; when they diverge, revision becomes more likely." Say plainly: input that does not fit an active simulation does matter to what happens next — that is mismatch during the run, not whether the simulation came true later.

**Check.**
1. Edie's `Sim(t)` *the Tuesday bag from the Lock post box will be the heaviest* ended in window 2; the bags were weighed the next morning, and it was right. A student says: "It stopped because it was right." Could that be so?
2. Correct: *"In TFL, wrong simulations stop straight away."*

**Answers.**
1. No: it stopped long before the outcome existed, so being right could not have stopped it.
2. Nothing in the year's rules or in Core 2.3 makes wrong simulations stop at once; a simulation is carried while E(t) is at or above θ, and inaccurate simulations can run long. Core 2.1's table says mismatch with incoming input makes revision more likely; that is about the input during the run.

## M5 — "Dictionary versus course"

**Case.** Six Post Office sentences.
1. "Ravi's `Sim(t)` persisted from window 1 to window 4."
2. "The persistent drizzle soaked the parcels on the van."
3. "Edie is persistent about getting every postcode right."
4. "Edie's `Sim(t)` was not carried into window 3."
5. A poster in the sorting office: *"Persistent worries? See your doctor."*
6. "Ravi kept thinking about the lost parcel all weekend."

**Script (10 minutes).**
1. (2 min) Recall the technical term: persistence is a simulation staying active from one window into the next. The course uses it with that one meaning only.
2. (4 min) Students sort the sentences into TECHNICAL (1, 4) and EVERYDAY (2, 3, 5, 6). Sentence 4 has no "persist" word but uses the technical idea.
3. (2 min) For sentence 3: the course never describes a character as persistent; persistence belongs to a simulation in windows, not to a person. For sentence 5: the course never diagnoses anyone, and Core 5.4 says TFL does not prescribe clinical protocols ("Nor does it prescribe therapeutic methods, behavioral interventions, or clinical protocols."). For sentence 6: a weekend is far outside a "short-timescale" account (Core 5.4).
4. (2 min) Rewrite the everyday sentences without the word: "The steady drizzle soaked the parcels"; "Edie checks every postcode carefully".

**Check.**
1. Technical or everyday: *"Ravi is a persistent driver."* Rewrite if everyday.
2. Technical or everyday: *"Edie's `Sim(t)` was carried into window 2."*

**Answers.**
1. Everyday (a trait of a person) → "Ravi keeps driving his round in all weathers."
2. Technical: a simulation carried from one window to the next.

## M6 — "Which claim?"

**Case.** The Post Office post-room deck: 12 invented, prospective, judged cards. Long-running 4 of 5 accurate (80%); short-lived 3 of 7 accurate (43%). Card R12 is long-running; its outcome page is in the next folder and has not been read.

**Script (10 minutes).**
1. (2 min) A pattern claim is about how often something happens across many episodes; a case claim is about one episode.
2. (5 min) Sort four statements and, for each case claim, name the record that would settle it:
   - (a) "In the post-room deck, 4 of 5 long-running cards were accurate." (pattern; supported)
   - (b) "Edie's card R9 was accurate." (case; needs R9's outcome record)
   - (c) "R12 is long-running, so it is 80% accurate." (case reasoning from a rate; not a verdict — needs R12's outcome record)
   - (d) "Long-running expectations come true more often in every post office." (pattern far beyond 12 invented cards; not supported)
3. (3 min) Turn to the next folder and read R12's page aloud: *the van was not delayed* against R12's `Sim(t)` *the van will be delayed at the level crossing*. R12 was inaccurate. Ask: "Did the 80% get that wrong?" (No: the 80% was never about R12. It describes the deck.)

**Check.**
1. Pattern or case: *"3 of the 7 short-lived cards were accurate."*
2. Fix: *"R4 is short-lived, so it was probably wrong."*

**Answers.**
1. Pattern claim about the deck; supported.
2. Whether R4 was accurate is a case claim: read R4's outcome record. A row rate describes the deck, not R4.

## M7 — "Clock check"

**Case.** Edie's log of eight expectations on one Thursday.

| Entry | Written at | `Sim(t)` | Outcome known at | Accuracy |
|---|---|---|---|---|
| E1 | 05:50 | the Lock post box bag will be the heaviest | 06:30 | inaccurate |
| E2 | 06:05 | the machine will stop for a jam before 07:00 | 07:00 | accurate |
| E3 | 07:20 | the 7:00 van left on time | 07:00 | accurate |
| E4 | 06:40 | the parcel counter will open with a queue | 09:00 | inaccurate |
| E5 | 08:10 | the misprinted envelopes will be sent back | 10:00 | inaccurate |
| E6 | 10:30 | the afternoon bags will be lighter | 14:00 | accurate |
| E7 | 12:15 | the stamp order will arrive at 12:15 | 12:15 | accurate |
| E8 | 13:00 | the sorting machine will be serviced today | 17:00 | inaccurate |

**Script (10 minutes).**
1. (2 min) Recall the prospective rule: an entry is prospective only if its written-at time is earlier than its outcome-known time; the same minute or later is back-filled.
2. (3 min) Students compare the two clock columns line by line and circle the back-filled entries: E3 (written after the outcome) and E7 (the same minute).
3. (3 min) Compute the share accurate both ways. Prospective only: E2 and E6 of six → 2/6 = 33%. With the back-filled entries: 4/8 = 50%.
4. (2 min) Ask: "Why are both back-filled entries 'accurate'?" (They were written with the answer in view.) Back-filled entries are listed separately and left out of every table and rate; they are never deleted.

**Check.**
1. Ravi writes at 14:20: *the 14:00 collection was late*; the outcome was known at 14:10. Prospective or back-filled?
2. A log has 5 prospective entries (2 accurate) and 2 back-filled entries (both accurate). Give the share accurate that the year's rules allow.

**Answers.**
1. Back-filled (written after the outcome was known).
2. 2/5 = 40%; the two back-filled entries are listed separately, not counted.

## M8 — "Find the sentence"

**Case.** Four numbers the class has used all year: θ = 5; a fading rate of 2 per window; long-running means 4 windows or more; one window is 200 ms. And the first paragraph of Core 2.5, printed in full:

> "TFL is governed by a minimal parameter structure. Relative integration weights determine how strongly sensory evidence, retrieved memory content, and predictive simulation contribute to the current state within each window. A persistence threshold determines whether a simulation remains active into the next cycle. Conditions of fading govern how quickly affective support and simulation strength diminish when the loop is not reinforced, while conditions of revision determine how strongly contradiction redirects the active simulation. Together, these define the controllable dimensions of the model without introducing new components." (Core 2.5)

**Script (10 minutes).**
1. (4 min) For each number, students search the paragraph for a sentence that states it. They underline the nearest sentence: the threshold sentence for θ, the fading sentence for the fading rate; nothing at all for the cut-off or for 200 ms.
2. (3 min) Ask: "Does any sentence give a number?" (No.) So each number is a classroom convention: a number or rule chosen for practice that the manuscripts do not give, always labelled as such.
3. (3 min) Students rewrite *"θ = 5 (Core 2.5)"* as *"θ = 5 (classroom convention, not a manuscript value); Core 2.5 names a persistence threshold but gives no value."*

**Check.**
1. Correct: *"The Core says a long-running simulation lasts 4 windows or more."*
2. Correct: *"Ravi's fading rate of 3 comes from Core 2.5."*

**Answers.**
1. The 4-window cut-off is a classroom convention; the Core gives no cut-off.
2. Core 2.5 names "Conditions of fading" but gives no rate; 3 is a classroom convention set for the record.
