# Lesson 1 Printout — Five Variables and a Prior

**Grade 9** · The Formal System · **Quarter 1** · **50 minutes**

Name: ______________________  Date: ______________

## Opening problem

Pier 3, Harbour Town, 8:04 on a foggy morning. Tamsin (an invented traveller) is waiting for the 8:05 ferry. Through the fog comes a faint horn. Last week the 8:05 left exactly on time. She is expecting the ferry to pull out within a minute.

List every separate *kind of thing* in this scene that might matter to Tamsin's current state. Aim for at least four.

1. ____________________________________________
2. ____________________________________________
3. ____________________________________________
4. ____________________________________________
5. ____________________________________________

## Key idea

TFL runs in cycles. In each cycle the Core names five **declared variables**, plus one constraint that works across cycles (Core 2.1).

| Symbol | Plain meaning | Role (Core 2.1 table) |
|---|---|---|
| `Input(t)` | what is available from the environment in this cycle | Integration input |
| `Minfo(t)` | memory brought forward in this cycle | Integration input |
| `Sim(t)` | the expectation the system generates about what happens next | Integration input |
| `E(t)` | the intensity attached to this cycle | Persistence control only — not an integration input |
| `F(t)` | the combined current state: the outcome of the cycle | Output of integration |
| — (no symbol) | **belief prior**: a settled constraint on which memories and expectations come forward when input is unclear | Cross-cycle constraint, not a momentary variable |

- **declared variable**: one of the five quantities the Core names for every cycle: `Input(t)`, `Minfo(t)`, `Sim(t)`, `E(t)`, `F(t)` (Core 2.1).
- **belief prior**: a stabilized, affectively reinforced constraint on retrieval and simulation under ambiguity that operates across cycles; it is not a momentary variable (Core 2.1, 2.4).
- **integration input**: a declared variable that is an argument of integration: `Input(t)`, `Minfo(t)` or `Sim(t)` (Core 2.1 table).

The Core says the model is "fully defined by this declared variable set together with a belief-based prior constraint" (Core 2.1).

## Worked example

| Description (Tamsin, 8:04) | Test question | Variable or prior | Role |
|---|---|---|---|
| a faint horn through fog | Available from the environment now? | `Input(t)` | Integration input |
| last week the 8:05 left on time | Stored context brought forward this cycle? | `Minfo(t)` | Integration input |
| expecting the ferry to pull out within a minute | An expectation the system generates? | `Sim(t)` | Integration input |
| how intense the moment registers | The intensity attached to this cycle? | `E(t)` | Persistence control only — not an integration input |
| the combined current state | The outcome of the cycle? | `F(t)` | Output of integration |
| a long-held expectation that Harbour Town ferries are always punctual | Produced in this one cycle? No: settled over many cycles. | belief prior | Cross-cycle constraint, not a momentary variable |

**Not a declared variable:** the card *Tamsin's mood today — a sixth variable*. The Core's list is complete, and `E(t)` is the intensity of one cycle, not a description of someone's mood.

## Practice — card set A (with a partner)

Pier 3, 8:06; the fog has thinned slightly. Place each card on the role board. Use the starter: "This is ___ because it is (taken in now / brought forward from memory / generated as an expectation / the intensity of this cycle / the outcome of this cycle / a settled constraint across cycles)."

| Card | Text |
|---|---|
| A1 | the dark outline of a hull just visible beside the pier |
| A2 | the timetable on the pier board, read yesterday, saying 8:05 |
| A3 | anticipating that the gangway is about to be raised |
| A4 | how strongly this cycle registers |
| A5 | the cycle's combined current state, carried into the next cycle |
| A6 | a settled expectation, built over many trips, that Pier 3 sailings keep to the timetable even in fog |
| A7 | "a sixth number: Tamsin's belief this cycle" |

**Role board**

| Integration input (3 slots) | Persistence control only — not an integration input | Output of integration | Cross-cycle constraint, not a momentary variable | Does not belong |
|---|---|---|---|---|
| 1. | | | | |
| 2. | | | | |
| 3. | | | | |

Which two cards in set A are easiest to mix up? What test question tells them apart? ______________________________

## On your own — card set B

Rook Lane tram stop, Harbour Town, early evening in heavy rain. Halvard (an invented commuter) waits for the number 4 tram. Write the symbol (or "belief prior") and the role for each card.

| Card | Text | Variable or prior | Role |
|---|---|---|---|
| B1 | a rumble from the far end of the street that could be the tram or a delivery lorry | | |
| B2 | the timetable card Halvard read at this stop yesterday, giving the number 4 at twenty past | | |
| B3 | expecting the tram's headlight to appear round the corner next | | |
| B4 | the intensity attached to this cycle | | |
| B5 | the unified outcome of the cycle | | |
| B6 | a long-settled expectation that the number 4 never runs early | | |

Finish the sentence: "B6 is not a sixth per-cycle variable because ________________________________________________."

## Exit ticket

1. Write the five declared variables as symbols. ______________________________
2. Which one has the role "Persistence control only — not an integration input"? ________
3. Card: "a settled expectation that the quay café always opens late". Declared variable, belief prior, or neither? One reason. ______________________________________________
