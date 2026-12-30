---
id: ARCH-SKETCH-01
title: A sketch says what is drawn; the CAD program makes the solid
status: accepted
proven_by:
  - SKETCH-01
  - SKETCH-02
  - SKETCH-03
  - SKETCH-05
  - EXTRUDE-01
  - EXTRUDE-02
  - OUTLINE-01
  - OUTLINE-02
  - OUTLINE-03
  - REVOLVE-01
  - REVOLVE-02
  - SHAPE-01
  - PROBE-SKETCH-01
  - PROBE-SKETCH-02
  - PROBE-SKETCH-03
  - PROBE-SKETCH-04
  - PROBE-OUTLINE-01
  - PROBE-OUTLINE-02
  - PROBE-SHAPE-01
  - PROBE-SHAPE-02
---

# A sketch says what is drawn; the CAD program makes the solid

**Problem.** Shapes on a sketch may lie inside each other, touch or cross. Finding the
areas between the lines is work for a CAD program. A model author must not notice which
program that is, and must not be limited by it.

**What the author writes.** A sketch is a `with` block on a plane or on a flat face.

```python
with Sketch(Plane.XZ) as front:
    Rectangle(60, 40) - Circle(d=20).at(x=30)

model = front.extrude(10)
```

- What is made in the block is drawn. A shape that is used in another one is not drawn
  itself. Here only the result of the `-` is on the sketch.
- There is hidden state here, as in a [component](components.md): `Profile` remembers what was made
  since the block began. When the block ends, also with an error, that is gone.
- `at` and `move` place a shape, and `copy` draws a second one, as for a solid
  ([ARCH-COPY-01](copying.md)).
- `pattern` draws all copies in the place of the shape itself, see [patterns](patterns.md).
- `+`, `-`, `&`, `move`, `at`, `rotate` and `pattern` have the same names as for a solid. A 2D shape
  only takes x and y, and one angle.

**Free outlines.** An `Outline` starts at a point. Every step draws one segment from there,
and `close` goes back to the start.

```python
with Sketch(Plane.XZ) as half:
    Outline(0, 0).right(5, name="end").up(20, radius=2, name="shaft").left(5).close()

pin = half.revolve(Axis.Y)
```

- An outline without `close` is an error, because it has no area yet. It would be easy to miss
  if CBF closed it by itself.
- `radius` belongs to the corner at the end of a segment. The author does not have to
  calculate where the round begins.
- `through` is a point on the arc. Three points give exactly one arc, so no direction or side
  is needed.

**What the tree holds.** `Extrude` has the 2D shapes and a height, and `Revolve` has them with
the axis. A `Loft` has two of them, and where the second one lies. All are a `Swept`. An `Outline` holds its points, radii and names, just as the
author gave them. `Place` puts the solid on the plane. The 2D shapes use the same nodes for
a cut or a move as solids do. The tree does not hold which areas there are.

**What the backend does.** `backends/plan/drawing.py` splits the drawing.

| In the model | What the CAD program gets |
| --- | --- |
| separate shapes, or `a + b` | one sketch with all of them; the program finds the area that they cover together |
| `a - b - c` | a sketch with `a`, and one with `b` and `c`; the second solid is cut from the first |
| `a & b` | two sketches; the solids are intersected |

So a hole may cross the outline. The same commands work when it does and when it does not,
and CBF does not need to know.

**Shapes with a few sizes.** A `Slot`, an `Ellipse` and a `RegularPolygon` are drawn with the command
that both programs have for them, so you find them in the design as such. CBF only gives sizes that
mean the same in both. A shape that is made of lines and arcs in any other way is an `Outline`.

**Arcs and round corners.** The CAD program calculates them. The backend gives it the three
points of an arc, and then asks it to round a corner. CBF only puts the points at their place
on the sketch.

**Difference between the programs.** SolidCraft can extrude all areas of a sketch by itself.
MitCAD wants to know which ones, so its backend asks for them after it has drawn the sketch.
SolidCraft finds a corner by the two curves beside it. In an outline with only two segments
those meet twice, so there CBF refuses to round just one of the corners.

**Where a sketch lies.** CBF always gives the origin and both directions of the plane,
because the programs have a different XZ plane. On a face, the origin of the sketch lies
straight above the origin of the shape. Seen from outside, x goes to the right and y goes up.
On the bottom, y goes to the front.

**Faces.** An extrude has a `bottom` on the sketch, a `top` at the other end and a `side`
with every wall. The upright edges are `Edges.along()`. See
[ARCH-EDGE-01](edges.md). A revolve only has a `side`. Both have a face for every segment with
a name: `pin.face("shaft")`.

**Around which axis.** `revolve` turns around the x or the y of the sketch itself, always a full
turn. So the axis goes with the plane that the author chose: on `Plane.XZ`, `Axis.Y` is the Z axis
of the model.

**Limit.** Nothing on the sketch may cross the axis, also not a hole. Both programs refuse it.
Draw the hole up to the axis, or cut it away in 3D.

**Considered.** One sketch for a shape with its holes. The program then has to tell which
area is a hole. SolidCraft does, MitCAD does not, and it fails for a hole that crosses the
outline. That needs two ways to do the same.
