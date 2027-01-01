# Lesson 16 Homework — What a Trace Can Show
**Grade 9** · The Formal System · **Quarter 2** · **25 minutes** · **5 points**

Name: ______________________  Date: ______________

**Invented case.** Yara is at the Harbour Town cable-car station, expecting the car to arrive. Scale: 0 = "the car is certainly not arriving now", 10 = "the car is certainly arriving now". Weights (0.3, 0.5, 0.2), threshold 5, `Sim(1)` = 7. All are classroom conventions, not manuscript values. The trace below is correct.

| Cycle | Input | Minfo | Sim | Contributions | F(t) | E(t) | Sim(t+1) |
|---|---|---|---|---|---|---|---|
| 1 | 3 | 8 | 7 | 0.9 + 4.0 + 1.4 | 6.3 | 8 | 7 |
| 2 | 2 | 8 | 7 | 0.6 + 4.0 + 1.4 | 6.0 | 6 | 7 |
| 3 | 2 | 6 | 7 | 0.6 + 3.0 + 1.4 | 5.0 | 3 | 5 |
| 4 | 1 | 6 | 5 | 0.3 + 3.0 + 1.0 | 4.3 | 2 | — |

## Task 1 (2 points)

Classify each statement as **overclaim**, **too weak** or **bounded**, with a one-line reason.

- (a) *Yara gave up expecting the cable car.*
- (b) *Nothing follows from a made-up trace.*
- (c) *In this run (weights 0.3, 0.5, 0.2; threshold 5; release with rounding; classroom conventions) on an invented record, F fell from 6.3 to 4.3; the run does not show what any person expects.*

_______________________________________________________________

_______________________________________________________________

_______________________________________________________________

## Task 2 (2 points)

From cycle 1 to cycle 4, by how much did each contribution change? Which contribution fell most?

_______________________________________________________________

_______________________________________________________________

## Task 3 (1 point)

Write your own bounded conclusion about this run, including the main cause of the fall inside the model.

_______________________________________________________________

_______________________________________________________________
