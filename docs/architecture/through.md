---
id: ARCH-THROUGH-01
title: A cut through everything has no size, and the CAD program cuts it directly
status: accepted
proven_by:
  - PROBE-THROUGH-01
  - PROBE-THROUGH-02
  - PROBE-PATTERN-05
  - PROBE-PATTERN-06
  - THROUGH-01
  - THROUGH-02
  - THROUGH-03
  - THROUGH-04
---

# A cut through everything has no size, and the CAD program cuts it directly

**Problem.** For an opening in a plate you had to repeat the thickness of the plate. When the plate
changes and that number does not, the opening stops halfway.

**Choice.** `extrude` takes `through_all=True` in place of a distance.

```python
with Sketch(plate.top) as openings:
    Slot(28, 8).at(20, 10).rotate(45)

model = plate - openings.extrude(through_all=True)
```

- From a face it goes into the material, as [`hole`](holes.md) does without a depth. What stands on
  the other side of the face stays whole.
- A plane has no material side, so from a plane it goes to both sides.
- You can place, repeat and mirror it, as any other solid. `openings.side` still names its walls.

**It can only cut.** It has no size, so it cannot be joined, and it is no model. Both programs do make
a body of it, with a length of their own. CBF refuses that.

**The program cuts directly.** When a solid can split, CBF normally gathers
[what is cut](cutting.md) as bodies, and cuts them at once. Here there is no body to
gather. So every drawing is a cut of its own, which the program keeps as "through all". When the
plate becomes thicker in the program, the opening follows.

- A cut can split the solid. Before the next one, the pieces become
  [one body](combining.md) again, so the next cut misses nothing.
- A pattern repeats the cut, with the pattern command of the program. So there is one drawing and one
  pattern in the design, and you can edit both.
- A mirror does the same. When only the image is cut, CBF draws that image on the plane.
- That is only right while the copies stay on the plane of the drawing. When they leave it, and in a
  pattern of a pattern, CBF puts the drawing at every place, and each gives a
  cut.
- A copy may miss the solid, as in [any pattern](patterns.md). The first cut must hit.
- In a drawing made with `-` or `&` a loose part can lie inside a hole. That takes a body to work
  out, so CBF asks for a distance.

**A cut that hits nothing is refused.** MitCAD does that itself. SolidCraft gives a warning, and CBF
makes an error of it. A cut with a normal solid that misses is still fine, see
[cutting](cutting.md).

**Considered.** Measuring the solid and using a length that is surely enough. It would work the same
in every program, but the design would then hold a number that nobody chose.
