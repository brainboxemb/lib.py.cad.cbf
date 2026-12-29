---
id: ARCH-COPY-01
title: at and rotate place a shape; move gives a second one
status: accepted
proven_by: [COPY-01, COPY-02, SKETCH-01]
---

# at and rotate place a shape; move gives a second one

**Problem.** A model author has to predict what happens to `hole` in every line below. When
two functions look alike, that is a guess.

**Choice.** `at` says where a shape is. `move` makes another one from it. This is the same
for a solid and for a 2D shape on a sketch.

| You write | `hole` itself | You get |
| --- | --- | --- |
| `hole.at(x=15)` | is now at 15 | `hole` |
| `hole.rotate(z=30)` | is now rotated | `hole` |
| `hole.move(x=30)` | stays | a copy, 30 mm further |
| `hole.mirror(Plane.YZ)` | stays | its mirror image; see [mirror](mirror.md) |
| `hole.copy()` | stays | a copy at the same place |
| `hole.pattern(Linear(3, x=20))` | stays | one solid with three holes |
| `plate - hole`, `plate.fillet(...)` | stays | another shape |

So these two second holes are equal:

```python
hole = Cylinder(d=8, h=20).at(x=-15)

second = hole.move(x=30)
second = hole.copy().at(x=15)
```

Use `move` when the distance between them counts, and `copy().at()` when the place counts.
When the first hole goes to -20, the first line gives 10 and the second line still gives 15.

**What was made before does not change.** An operation takes a shape as it is at that
moment. In `part = plate - hole` followed by `hole.at(x=5)`, the hole in `part` stays where
it was. This works because the nodes of the [model tree](ir.md) never change: `at` gives the
shape another node.

**Two mistakes that are refused.**

- `hole.at(x=-15) + hole.at(x=15)` is twice the same shape. Python places both sides before
  it adds them, so both would be at 15. Use `move` or `copy()` for the second one.
- `Circle(d=8).move(x=15)` on a sketch draws two circles, and the first one has no name. The
  author nearly always wants one, so CBF asks for `at`. It only sees this when both are on
  the same line. For a solid there is no such problem, because a solid that is not used is
  not in the model.

**What others do.**

| Program | Gives another shape | Changes the shape itself |
| --- | --- | --- |
| build123d 0.15.0 | `Pos(...) * shape`, `moved()`, `rotate()` | `Shape.move()` |
| CadQuery 2.8.0 | `Workplane.translate()`, `Workplane.rotate()`, `moved()` | `Shape.move()` |
| CBPF | `move()`, `rotate()` | in a sketch: `move()` |

So `move` in CBF is the opposite of `Shape.move()` in build123d and CadQuery.

**Considered.** First every operation gave another shape, `at` too. Then `at` and `move`
only differed in how they count, and `hole.at(x=15)` on a line of its own did nothing.
