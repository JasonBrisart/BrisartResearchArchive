# Lesson 12 Printout — Update Rate Is Not Duration
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Bram, the final penalty. Windows 1 to 12. The shaded cells (■) show where his Sim(t) ‘the ball will go to my left’ is active.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) ‘ball to my left’ | | | | ■ | ■ | ■ | ■ | ■ | ■ | ■ | | |

(a) How often does this record update? ______________________________

(b) How long did Bram's expectation last? ___________________________

## Key idea

- **Update rate:** how many windows happen in one second under the stated convention.
- **Content duration:** how long one particular simulation stays active, counted in windows (or in seconds under a stated convention).
- Count windows **inclusively**: windows 4 to 10 = 10 − 4 + 1 = 7 windows.
- Seconds = windows × window length.
- Core 2.3 speaks of content that "remains active across temporal windows" — content can last across many windows.

**Film strip:** a cartoon runs at 30 frames per second. A ball rolls across the screen for 4 seconds, so it appears in 4 × 30 = 120 frames. Each frame lasts 1/30 s; the roll lasts 4 s.

## Worked example

Bram's strip, one window = 200 ms (classroom convention, not a manuscript value).

| Question | Working | Answer |
|---|---|---|
| Update rate | 1 ÷ 0.2 | 5 windows per second |
| Content duration in windows | 10 − 4 + 1 | 7 windows |
| Content duration in seconds at 200 ms | 7 × 0.2 | 1.4 s |
| At 250 ms (classroom convention, not a manuscript value) | 1 ÷ 0.25 and 7 × 0.25 | 4 per second; 1.75 s |

**Not like this:** *A window is 200 ms, so Bram's expectation lasted 200 ms.* The expectation was active across 7 windows. 200 ms is the length of one update, not of the expectation.

## Practice (partly completed)

Lena at the quiz bowl. Sim(t) ‘Saturn will be the answer’.

| Window | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Sim(t) ‘Saturn’ | | ■ | ■ | ■ | ■ | ■ | ■ | ■ | ■ | |

| Question | Working | Answer |
|---|---|---|
| Update rate at 200 ms | 1 ÷ 0.2 | |
| Content duration in windows | 9 − 2 + 1 | |
| Content duration in seconds at 200 ms | ___ × 0.2 | |
| Content duration in seconds at 250 ms | ___ × 0.25 | |

## On your own

Ines at the Corner Loaf. A strip of 45 windows. Her Sim(t) ‘the loaf will burn if left past 34 minutes’ is active from **window 15 to window 40**. Use 200 ms (classroom convention, not a manuscript value) unless told otherwise.

1. Update rate at 200 ms: ______________
2. Content duration in windows: ______________
3. Content duration in seconds: at 200 ms ______  at 250 ms ______
4. A classmate says: *The update rate tells us how long Ines kept expecting the loaf to burn.* Why is that wrong?

   ______________________________________________________________

5. Core 4.1 says more affective support is expected to keep a simulation active "across more successive windows". If Ines's E(t) had been higher, which of your answers might change, and which could not?

   ______________________________________________________________

## Exit ticket

1. A Sim(t) is active from window 6 to window 9. How many windows is that? ______
2. How many seconds is that at 200 ms (classroom convention, not a manuscript value)? ______
3. The ______________ is the same for every simulation in a record; the ______________ can differ.
