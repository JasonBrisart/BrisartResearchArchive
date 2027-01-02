# Quarter 4 Test — Reading and Writing Traces
**Grade 6** · Naming The System · **Quarter 4** · **45 minutes** · **46 points**

Name: ______________________  Date: ______________

Answer all seven items. In every trace, windows are 200 ms and E(t) is written low / medium / high; both are classroom conventions, not manuscript values, and you should label them when you use them. Short phrases are enough in trace cells and short answers.

**1.** Quinn fields in the Harbourtown rounders final and tracks a ball hit high toward him. Belief prior: a ball hit straight up always drops shorter than it looks. Here is the Sim(t) column of a finished trace. (a) Mark each persistence run with its first and last window. (b) Say whether window 3 belongs to the first run, and give the test you used. (c) Give each run's length in windows and in seconds. *(6 points)*

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---|---|---|---|---|---|---|
| Sim(t) | the ball will come down in front of me | the ball will come down in front of me | it's dropping short, in front of me | the ball will come down in front of me | the ball will carry over my head | the ball will carry over my head | the ball will carry over my head |
| E(t) (persistence only) | medium | high | high | high | high | high | high |

**2.** Build a three-window five-column trace from this narration, with the belief-prior line above the table. *(10 points)*

> Wilf sells flowers at the Harbourtown Saturday market. Wilf has long held that a black cloud over the lighthouse always brings rain within minutes. **Window 1:** a dark cloud slides over the lighthouse; it is hard to tell whether it is a rain cloud or only shadow. He expects rain to fall on his stall within minutes. He feels a little uneasy. He reaches for the plastic sheet. **Window 2:** the first fat drop lands on the awning. Wilf remembers that last Saturday the rain blew in under the awning onto the tulips. He still expects rain to fall on his stall within minutes. His unease rises to a moderate level. He unfolds the sheet. **Window 3:** the drops thicken and a gust comes in from the sea. He now expects the rain to blow in under the awning onto the tulips. He is at his most uneasy. He drapes the sheet over the tulips.

Belief prior: ______________________________________________

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |

**3.** An author writes two versions of the same four windows of Elsa, the night watch at the Harbourtown boatyard. In both versions a creak somewhere in the dark yard is exactly as faint and unclear in every window, Elsa's memory is the same (the shed door blew open in last week's gale), and her Sim(t) in window 1 is "the loose shed door will bang open before this gust dies down". In version 2 the author raises E(t) from low to high and changes nothing else. *(6 points)*

(a) What does Core 4.1's Persistence prediction expect to be different in version 2?
(b) What must not be different in Elsa's Sim(t) because of the higher E(t)? Give the Core section.
(c) Why does it matter that the creak is "exactly as faint and unclear" in both versions?
(d) Could F(t) be different in version 2? Explain how, without saying E(t) goes into F(t).

**4.** A fictional classmate's trace of Edie, a shepherd on the Harbourtown cliff path, has three notation faults. Name each fault, say which Core definition it breaks, and write the repair from the narration. *(6 points)*

> Edie has always held that sheep near a cliff edge bolt the wrong way. **Window 1:** a ewe grazes a metre from the cliff edge. Edie remembers that last spring a ewe bolted toward the edge here when the dog came close. She expects the ewe to bolt toward the edge. She feels moderately afraid. She calls the dog back. **Window 2:** the ewe lifts its head and stares at the dog; it could be about to run or about to go on grazing. She still expects the ewe to bolt toward the edge. Her fear stays moderate. She crouches low. **Window 3:** the dog lies down. She remembers again that last spring's ewe bolted toward the edge here. She still expects the ewe to bolt toward the edge. Her fear stays moderate. She stays crouched and very still.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) | Belief |
|---|---|---|---|---|---|---|
| 1 | ewe grazing a metre from the cliff edge | last spring a ewe bolted toward the edge here when the dog came close | the ewe will bolt toward the edge | ewe a metre from the edge, one bolted here last spring, bolt toward the edge coming: call the dog back | medium | sheep near a cliff edge bolt the wrong way |
| 2 | ewe lifts its head and stares at the dog | not given | the ewe will bolt toward the edge | ewe staring at the dog + bolt coming + fear: crouch low | medium | the ewe will bolt |
| 3 | dog lies down | the ewe will go over the edge | the ewe will bolt toward the edge | dog down, one bolted here last spring, bolt toward the edge still expected: stay crouched, still | medium | Edie is a good shepherd |

**5.** A finished trace of Dilys, diving from the high board at the Harbourtown lido, has Sim(t) "I will enter the water feet first" in windows 2 to 7, and different content in windows 1 and 8. Someone writes: "This trace proves Dilys's simulation lasted exactly 1.2 seconds." Rewrite this as a bounded conclusion. *(6 points)*

**6.** Here are four statements about a finished trace of Mina, who walks the tightrope at the Harbourtown summer circus (Sim(t) "the rope will stop swaying before my next step" in windows 2–5; a new Sim(t) in windows 6–7; E(t) medium in windows 2–5 and high in windows 6–7). Choose the **two** that the trace cannot support, and for each give the reason with Core 5.2 or Core 4.6. *(4 points)*

(A) In this trace, the "stop swaying" simulation is active in windows 2–5.
(B) Mina said afterwards she was waiting for the rope to settle the whole time, so that settles what her Sim(t) was.
(C) In this trace, E(t) is high in windows 6 and 7.
(D) This trace shows how TFL itself works in every circus performer.

**7.** Sami (fictional, new to the class) wrote three sentences. *(8 points)*

> (i) "E(t) decides what the simulation says." (ii) "F(t) is carried forward as the prior for the next window." (iii) "A persistence run is how many windows in a row E(t) stays high."

(a) Two sentences are wrong. Name them, and correct each with a Core section.
(b) Odile, the ferry ticket clerk, sees a long queue at 9:10 and expects the 9:15 ferry to leave late; she is very anxious. Rewrite Sami's sentence (i), corrected, so that it is about Odile.
