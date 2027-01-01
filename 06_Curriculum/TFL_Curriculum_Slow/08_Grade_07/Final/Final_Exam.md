# Final Exam — Kittiwake Point
**Grade 7** · Persistence Is Not Accuracy · **Quarter 4** · **45 minutes** · **50 points**

Name: ______  Date: ______

Answer every item in the space on this paper; every rule and source sentence you need is printed below, every card is invented, the teacher calls each checkpoint, and the item 4 slip is handed to you only after you have written item 3.

**Rules for this paper** (all classroom conventions, not manuscript values)
- E(t) is coded from 0 (no intensity described) to 10 (the highest intensity in the case). (classroom convention, not a manuscript value)
- The persistence threshold θ is 5 unless the task states another value; a simulation is carried into the next window when E(t) is at or above θ. (classroom convention, not a manuscript value)
- A simulation is active in the window where it forms. It is active in the next window only if it was active in this window, E(t) in this window is at or above θ, and no different Sim(t) replaces it. The persistence run is the number of windows in which it is active. (classroom convention, not a manuscript value)
- With no reinforcement, E(t) in the next window = E(t) in this window − the fading rate (never below 0). In a reinforced window the record states E(t) and the fading rate is not applied in that window. (classroom convention, not a manuscript value)
- Decayed: E(t), falling by the fading rate, dropped below θ. Released: E(t) dropped below θ in one recorded fall larger than the fading rate. Replaced: a different Sim(t) was active in the next window. These labels are our reading of Core 2.3's words 'released, replaced, or allowed to decay'; the Core does not say how to tell them apart. (classroom convention, not a manuscript value)
- Ending steps: look at E(t) in the last active window. If it is at or above θ and a different Sim(t) is active in the next window, the ending is replaced. If it is below θ, it is decayed when it fell by exactly the fading rate and released when the record states a fall larger than the fading rate. (classroom convention, not a manuscript value)
- One window is treated as 200 ms; seconds = windows × 0.2. (classroom convention, not a manuscript value)
- Identifiability rule: a Sim(t) entry passes only if a second reader, given the record and what happened next, could decide whether it came true. (classroom convention, not a manuscript value)
- Accurate: the outcome record shows that everything the Sim(t) said would happen did happen. Inaccurate: the outcome record shows that at least one part did not happen. Cannot be judged: the entry fails the identifiability rule, or there is no outcome record. (classroom convention, not a manuscript value)
- An entry is prospective only if its written-at time is earlier than its outcome-known time; an entry written at the same time or later is back-filled. Back-filled entries are listed separately and left out of every table and rate; they are never deleted. (classroom convention, not a manuscript value)
- Long-running: a run of 4 windows or more. Short-lived: a run of 3 windows or fewer. Only prospective, judged episodes (accurate or inaccurate) enter the four-box table. (classroom convention, not a manuscript value)
- Row rate = accurate in the row ÷ episodes in the row; give the fraction and the percent rounded to the nearest whole percent. (classroom convention, not a manuscript value)
- An argument outline has five parts: claim · reason from the source · evidence from the records · counter-result · bounded conclusion. A landing challenge is a challenge that, if correct, makes one named part of an argument wrong or weaker.

**Source sentences**
- Core 2.1 (E(t)): "the felt intensity attached to the current cycle"
- Core 2.1 (second table, Predictive simulation row): "When prior state and incoming information align, the expectation is maintained; when they diverge, revision becomes more likely."
- Core 2.3: "Affective intensity functions exclusively as a persistence condition. It does not contribute representational content to the integrated state and does not alter integration weighting."
- Core 2.5: "A persistence threshold determines whether a simulation remains active into the next cycle."
- Core 2.5: "Persistence of Sim(t) into the next cycle depends on E(t)"
- Core 4.6: adaptations are permitted at the level of "parameter values".
- Core 5.4: TFL is "a local mechanistic framework describing short-timescale recursive integration".
- Core 5.4: "Nor does it prescribe therapeutic methods, behavioral interventions, or clinical protocols."

Kittiwake Point is a small harbour. Bel Ferris drives the harbour crane; Tamsin Brodie mends nets in the net loft; Oskar Halloran keeps the ice house. Ned Varga is a fictional student who studies their records. Every record below is invented and is kept by the Brisart Research Archive.

## Section A — by minute 7 (item 1)

**1.** *The slate lift.* Bel's `Sim(t)`: *the pallet of roof slates will swing clear of the harbour wall.* E(1) = 9, fading rate 2. The record says window 3 was reinforced: E(3) = 9. In window 6 a different `Sim(t)` is active: *the second pallet will need re-slinging.*

(a) With θ = 5, give E(t) in each window while the simulation is active, and the run. *(2)*
(b) With θ = 5, name how the run ended and point to the record detail that decides it. *(2)*
(c) Now use θ = 7. Give the run and name how it ended. *(2)*
(d) The threshold went up from 5 to 7, but the run did not get shorter. Explain why not, and say whether raising the threshold could ever make a run longer. *(1)*
(e) Which numbers in this item are classroom conventions, and what does Core 2.5 give for the threshold? *(1)*

*(8 points)*

## Section B — by minute 17 (item 2)

**2.** *The Kittiwake Point cards.* Ten invented cards. Runs were found with θ = 5.

| Card | Character | `Sim(t)` | Written at | Outcome known at | Run | Outcome record says |
|---|---|---|---|---|---|---|
| KP1 | Bel | the slate lorry will be at the quay gate at 8:00 | 07:30 | 08:00 | 7 | it arrived at 8:40 |
| KP2 | Oskar | the morning ice order will be 30 blocks | 06:10 | 07:00 | 2 | 30 blocks ordered |
| KP3 | Tamsin | the torn trawl net will be mended by Wednesday and will use two spools of twine | Mon 09:00 | Wed 17:00 | 5 | mended on Wednesday afternoon; two spools used |
| KP4 | Bel | the second lift will clear the fish-market roof | 10:05 | 10:20 | 3 | cleared the roof by a metre |
| KP5 | Oskar | the cold-room door will stick on the first pull and will need the crowbar | 08:00 | 08:30 | 5 | it stuck on the first pull and opened on the second; no crowbar |
| KP6 | Tamsin | the twine order will come in green, not orange | 09:40 | 14:00 | 1 | it came in orange |
| KP7 | Bel | the harbour master will ask for the crane to stop at noon | 11:00 | 12:00 | 2 | no stop was asked for |
| KP8 | Oskar | the fish van will be more than ten minutes late | 13:00 | 13:30 | 3 | it was 25 minutes late |
| KP9 | Tamsin | the market buyer will choose the blue nets | 11:20 | 11:20 | 4 | she chose the blue nets |
| KP10 | Oskar | the afternoon at the ice house will be a bad one | 12:00 | 17:00 | 2 | the ice house closed at 17:00 |

(a) Two cards cannot go into the four-box table. Name them and give the rule that keeps each out. *(2)*
(b) Judge the other eight cards and sort them into a four-box table with the 4-window cut-off. *(2)*
(c) Give both row rates for your table. *(2)*
(d) Re-sort the same eight cards with a cut-off of 3 windows (long-running: 3 or more). Give both row rates. *(2)*
(e) Write one sentence about these cards that is true under both cut-offs, and name one result that is convention-dependent. *(2)*

*(10 points)*

## Section C — by minute 31 (items 3–4)

**3.** *Before the ice-house table.* Before Oskar's sixteen ice-house cards were sorted, the archive wrote this claim: *"In the ice-house set, long-running cards will be accurate no more often than short-lived cards."* Write a counter-result for this claim: a result a table could show that would count against it. When you have written it, raise your hand and the teacher will give you the item 4 slip. You keep this paper. *(2 points)*

**4.** *The ice-house case.* Use the item 4 slip. Do not change your answer to item 3.

(a) Is your counter-result from item 3 met? Say which numbers decide it. *(1)*
(b) Write an argument outline in five parts for the claim *how long a simulation persisted is not, by itself, evidence that it was accurate*, using the ice-house set as the evidence. For the counter-result part, use the one printed on the slip. *(9)*
(c) The slip shows card I17. Write two sentences: one claim the ice-house table supports, and what would settle whether I17 was accurate. *(2)*
(d) Name one comparison in the breakdown table that would tell the order-type explanation apart from "a long run itself helps", and say why this set cannot settle it. *(1)*

*(13 points)*

## Section D — by minute 45 (item 5, then check)

**5.** *Ned's outline.* Ned wrote this outline about Bel's eleven slipway cards.

> 1. *Claim.* How long a simulation persisted is not, by itself, evidence that it was accurate.
> 2. *Reason.* "Affective intensity functions exclusively as a persistence condition." (Core 2.3) So in TFL nothing but E(t) can ever change what happens to a simulation, and whether incoming input fits it never matters.
> 3. *Evidence.* Slipway cards, 11 cards, θ = 5 and a cut-off of 4 windows (both classroom conventions): long-running cards accurate 2 of 5 (40%), short-lived 4 of 6 (67%). All four boxes are used.
> 4. *Counter-result.* Written before the cards were sorted: every long-running card accurate and every short-lived card inaccurate. Not met: 3 long-running cards were inaccurate and 4 short-lived cards were accurate.
> 5. *Bounded conclusion.* In these 11 invented cards short-lived cards were accurate more often, so a short run is a sign that a simulation was right, and the harbour crew can use this to decide which of their own worries to trust.

Four challenges were sent to Ned:

- (i) Tamsin: *'Core 2.1's second table says "when they diverge, revision becomes more likely". So fit with incoming input does matter.'*
- (ii) Oskar: *'On card SL4 Bel's E(t) was 9 all the way through, but she told me she was "not sure at all". So your E(t) numbers must be wrong.'*
- (iii) The harbour master: *'Your counter-result was not met, so your claim is false.'*
- (iv) A visitor: *'A short run is no more evidence of being right than a long run is, and you have no business telling the crew what to do with their worries.'*

(a) For each challenge, say whether it lands or misses. If it lands, name the part it hits. Give a reason either way. *(8)*
(b) Rewrite each part that a landing challenge hits. Keep everything in that part that the challenge does not touch, and give a section for any source you use. *(7)*

*(15 points)*

---

## Item 4 slip

*Handed out by the teacher once item 3 is written. Printed on a separate sheet.*

**The ice-house set** (16 prospective, judged cards; θ = 5; cut-off 4 windows; both classroom conventions)

| | Accurate | Inaccurate | Row rate |
|---|---|---|---|
| Long-running | 7 | 2 | 7/9 = 78% |
| Short-lived | 2 | 5 | 2/7 = 29% |

| Broken down by order type | Standing weekly orders: accurate / cards | One-off orders: accurate / cards |
|---|---|---|
| Long-running | 6 / 6 | 1 / 3 |
| Short-lived | 1 / 1 | 1 / 6 |

*Selection note:* only cards whose outcome was known before the ice house closed that day were kept.

*The counter-result for the outline's claim* (stated by the class before any deck was opened): every long-running card accurate and every short-lived card inaccurate.

*Card I17* (not in the table): Oskar's new card, run 6 windows, so long-running. Its outcome page has not been read yet.
