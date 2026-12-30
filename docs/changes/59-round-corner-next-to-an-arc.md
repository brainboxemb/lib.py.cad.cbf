# A round corner next to an arc is refused when the corner follows a parameter

**Kind:** a known limit of CBF, in SolidCraft. You get an error, so no wrong shape.

**Decision:** not repaired, because no model needs it. Round the corner of the solid instead, see below.

## Smallest example

```python
from cbf import Outline, Parameter, Plane, Sketch

size = Parameter(40)
with Sketch(Plane.XY) as drawing:
    (
        Outline(0, 0)
        .line_to(size, 0)
        .arc_to(size, 20, through=(size + 4, 10), radius=3)
        .line_to(0, 20)
        .close()
    )

model = drawing.extrude(5)
```

## Expected and measured

| size | Expected | SolidCraft 0.77.0 | MitCAD 0.98.0 |
| --- | --- | --- | --- |
| 40 | 4273.64 | **refused** | 4273.64 |
| 25 | 2773.64 | **refused** | 2773.64 |

SolidCraft says: `sketch.fillet: the curves must share a corner point`. With `size = 40`, an ordinary number, SolidCraft
gives 4273.64 as well.

## Where it is, and why

`_outline` in `src/cbf/backends/solidcraft/sketches.py`. It gives every line and arc its own begin and end. When
both points are the same numbers, SolidCraft makes one point of them. It does not do that for points with a formula.
Two straight lines are brought together by the fillet itself, but a line and an arc are not.

## What CBPF does

It refuses every round corner next to an arc, also with ordinary numbers: `Corner radius currently requires two straight
segments.` So this is new in CBF, and no step back.

## What to do instead

Draw the corner sharp, and round it on the solid:

```python
with Sketch(Plane.XY) as drawing:
    (
        Outline(0, 0)
        .line_to(size, 0)
        .arc_to(size, 20, through=(size + 4, 10), name="arc")
        .line_to(0, 20, name="back")
        .close()
    )

part = drawing.extrude(5)
model = part.fillet(3, Edges.between(part.face("arc"), part.face("back")))
```

With sizes 40, 25 and 40 again this gives the expected volumes in both programs.

## When a model does need it

Let the next line or arc begin at the end of the one before (`outline1_2.end`), instead of at the same formula. I tried
that by hand: both sizes are then right, to and fro. It is only needed at a corner next to an arc, in a sketch with
parameters. Such a corner can still turn over, as in #58, so it must be measured to and fro.
