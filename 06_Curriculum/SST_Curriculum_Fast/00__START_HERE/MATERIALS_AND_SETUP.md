# Materials and Setup

*Simulation Synchronization Theory (SST) · Framework author: Jason Brisart · Brisart Research Archive · Curriculum edition 1.11*

## Band A (K-2)
- Two hand puppets; shoebox with lid; small objects
- Large cards: GUESS, SHOWN, ?
- Picture cards; simple hats or badges; drawing paper

## Band B (3-5)
- Prediction cards (index cards with a fold line)
- Printed story strips (in each lesson)
- Three bins: MATCH / MISMATCH / NOT ENOUGH
- Sticky notes in two colours

## Band C (6-8)
- Case packets (fictional characters)
- Number lines −4 to +4
- Four-box and revision-log templates

## Band D (9-12)
- Spreadsheet software or graphing calculators
- Model reference card
- Invented data tables

## Setup

Post the band's vocabulary list. Post the norm: *A wrong guess is not a bad thing* (A-B) / *We grade reasoning, not agreement* (C-D). Prep time is about five minutes per session for A-B and ten for C-D.

## Printable Templates

### Band A - Three Cards

```
+-----------+   +-----------+   +-----------+
|   GUESS   |   |   SHOWN   |   |     ?     |
|  (think)  |   |   (see)   |   | (not told)|
+-----------+   +-----------+   +-----------+
```

### Band B - Prediction Card

```
+-----------------------------------------+
| PREDICTION (write before the ending):   |
|                                         |
|- - - - - - - - fold - - - - - - - - - - |
| RESPONSE (write after):                 |
| Match / Mismatch / Not enough           |
+-----------------------------------------+
```

### Band C - Four Box

```
                 FAVOURABLE    UNFAVOURABLE
MATCHED        |             |              |
MISMATCHED     |             |              |
```

### Band C - Revision Log

```
Entry | Date | Expectation | Feedback that prompted it | Status
```

### Band D - Model Reference Card

```
F̂_t     = f(S_t)
ε_t     = F_t − F̂_t
S_(t+1) = S_t + α · ε_t
α: "learning rate (affective sensitivity or emotional weighting factor)"
Stability: ε_t → 0 as t → ∞   (finite window must be declared)
Selection: argmin_i ‖F_t − f(S_t^(i))‖
Compression: C(S_(t−n), …, S_t) → S*   (unspecified)
```
