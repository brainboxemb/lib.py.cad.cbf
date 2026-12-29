---
id: ARCH-SKETCH-01
title: A sketch says what is drawn; the CAD program makes the solid
status: accepted
proven_by:
  - SKETCH-01
  - SKETCH-02
  - SKETCH-03
  - EXTRUDE-01
  - EXTRUDE-02
  - PROBE-SKETCH-01
  - PROBE-SKETCH-02
  - PROBE-SKETCH-03
  - PROBE-SKETCH-04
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
- This is the only place with hidden state: `Profile` remembers what was made since the
  block began. When the block ends, also with an error, that is gone.
- `at` places a shape, and `move` draws a second one, as for a solid
  ([ARCH-COPY-01](copying.md)).
- `+`, `-`, `&`, `move`, `at` and `rotate` have the same names as for a solid. A 2D shape
  only takes x and y, and one angle.

**What the tree holds.** `Extrude` has the 2D shapes and a height. `Place` puts it on the
plane. The 2D shapes use the same nodes for a cut or a move as solids do. The tree does not
hold which areas there are.

**What the backend does.** `backends/plan/drawing.py` splits the drawing.

| In the model | What the CAD program gets |
| --- | --- |
| separate shapes, or `a + b` | one sketch with all of them; the program finds the area that they cover together |
| `a - b - c` | a sketch with `a`, and one with `b` and `c`; the second solid is cut from the first |
| `a & b` | two sketches; the solids are intersected |

So a hole may cross the outline. The same commands work when it does and when it does not,
and CBF does not need to know.

**Difference between the programs.** SolidCraft can extrude all areas of a sketch by itself.
MitCAD wants to know which ones, so its backend asks for them after it has drawn the sketch.

**Where a sketch lies.** CBF always gives the origin and both directions of the plane,
because the programs have a different XZ plane. On a face, the origin of the sketch lies
straight above the origin of the shape. Seen from outside, x goes to the right and y goes up.
On the bottom, y goes to the front.

**Faces.** An extrude has a `bottom` on the sketch, a `top` at the other end and a `side`
with every wall. The upright edges are `Edges.between(plate.side, plate.side)`. See
[ARCH-EDGE-01](edges.md).

**Considered.** One sketch for a shape with its holes. The program then has to tell which
area is a hole. SolidCraft does, MitCAD does not, and it fails for a hole that crosses the
outline. That needs two ways to do the same.
