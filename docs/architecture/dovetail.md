---
id: ARCH-DOVETAIL-01
title: One slide makes the rail and the groove
status: accepted
proven_by:
  - DOVETAIL-01
  - DOVETAIL-02
  - DOVETAIL-03
  - DOVETAIL-04
  - DOVETAIL-05
  - DOVETAIL-06
  - DOVETAIL-07
---

# One slide makes the rail and the groove

**Problem.** A part that slides on another one needs two outlines that fit. When you draw both, you calculate the room at
every corner, and a change in one is easily forgotten in the other. Turning the slide around, with the rail on the other
part, is then a new drawing.

**Choice.** `Dovetail` holds the sizes that both share, and is no solid itself. `rail` and `groove` make the solids.

```python
slide = Dovetail(width=12, height=2, clearance=0.2, lip=0.8, radius=0.2)
coupler = plate + slide.rail(16)
clamp = block - slide.groove(16)
```

- **The rail has the sizes that you give, and the groove is larger.** The clearance is square to every wall, so also on the
  sloping side.
- **A corner keeps its room too.** Around a corner that stands out the groove has a larger radius, and at the neck a
  smaller one than the rail. At the foot both have the same radius, because the two faces touch there.
- **`lead` and `entry` belong to one of the two**, so they are given to `rail` and `groove`.
- **The clearance does not know the printer.** `rail` and `groove` take a [compensation](compensation.md) for that, each its own.
- **They are shapes like any other**, made of a sketch with an extrude or a loft. The backends know nothing of a
  dovetail.
- **A size that is 0 has no line in the drawing.** A parameter that is 0 at the start could not add it later, so
  that is refused.

**Considered.**

- A `male` and a `female` shape with all sizes, as in BOSL2. Then the two can differ.
- Half of the clearance on each part. The rail then does not have the size that you wrote.
- A chamfer on the end afterwards instead of `lead`. MitCAD refuses it on a round rail, and both programs in a round
  groove.
