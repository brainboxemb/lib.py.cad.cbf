---
id: ARCH-COPY-01
title: at, move and rotate place a shape; copy gives a second one
status: accepted
proven_by: [COPY-01, COPY-02, SKETCH-01]
---

# at, move and rotate place a shape; copy gives a second one

**Problem.** A model author has to predict what happens to `hole` in every line below. When
two functions look alike, that is a guess.

**Choice.** `at`, `move` and `rotate` place the shape itself. For a second one you write `copy()`.
This is the same for a solid, for a [component](components.md) and for a 2D shape on a sketch.

| You write | `hole` itself | You get |
| --- | --- | --- |
| `hole.at(x=15)` | is now at 15 | `hole` |
| `hole.move(x=30)` | is now 30 mm further | `hole` |
| `hole.rotate(z=30)` | is now rotated | `hole` |
| `hole.copy()` | stays | a copy at the same place |
| `hole.mirror(Plane.YZ)` | stays | its mirror image; see [mirror](mirror.md) |
| `hole.pattern(Linear(3, x=20))` | stays | one solid with three holes |
| `plate - hole`, `plate.fillet(...)` | stays | another shape |

`at` counts from the origin, and `move` from where the shape is. So these two second
holes are equal:

```python
hole = Cylinder(d=8, h=20).at(x=-15)

second = hole.copy().move(x=30)
second = hole.copy().at(x=15)
```

Use `move` when the distance between them counts, and `at` when the place counts. When the
first hole goes to -20, the first line gives 10 and the second line still gives 15.

**What was made before does not change.** An operation takes a shape as it is at that
moment. In `part = plate - hole` followed by `hole.at(x=5)`, the hole in `part` stays where
it was. This works because the nodes of the [model tree](ir.md) never change: `at` gives the
shape another node.

**One mistake that is refused.** `hole.at(x=-15) + hole.at(x=15)` is twice the same shape, and so is
`hole + hole.move(x=30)`. Python places both sides before it adds them, so both would be at the
last place. Use `copy()` for the second one.

**One mistake that CBF cannot see.** In a loop `move` goes on from the last place:

```python
for x in (10, 20):
    plate -= hole.move(x=x)  # at 10 and 30, not at 10 and 20
```

This can be what the author wants, so it is not refused. For fixed positions use `at`, or
`hole.copy().move(x=x)`.

**What others do.**

| Program | Gives another shape | Changes the shape itself |
| --- | --- | --- |
| build123d 0.15.0 | `Pos(...) * shape`, `moved()`, `rotate()` | `Shape.move()` |
| CadQuery 2.8.0 | `Workplane.translate()`, `Workplane.rotate()`, `moved()` | `Shape.move()` |
| CBPF | `move()`, `rotate()` | in a sketch: `move()` |

So `move` in CBF does the same as `Shape.move()` in build123d and CadQuery.

**Considered.** First every operation gave another shape, `at` too. Then `at` and `move`
only differed in how they count, and `hole.at(x=15)` on a line of its own did nothing.

After that `move` still gave a copy, and `at` did not. But the word says that something goes to
another place, and nothing in it says that there is a second one. On a sketch
`Circle(d=8).move(x=15)` even had to be refused, because it would draw two circles.
