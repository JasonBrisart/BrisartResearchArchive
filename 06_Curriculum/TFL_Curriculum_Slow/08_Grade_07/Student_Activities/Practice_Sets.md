# Practice Sets
**Grade 7** · Persistence Is Not Accuracy · **All four quarters** · **Student practice with teacher answers**

One set per quarter, on new invented records from the Fernmouth Swimming Baths. Hamish Reid (he) is the pool attendant; Yara Haddad (she) coaches the swim club. Their records appear nowhere else in the year. Each set climbs: the first tasks use one rule at a time, the last ones combine rules and ask for a judgement. Teacher answers are in the final section.

Rules used in these sets (all classroom conventions, not manuscript values):
- E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case). (classroom convention, not a manuscript value)
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value)
- Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window. These labels are our reading of Core 2.3's words 'released, replaced, or allowed to decay'; the Core does not say how to tell them apart. (classroom convention, not a manuscript value)
- Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record. (classroom convention, not a manuscript value)
- An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)

## Quarter 1 — Lane Ropes

Use after Lesson 4 (tasks 1–3) and after Lesson 7 (tasks 4–6).

1. **Three pass marks.** Hamish's `Sim(t)`: *the 7:00 swimmers will ask for lane 3 to be roped off.* E(1) = 10, fading rate 3, no reinforcement. Find the run at θ = 4, θ = 6 and θ = 8. Which way does the run move as θ rises?
2. **Three fading rates.** Yara's `Sim(t)`: *the relay team will finish under two minutes.* E(1) = 8, θ = 6. Find the run with fading rate 1, 2 and 3.
3. **One reinforced window.** Hamish's `Sim(t)`: *the changing-room drain will block before noon.* E(1) = 6, fading rate 2, θ = 5. The record states E(t) = 9 in window 2 (a reinforced window). Give E(t) in each active window and the run. Then find the run if window 2 had not been reinforced.
4. **Three endings.** Yara's three simulations at one gala practice, θ = 5, fading rate 3. Give each run and name each ending with the record detail that decides it.
   - (a) *the starting horn will sound late*: E(1) = 8, no reinforcement.
   - (b) *the timing board will show the wrong lane*: E(1) = 9; the record states E(t) = 1 in window 2.
   - (c) *the backstroke swimmer will false-start*: E(1) = 10, no reinforcement; in window 3 a different `Sim(t)`, *the breaststroke swimmer will false-start*, is active.
5. **Is it fair?** Hamish's `Sim(t)` on two mornings is the same: *the lifeguard chair will need moving to the deep end.* Morning A: E(1) = 9, fading rate 4, run 3. Morning B: E(1) = 6, fading rate 4, run 2. Hamish says: "The higher E(t) made the difference." On morning A two notices on the door disagreed about which end the club would use; on morning B the timetable said plainly that the club would use the deep end. (a) What is the second difference? (b) Redesign the comparison so that only E(1) differs.
6. **Everyday or technical?** Sort each sentence. Rewrite the everyday ones without the word "persistent" or "persisted".
   - (a) "Everyone at the baths knows how persistent Yara can be when a swimmer wants to stop."
   - (b) "Hamish's `Sim(t)` persisted from window 1 to window 3."
   - (c) "The leaking tap in the showers was a persistent nuisance all winter."

## Quarter 2 — The Baths Deck

Use after Lesson 12 (tasks 1–2) and after Lesson 16 (tasks 3–4).

Twelve invented cards from one week at the baths. Runs were found with θ = 5.

| Card | Who | `Sim(t)` | Written at | Outcome known at | Run | Outcome record |
|---|---|---|---|---|---|---|
| BD1 | Hamish | the 6:30 early swim will have more than 15 swimmers | Mon 06:00 | Mon 06:45 | 5 | 19 swimmers |
| BD2 | Yara | every under-12 swimmer will pass the 50-metre test | Mon 16:00 | Mon 17:00 | 4 | two did not pass |
| BD3 | Hamish | the pool thermometer will read 28 °C at opening | Tue 06:50 | Tue 07:00 | 2 | 28 °C |
| BD4 | Yara | the relay team will finish under 2 minutes 30 seconds | Tue 17:10 | Tue 17:40 | 6 | 2 minutes 34 seconds |
| BD5 | Hamish | a blue towel will be handed in to lost property by closing | Tue 12:00 | Tue 21:00 | 1 | a blue towel was handed in at 15:20 |
| BD6 | Yara | Wednesday's session will be a bit of a mess | Wed 15:00 | Wed 18:00 | 3 | the session ended at 18:00 |
| BD7 | Hamish | the chlorine reading will be in range at 12:00 | Wed 09:00 | Wed 12:00 | 4 | in range |
| BD8 | Yara | the diving board will be closed for repairs on Saturday | Thu 10:00 | Sat 09:00 | 2 | it was open |
| BD9 | Hamish | the café will run out of hot chocolate before 11:00 | Thu 08:00 | Thu 11:00 | 3 | ran out at 10:15 |
| BD10 | Yara | the new starter will swim a width without a float | Fri 16:00 | Fri 16:40 | 4 | she needed a float |
| BD11 | Hamish | the deep-end lane rope will come loose | Fri 15:30 | Fri 15:30 | 5 | it came loose |
| BD12 | Yara | the gala programmes will arrive from the printer before Friday | Mon 09:00 | Mon (next week) 10:00 | 1 | they arrived the following Monday |

1. **Labels.** Give every card an accuracy label. Which card cannot be judged, and why? Which card is back-filled, and what happens to it?
2. **The table.** Build the four-box table at the cut-off of 4 windows from the cards that may enter it, and give both row rates.
3. **The flaw.** A notice in the staff room says: *"BD4 ran for 6 windows, the longest run in the deck, so it was Yara's best prediction of the week."* Say what is wrong, using Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
4. **Two scales.** Sort each statement: about intensity (E(t)), about confidence, or confusing the two.
   - (a) "Hamish said he was 'certain' the thermometer would read 28 °C."
   - (b) "Yara's E(t) was 8 as the relay team dived in."
   - (c) "BD4 had high E(t), so Yara was sure of it."
   - (d) "Hamish's E(t) was 3 while he checked the chlorine."

## Quarter 3 — Swim Gala Records

Use after Lesson 18 (tasks 1–2, the pooling section) and after Lesson 22 (tasks 3–4).

1. **Counter-results first.** Before the gala records are opened, the club writes the claim: *"In the gala records, long-running cards are accurate more often than short-lived cards."* Judge each proposed counter-result as genuine, vague or impossible, and give the reason.
   - (a) "A long-running card has a run of fewer than 4 windows."
   - (b) "The records turn out a bit strange."
   - (c) "The long-running row rate is equal to or below the short-lived row rate."

2. **Pooling section.** The gala records come in two sets, all cards prospective and judged.

| Set | Long-running: accurate / cards | Short-lived: accurate / cards |
|---|---|---|
| Set 1 (heats) | 2 / 4 | 3 / 4 |
| Set 2 (finals) | 5 / 6 | 0 / 2 |

   (a) Give the row rates for each set. (b) Build the pooled table by adding the matching boxes and give its row rates. (c) Average the two sets' percents for each row and compare with (b): which is the pooled row rate, and why? (d) Do the two sets point the same way? Is the counter-result in task 1(a) met in the pool, and in each set? Write one sentence a careful reporter would write about the pool and its parts.

3. **Pattern or case?** Sort each statement into a pattern claim or a case claim. Say whether the gala records support it, and for each case claim name the record that would settle it.
   - (a) "In the pooled gala records, 7 of 10 long-running cards were accurate."
   - (b) "Yara's card about the 100-metre final was accurate."
   - (c) "Because it was long-running, Hamish's card about the medal table is 70% accurate."
   - (d) "At every swimming baths, long-running expectations come true more often."
4. **Repair the sheet.** The club's draft record sheet has three columns: *Swimmer · How nervous · Was it right?* List the columns a fair record needs, and give one reason for each change, naming the mistake it prevents.

## Quarter 4 — Gala Argument

Use after Lesson 27 (tasks 1–3) and before the Quarter 4 test (task 4).

Ten prospective, judged cards from the gala weekend (runs found with θ = 5):

| Card | GA1 | GA2 | GA3 | GA4 | GA5 | GA6 | GA7 | GA8 | GA9 | GA10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Run | 6 | 5 | 4 | 4 | 3 | 3 | 3 | 2 | 1 | 2 |
| Accuracy | inaccurate | accurate | accurate | accurate | inaccurate | accurate | accurate | inaccurate | inaccurate | inaccurate |

1. **The table.** Build the four-box table at the cut-off of 4 windows and give both row rates.
2. **The argument.** Write an argument outline in five parts (claim · reason from the source · evidence from the records · counter-result · bounded conclusion) about whether a card's run is evidence that it was accurate. Quote Core 2.3 with its section for the reason. The counter-result, written before the cards were sorted, was: *every long-running card accurate and every short-lived card inaccurate.*
3. **Same cards, other cut-offs.** Re-sort the ten cards at cut-offs of 3 and 5 windows. Give the row rates. Which of your results are convention-dependent?
4. **Two challenges.** For each, say whether it lands (and on which part of your outline) or misses, and revise the part that is hit.
   - (a) *"Your evidence uses a cut-off of 4, which is a classroom convention; at 5 the gap disappears."*
   - (b) *"These swimmers are invented, so your argument says nothing about real swimmers."*

## Teacher answers (teacher only)

### Quarter 1 — Lane Ropes

1. θ = 4: 10, 7, 4, 1 → carried after windows 1–3 (4 is at θ) → run 4. θ = 6: 10, 7, 4 → run 3. θ = 8: 10, 7 → run 2. As θ rises the run gets shorter (it never gets longer).
2. Rate 1: 8, 7, 6, 5 → run 4. Rate 2: 8, 6, 4 → run 3. Rate 3: 8, 5 → run 2.
3. 6, 9, 7, 5, 3 → carried after windows 1–4 → run 5 (no fading applied in window 2). Without reinforcement: 6, 4 → run 2.
4. (a) 8, 5, 2 → run 3, decayed (fell by exactly the fading rate, from 5 to 2, below θ). (b) 9, 1 → run 2, released (a stated fall of 8, larger than the fading rate of 3). (c) 10, 7 → run 2, replaced (E(2) = 7 is at or above θ, and a different `Sim(t)` is active in window 3).
5. (a) Ambiguity was not held constant: on morning A the notices disagreed (unclear which end), on morning B the timetable made it plain. Either difference could explain the different runs. (b) Same `Sim(t)`, same fading rate, same clarity (for example, both mornings with the plain timetable), and only E(1) different.
6. (a) Everyday (a trait of a person; the course never describes characters this way) → "Everyone at the baths knows Yara keeps encouraging a swimmer who wants to stop." (b) Technical: a `Sim(t)` staying active across windows; leave it. (c) Everyday → "The leaking tap in the showers was a nuisance all winter."

### Quarter 2 — The Baths Deck

1. Accurate: BD1, BD3, BD5, BD7, BD9, BD11. Inaccurate: BD2 (two did not pass), BD4 (2:34 is not under 2:30), BD8, BD10, BD12. BD6 cannot be judged: "a bit of a mess" fails the identifiability rule (a second reader could not decide whether it came true). BD11 is back-filled (written 15:30, outcome known 15:30, the same minute): listed separately, kept, left out of the table and rates.
2. Long-running: BD1 A, BD7 A; BD2 I, BD4 I, BD10 I → 2/5 = 40%. Short-lived: BD3 A, BD5 A, BD9 A; BD8 I, BD12 I → 3/5 = 60%. All four boxes are used.
3. A run of 6 shows that E(t) stayed at or above θ long enough to carry the simulation through five windows. E(t) "functions exclusively as a persistence condition" and "does not contribute representational content" (Core 2.3), so what kept BD4 going had no say in what it predicted. BD4's outcome record shows it was inaccurate (2:34). "Longest" says nothing about "best".
4. (a) confidence; (b) intensity; (c) confuses the two (high E(t) does not show sureness); (d) intensity.

### Quarter 3 — Swim Gala Records

1. (a) impossible: by the cut-off rule a long-running card has a run of 4 or more, so this can never happen; it tests nothing. (b) vague: no table could show "a bit strange". (c) genuine: a table can show it, and it would count against the claim.
2. (a) Set 1: long 2/4 = 50%, short 3/4 = 75%. Set 2: long 5/6 = 83%, short 0/2 = 0%. (b) Pooled: long 7/10 = 70%, short 3/6 = 50%. (c) Averages: long about 67%, short about 38%; the pooled rates come from adding counts, because the sets have different numbers of cards in each row. (d) No: Set 1 favours short-lived cards, Set 2 long-running cards. The counter-result is not met in the pool or in Set 2; it is met in Set 1. Model sentence: "Pooled over 16 invented gala cards, long-running cards were accurate 7 of 10 times (70%) and short-lived 3 of 6 (50%), but the heats went the other way (50% against 75%), so the pool hides a set that disagrees."
3. (a) pattern, supported. (b) case: needs that card's outcome record (the final's result). (c) case reasoning from a rate: not supported; a rate is not a verdict on one card, which needs its own outcome record. (d) pattern far beyond the records: not supported (invented cards from one baths).
4. Card id; `Sim(t)` written so a second reader could check it (identifiability); written at (prevents back-filled entries passing as prospective); E(t) by window on the 0–10 coding scale, kept apart from how sure anyone was (prevents "How nervous" mixing intensity with sureness); θ and run; outcome record and outcome known at (accuracy from a record, not from memory); accuracy label (accurate / inaccurate / cannot be judged); notes on selection. "Was it right?" becomes the outcome record plus the label.

### Quarter 4 — Gala Argument

1. Long-running: GA2 A, GA3 A, GA4 A; GA1 I → 3/4 = 75%. Short-lived: GA6 A, GA7 A; GA5 I, GA8 I, GA9 I, GA10 I → 2/6 = 33%.
2. Model outline. *Claim:* how long a simulation persisted is not, by itself, evidence that it was accurate. *Reason:* "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting." (Core 2.3): the run comes from E(t), which has no say in what is predicted. *Evidence:* in these ten invented cards, long-running cards were accurate 3 of 4 times (75%) and short-lived 2 of 6 (33%); all four boxes are used. *Counter-result:* not met (one long-running card inaccurate, two short-lived accurate). *Bounded conclusion:* in these ten invented cards long-running cards were accurate more often, but every box is used, so a card's run did not tell us whether it was accurate; the cards show nothing about real swimmers, and the difference may depend on the cut-off.
3. Cut-off 3: long 5/7 = 71%, short 0/3 = 0%. Cut-off 5: long 1/2 = 50%, short 4/8 = 50%. Convention-dependent: the size of the gap and whether there is one at all (75% against 33% at 4; 71% against 0% at 3; equal at 5). Not convention-dependent here: every cut-off leaves inaccurate cards among the long-running ones.
4. (a) Lands, on the evidence part: it is correct (the cut-off is a convention, and at 5 the rates are equal). Revise: report the rates at 3, 4 and 5 and say the gap depends on the cut-off. (b) Misses if the bounded conclusion already says the cards show nothing about real swimmers; it lands only on an outline that made a claim about real people.
