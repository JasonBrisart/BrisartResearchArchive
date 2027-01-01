# Lesson 26 Homework — Finding Persistence In A Trace
**Grade 6** · Naming The System · **Quarter 4** · **20 minutes** · **5 points**

Name: ______________________  Date: ______________

Otto is a safety spotter at the Harbourtown kite festival. He watches the red kite over the sea wall in a gusty wind. The trace below uses 200 ms windows (classroom convention, not a manuscript value) and the E(t) scale low / medium / high (classroom convention, not a manuscript value). Belief prior: not given.

| Window | Input(t) | Minfo(t) | Sim(t) | F(t) | E(t) (persistence only) |
|---|---|---|---|---|---|
| 1 | red kite climbing over the sea wall | not given | not given | red kite climbing over the wall: watching | low |
| 2 | kite wobbles in a gust | not given | not given | kite wobbling in the gust: watching closely | medium |
| 3 | kite tips nose-down toward the water | earlier today a kite tipped like this and dived into the sea | the red kite will dive into the sea | nose-down over the water, one dived like this earlier, red kite diving into the sea: whistle up | medium |
| 4 | kite drops about 2 m | not given | the red kite will dive into the sea | dropping 2 m, red kite diving into the sea: whistle at his lips | medium |
| 5 | the flyer pulls hard on the lines | not given | the red kite will dive into the sea | lines pulled hard, still diving into the sea: holding the whistle | high |
| 6 | kite keeps falling | not given | it's going to end up in the water | still falling, ending up in the water: holding | high |
| 7 | kite about 10 m above the waves | not given | the red kite will dive into the sea | 10 m above the waves, diving into the sea: step to the rail | high |
| 8 | a gust lifts the kite's nose | not given | the red kite will dive into the sea | nose lifting in the gust, still diving into the sea: at the rail | high |
| 9 | kite swings back over the wall toward the beach | last year a sea gust pushed two kites onto the dunes | the red kite will land on the sand dunes | swinging back over the wall, gusts pushed kites to the dunes last year, landing on the dunes: turn toward the dunes | high |
| 10 | kite sinks low over the dunes | not given | the red kite will land on the sand dunes | low over the dunes, landing on the dunes: walk toward the dunes | high |

## Task 1 — Find the runs (2 points)

Mark each persistence run: its Sim(t) content and its first and last window. Say whether window 6 belongs to a run, and why. E(t) changes at window 5: does that start a new run?

## Task 2 — How long? (2 points)

Give the length of each run in windows and in seconds under the 200 ms convention. Label the convention once.

## Task 3 — Change the convention (1 point)

Under a 250 ms convention (classroom convention, not a manuscript value), how long is the first run in seconds? Does its number of windows change?
