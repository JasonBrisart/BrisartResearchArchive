# Lesson 3 Printout — Sim And F

**Grade 6** · Naming The System · **Quarter 1** · **45 minutes**

Name: ______________________  Date: ______________

## Opening problem

> *Wren is cycling down Mill Road toward the crossing. The light has just turned amber and the stop line is about 25 m ahead. She remembers that this amber lasts about 3 seconds. She expects the light to be red before she reaches the line. It all comes together: amber, about 3 seconds of it, line close, red coming — she is braking now.*

1. Which sentence is about something that has not happened yet? ______________________________
2. Which sentence says where Wren is right now, all things considered? ______________________________

## Key idea

- **Sim(t)** — the expectation, formed in the current window, of what may happen next.
- **F(t)** — the integrated current state: the single combined outcome of the current window.

**F(t) = Integration[Input(t), Minfo(t), Sim(t)]** — read it as: *F is made from Input, Minfo and Sim together.* It is not a sum.

Two tests:

- **Sim test:** Could this turn out true or false when the next moment arrives?
- **F test:** Does this bring together what is coming in, what is remembered and what is expected into one current state?

## Worked example

| Entry | Name | Test |
|---|---|---|
| light just turned amber; stop line about 25 m ahead | Input(t) | seen now |
| this amber lasts about 3 seconds | Minfo(t) | remembered |
| the light will be red before I reach the line | Sim(t) | when she reaches the line, the light is red or not |
| amber, about 3 s of it, line close, red coming — braking now | F(t) | input + memory + expectation + the state she is in, all as one |

Not an example: "F(t): the light will turn red." That is the expectation again. It has lost the amber light, the line, the 3-second amber she remembers and the state Wren is in.

## Practice

Ines at the Corner Loaf. Name each entry and say which test decides it.

| Entry | Name | Test |
|---|---|---|
| (a) the loaves will be ready in about two minutes | | |
| (b) 31 minutes, crust golden, card says 32–34, ready in two — stay at the oven, mitts on | | |
| (c) the crust is golden-brown | | |
| (d) last Tuesday's batch burned at 35 minutes | | |

**Now the timer reads 36 minutes. Everything else is the same.**

New Sim(t): "The ______________ will ______________________________."

New F(t): "[what is coming in] ______________, [what is remembered] ______________, [what is expected] ______________ — [state now] ______________."

## On your own

Bram's final kick.

- Input(t): *the striker's hips open to the left as she runs in*
- Minfo(t): *she shot left in both earlier penalties*

Sim(t): ______________________________________________________________

F(t): ______________________________________________________________

Why is your F(t) not just another expectation?

______________________________________________________________________

## Exit ticket

Kofi, ball boy. (a) *the ball is spinning toward the net post* (b) *the last ball that hit this post stopped dead against it* (c) *the ball will stop against the post* (d) *ball spinning to the post, the last one stopped dead there, it will stop there too — walk, don't run*

1. Sim(t) is ______
2. F(t) is ______
3. One reason (d) is not just an expectation: ______________________________________________
