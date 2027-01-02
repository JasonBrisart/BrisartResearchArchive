# Lesson 16 Printout — Windows In Other Systems
**Grade 6** · Naming The System · **Quarter 2** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

Three system cards (all invented):

- **Weather station.** The Harbourtown weather station on the harbour wall records wind, rain and pressure once every 10 minutes *(station settings sheet)*.
- **Video game.** The Tide Runner video game draws 30 frames every second *(game settings menu)*.
- **Traffic light.** The Mill Road crossing light runs a full green–amber–red cycle every 90 seconds *(Harbourtown traffic office timing plan)*.

For each system, how do we know how long one cycle is?

______________________________________________________________________

## Key idea

- Many systems update in cycles. Usually someone **states** the cycle length, and you can look it up.
- TFL runs in "bounded cycles of updating" (Core 2.1), but neither edition gives a length. Our 200 ms is a **classroom convention**.
- Update rate and the duration of one event are different quantities in every system.
- **Do not borrow:** another system's stated number cannot fill the gap in the manuscripts.

Five questions for any system: **cycle length · stated by · update rate · one event · cycles in that event**

## Worked example

| Question | Weather station |
|---|---|
| Cycle length | 10 minutes |
| Stated by | the station's settings sheet (stated) |
| Update rate | 60 ÷ 10 = 6 logs per hour |
| One event | a storm lasting 2 hours |
| Cycles in that event | 120 minutes ÷ 10 = 12 logs |

**Not like this:** *The Tide Runner video game runs at 30 frames per second, so TFL windows must be 1/30 of a second.* This borrows the game's stated number. Nothing in the manuscripts connects the two.

## Practice (partly completed)

| Question | Video game |
|---|---|
| Cycle length | 1 frame = ______ s |
| Stated by | |
| Update rate | ______ frames per second |
| One event | a jump lasting 5 s |
| Cycles in that event | 5 × ______ = ______ frames |

A player says the jump lasted one frame because each frame is 1/30 s. Which Lesson 12 error is that? ______________________

## On your own

| Question | Mill Road traffic light | TFL |
|---|---|---|
| Cycle length | | |
| Stated by | | |
| Update rate | ______ cycles per hour | ______ windows per second (under the convention) |
| One event | the amber phase, about 3 s | Bram's Sim(t) ‘the ball will go to my left’, active windows 4–10 |
| Cycles in that event | | |

Complete: The weather station, game and traffic light all have cycle lengths that are ______________ by ______________. TFL's cycle length is ______________, so ______________________________________________.

## Exit ticket

1. A harbour buoy light flashes once every 5 seconds (stated by the harbour office). How many flashes in one minute? ______
2. Is that cycle length stated or a convention? ______ Is TFL's? ______
3. What is wrong with: *The buoy flashes every 5 s, so TFL windows are probably about that long.*

   ______________________________________________________________
