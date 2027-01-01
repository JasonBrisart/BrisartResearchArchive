# Lesson 29 — What A Trace Cannot Show
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes**

| | |
|---|---|
| **Question** | What may we conclude from a finished trace, and what not? |
| **By the end** | Students identify what is overclaimed in a statement about a finished trace (a convention treated as a measurement, a rendering treated as proof of the framework, a report treated as settling Sim(t), a correct outcome treated as proof of the mechanism) and rewrite it as a bounded conclusion that names what the trace shows and what it does not, citing Core 4.6, 5.1 or 5.2. |
| **Source** | Core 4.6 Scope of Empirical Specification; Core 5.1 Quantifying Simulation Strength; Core 5.2 Limits of Introspective Report |
| **Before** | [Lesson 28 — Checking The Notation](Lesson_28_Checking_The_Notation.md) |
| **After** | [Lesson 30 — Explaining To A Newcomer](Lesson_30_Explaining_To_A_Newcomer.md) |
| **Student material** | [Printout](Printouts/Lesson_29_Printout.md) · [Homework](Homework/Lesson_29_Homework.md) |
| **Materials** | Printout (Lin's finished table-tennis trace and what happened after; four overclaims; the claim ladder; Hugo's trace summary); three strips of card per pair for the claim ladder |
| **Timing** | Opening Problem 6 · Mini-Lesson 10 · Workshop 18 · Discussion 7 · Exit and Close 4 = 45 minutes |

## The idea

A neat, complete trace looks like data from a real measurement. It is not. Every trace this year was built by the class from an invented narration, cut into windows by a length we chose, using names the Core supplies. Students need to be able to say plainly what such a record can support.

**Definitions taught today.**
- An **overclaim** is a conclusion that says more than the evidence or the manuscripts support.
- A **bounded conclusion** is a conclusion that states what the evidence shows and what it does not show.

Four sources of overclaim, each matched to what the Core says:

| Overclaim type | Why it goes too far | What the Core says |
|---|---|---|
| A convention read as a measurement ("his mind updates five times a second") | 5 per second comes from the 200 ms classroom convention (classroom convention, not a manuscript value), not from the case or the manuscripts | Core 2.1 gives "discrete temporal windows that may be understood as bounded cycles of updating" and no length (Lessons 9–10) |
| A trace read as proof of TFL ("this proves TFL is true") | We wrote the trace using TFL's names; a record built to fit a framework cannot test it, and the case is invented | Core 4.6: any public rendering is "one illustrative expression of the framework rather than as the framework itself" |
| A report read as settling Sim(t) ("he said so, so that settles it") | What a character says afterwards is one kind of evidence; behaviour is another (Lesson 20) | Core 5.2: introspective report "cannot bear the full interpretive weight of the model on its own" |
| A correct outcome read as proof of the mechanism ("the serve came short, so her simulation worked as TFL says") | The identifiability rule (a classroom test for Core 3.4's "Simulation coding" requirement) lets us check that Sim(t) came true; coming true does not show how it was formed or that it persisted for TFL's reasons. A guess can come true. | Core 5.1: simulation strength is described "only through the persistence of identifiable content across windows and its influence on ambiguity-sensitive behavior", not through whether it came true |

The skill is not hedging. "This strongly suggests Lin's mind updates five times a second" is still an overclaim: the number comes from our choice, so no amount of "suggests" can make it evidence. A bounded conclusion removes the part the evidence cannot carry and says out loud what is missing.

**The misunderstanding this lesson prevents.** "A tidy trace proves TFL is true / proves how a mind works." The claim ladder routine removes, one rung at a time, each thing a trace cannot show.

## Opening Problem (6 minutes)

Board:

> A weather chart in the Harbourtown Gazette shows rain every hour from 2 pm to 6 pm. Dale, the weather writer, drew the chart from what he *expected*, before the day happened. Someone says: "The chart proves it rained for four hours."
> What is wrong with that sentence? Rewrite it so it is true.

Likely answers:
- "The chart is a forecast, not a record." Good. Rewrite: "Dale's chart shows he expected rain from 2 pm to 6 pm; it does not show whether it rained."
- "It's fine if it did rain." Push: even if it rained, the chart is not what shows that. The evidence would be a rain gauge, not the forecast.
- "You can't prove anything." Too far the other way: the chart *does* show what Dale expected. A bounded conclusion keeps what is shown.

Link: "Our traces are drawings too. Today we work out exactly what a drawing like this can show."

## Mini-Lesson (10 minutes)

Script: "Here is a finished trace of a new case and what happened next. Four people have made claims about it. For each, find the part that goes too far, then rebuild the claim so it says what the trace shows and what it does not."

The finished case (on the printout): Lin plays for the Harbourtown table-tennis club and is receiving serve at 10–10 in the deciding game. 200 ms windows (classroom convention, not a manuscript value); E(t) low / medium / high (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 (0.0–0.2 s) | server tosses the ball, her bat held low and angled | in the last three points this server served short to her backhand | the serve will land short on my backhand side | ball tossed, bat low and angled, three short serves to my backhand, short on my backhand coming: step in | high |
| 2 (0.2–0.4 s) | server's bat starts to swing; its angle hidden by her body | not given | the serve will land short on my backhand side | swing starting, angle hidden, short on my backhand coming: weight forward | high |
| 3 (0.4–0.6 s) | her bat brushes under the ball | not given | the serve will land short on my backhand side | brushed under the ball, short on my backhand coming: bat to the backhand side | high |
| 4 (0.6–0.8 s) | ball leaves the bat, low over the net | not given | the serve will land short on my backhand side | low over the net, short on my backhand coming: knees bent | high |
| 5 (0.8–1.0 s) | ball dips toward her backhand side | not given | the serve will land short on my backhand side | dipping to my backhand, landing short there: reaching in | high |
| 6 (1.0–1.2 s) | ball about to bounce near the net on her backhand side | not given | the serve will land short on my backhand side | bouncing near the net on my backhand, short serve landing: wrist cocked to flick | high |

What happened next: the serve landed short on Lin's backhand side, and she flicked it back past the server for the point. Afterwards she told the Harbourtown Gazette: "I knew it was coming short the whole time."

The four overclaims:
1. "This proves Lin's mind updates five times a second."
2. "This proves TFL is true."
3. "Lin said she expected a short serve, so that settles her Sim(t)."
4. "The serve came short, so her simulation worked as TFL says."

### Worked example

Overclaim 1, using the claim ladder (each rung removes one thing the trace cannot show):

- **Rung 0 (the claim):** This proves Lin's mind updates five times a second.
- **Rung 1 (remove the convention-as-measurement):** "Five times a second" came from our 200 ms classroom convention: 1 ÷ 0.2 = 5 windows per second. The Core gives no window length. → "Under our 200 ms convention, the trace has five windows per second."
- **Rung 2 (remove the real mind):** Lin is an invented character and the trace is our record of a story. → "In our record of this invented case…"
- **Rung 3 (say what is shown and what is not):** **Bounded conclusion:** "Under our 200 ms classroom convention, this trace of an invented case has six windows, five per second, with the 'short on my backhand' simulation active in all six (1.2 s). It does not show how often any real mind updates, because the window length is our choice; Core 2.1 describes bounded cycles but gives no length."

### Non-example

Rory's revision of overclaim 1: "This strongly suggests that Lin's mind probably updates about five times a second."

Why it is still an overclaim: the hedging words ("strongly suggests", "probably", "about") leave the false part in place. The number five was put in by us when we chose 200 ms; had we chosen 250 ms the same trace would say four. No evidence about Lin, real or invented, produced the number. A bounded conclusion has to remove the claim, not soften it.

## Workshop (18 minutes)

### Guided practice

Overclaims 2 and 3, in pairs, with this frame on the printout:

> "The trace shows ______. It does not show ______, because ______ (Core section)."

Teacher answers:

- **Overclaim 2.** *Model:* The trace shows that the Core's names can be used to record this invented point, with the 'short on my backhand' simulation active for six windows under our convention. It does not show that TFL is true, because we built the trace with TFL's names to fit an invented story; Core 4.6 says a rendering is "one illustrative expression of the framework rather than as the framework itself". Watch for students who write "it shows TFL is partly true": the record is consistent with TFL because it was made with TFL.
- **Overclaim 3.** *Model:* Lin's report that she expected a short serve fits the trace, and so does what she did (stepping in, weight forward, wrist cocked to flick). The report alone does not settle Sim(t), because Core 5.2 says introspective report "cannot bear the full interpretive weight of the model on its own"; here report and behaviour agree, which is stronger than either alone, but it is still one invented case. Strong answers notice that "the whole time" claims more than six windows, and that a report given afterwards may tidy up what happened.

### Independent application

Two overclaims, alone.

**(a) Overclaim 4:** "The serve came short, so her simulation worked as TFL says."
Expected bounded conclusion: "Lin's Sim(t) 'the serve will land short on my backhand side' came true: the serve landed short on her backhand, and because the entry passes the identifiability rule we can check that. The trace does not show that it came true *because* of the loop TFL describes: the server had served short three times running, a guess could also have come true, and Core 5.1 describes simulation strength through persistence of identifiable content and its influence on ambiguity-sensitive behaviour, not through whether it came true." Minimum for full credit in feedback: says what is shown (it came true / it can be checked), says what is not (that TFL's mechanism caused it), gives a reason and a section.

**(b) A new overclaim, about a different trace.** Hugo races pigeons from a loft on the Harbourtown sea front. Summary on the printout: in a trace of Hugo waiting at the loft, Sim(t) "the blue hen will be the first bird home" is active in windows 3–8 = 6 windows = 1.2 s at 200 ms (classroom convention).
"Hugo's blue-hen simulation lasted 1.2 s, so pigeon racers hold a guess in mind for about a second."
Expected: "In our trace of this invented case, under the 200 ms classroom convention, the 'blue hen' run is six windows, 1.2 s. It does not show anything about pigeon racers in general: one invented case cannot stand for others, and the 1.2 s depends on the convention (6 windows at 250 ms would be 1.5 s)." Two errors to find: one case → all pigeon racers; convention → measured seconds.

## Discussion (7 minutes)

1. "If a bounded conclusion always says what the trace does *not* show, is a trace useless?"
   *Expected reasoning:* No. A trace makes precise what the account says, window by window, lets us count runs under a stated convention, and lets us check notation and compare pairs fairly. It is a tool for reasoning about a described case.
   *Common wrong answer:* "Yes, it's all made up."
   *Response:* The Opening Problem chart still showed what Dale expected; showing that precisely is useful, even though it shows nothing about a real mind.
2. "Lin's report and her behaviour agree. Does that make the Core 5.2 point irrelevant here?"
   *Expected reasoning:* Agreement makes the reading of Sim(t) better supported but not settled; Core 5.2 says report cannot carry the model's full weight *on its own*, and here it is not on its own. A strong answer also notes that "the whole time" claims more than the six windows recorded.
   *Common wrong answer:* "Yes: when she says it and does it, that proves what she expected."
   *Response:* Ask for the word that turns "better supported" into "proves", and where the trace earns it. Then point to "the whole time": the record has six windows, so the report claims more than the trace holds.
3. "Which overclaim would change if we had used 250 ms windows, and which would not change at all?"
   *Expected reasoning:* Overclaim 1 changes its number (four a second), which exposes that the number came from us. Overclaims 2–4 do not depend on the convention; they fail for other reasons (rendering, report, outcome).
   *Common wrong answer:* "None of them change: the trace is the same trace."
   *Response:* Recompute overclaim 1 on the board at 250 ms (four windows a second, not five). A claim whose number moves when we change our convention was a claim about our convention, not about the case.

## Exit and Close (4 minutes)

**Exit ticket**
1. Define *bounded conclusion*.
2. "Lin's trace proves her memory of the last three serves made her win the point." Name the overclaim type and write the first rung of the ladder.
3. Which Core section would you cite against "The Gazette interview settles what Lin expected"?

**Answers**
1. A conclusion that states what the evidence shows and what it does not show.
2. A correct outcome read as proof of the mechanism (and of a cause). First rung, e.g.: "The trace records Lin's memory of three short serves in window 1 and a 'short on my backhand' simulation in every window; it does not show that the memory caused her to win the point."
3. Core 5.2 (introspective report "cannot bear the full interpretive weight of the model on its own").

Close: "You can now say what a trace shows and stop there. Next lesson you will use everything from this year to correct someone else's explanation of the system and write your own." Remind students that the Q4 project's last part asks for exactly this kind of rewrite.

## Support and extension

- **Support.** Give the claim ladder as three physical card strips: "Remove the convention", "Remove the real person / real mind", "Say what is shown and what is not". Students lay a strip over the claim and rewrite only that part each time. Offer a word bank: "under our classroom convention", "in this invented case", "the trace records", "it does not show".
- **Extension.** Core 4.6 says "Adaptations are permitted at the level of task materials, feature mappings, retrieval functions, parameter values, coding labels". Students decide which of today's overclaims would be fixed by an adaptation the Core permits (changing the window length is a "parameter values" change, which shows overclaim 1's number could be anything) and which no adaptation can fix (overclaim 2: no rendering becomes "the framework itself").

## Homework notes

The homework gives a trace of Mags, a crane driver at Harbourtown docks lowering a container (Sim(t) "the container will land square on the trailer" in windows 9–18 = 10 windows), and two overclaims.

1. *(2 points)* "This proves Mags's expectation lasted exactly 2 seconds." Bounded rewrite: 10 windows = 2.0 s *under the 200 ms classroom convention* (1 point for keeping what is shown with the label); "it does not show how long anything lasted for a real person, and at 250 ms the same run would be 2.5 s" or "the Core gives no window length" (1 point).
2. *(2 points)* "The container did land square on the trailer, so this proves TFL is right." Bounded rewrite: the Sim(t) came true and can be checked (1 point); the trace does not prove TFL, citing Core 4.6 (rendering is one illustrative expression) or the fact that a guess could also come true (1 point).
3. *(1 point)* Naming each overclaim's type: (1) a convention read as a measurement; (2) a correct outcome or a rendering read as proof. Accept either type for claim 2 if the reason matches.
