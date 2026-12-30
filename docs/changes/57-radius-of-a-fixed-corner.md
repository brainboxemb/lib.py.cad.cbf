# A round corner gets a wrong shape when its radius changes

**Kind:** a mistake in CBF, in SolidCraft. The shape is wrong without a message, so this is the most serious one.

## Smallest example

```python
from cbf import Parameter, Plane, Rectangle, Sketch

r = Parameter(10)
with Sketch(Plane.XY) as drawing:
    Rectangle(80, 40, radius=r)

model = drawing.extrude(10)
```

Build it, and change `r` in the CAD program.

## Expected and measured

By hand, the volume is `(80*40 - (4 - pi)*r**2) * 10`.

| r | Expected | SolidCraft 0.77.0 | MitCAD 0.98.0 |
| --- | --- | --- | --- |
| 10, as built | 31141.59 | 31141.59 | 31141.59 |
| 5 | 31785.40 | **27115.83** | 31785.40 |
| 15 | 30068.58 | **31930.83** | 30068.58 |

With 15 the plate is also 90.6 mm long instead of 80. When you build the file again with the new number, it is
right. The mistake is there after a change of the parameter, and after a choice of another configuration.

It happens at a corner whose place follows nothing, when its radius does follow a parameter. With
`Rectangle(size, size / 2, radius=size / 8)` the corners follow too, and then it is right.

## Where it is, and why

`_hold` in `src/cbf/backends/solidcraft/sketches.py`, which came with parameters in #49.

A point that follows nothing must stay in its place, so CBF fixes the end of every line. It does that after
`sketch.fillet`. But a fillet makes the line shorter: its end is then the point where the arc begins, and no
longer the corner. That point has to move when the radius changes, and CBF has nailed it down.

## What CBPF does

It fixes the points before it makes the round corners (`SketchFixPointsCommand`). The same rectangle gives
31785.40 and 30068.58 there, in the same SolidCraft. So this worked before.

## Which test missed it

None of the scenarios of `features/parameter/parameter.feature` has a radius that follows a parameter.

## Solution

Fix the points before the round corners. I tried that order by hand: the rectangle, one round corner outwards and one
inwards are then right.

- Only the order of commands changes, and only for a sketch with parameters. A model without parameters gives the
  same commands as before.
- MitCAD does not change.

## Ready when

- A scenario changes the radius of a rectangle, of a corner outwards and of a corner inwards, larger and smaller and
  back again, and measures every volume in both programs.
- All other scenarios with measurements still pass.
