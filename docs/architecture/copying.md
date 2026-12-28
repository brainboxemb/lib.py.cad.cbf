---
id: ARCH-COPY-01
title: A shape never changes, so it can be used again without a copy
status: accepted
proven_by: [COPY-01]
---

# A shape never changes, so it can be used again without a copy

**Problem.** `plate - hole - hole.move(x=15)` uses `hole` twice. Does `move` change
the hole, or does it give a second one? A model author must be able to predict that.

**Choice.** Every operation returns a new shape and leaves the shapes it works on
unchanged. The line above makes two holes. `copy()` is optional: use it when it
makes a model easier to read.

**What others do.** Using a shape again without a copy is normal:

| Program | New shape, original unchanged | Changes the original |
| --- | --- | --- |
| build123d 0.15.0 | `Pos(...) * shape`, `moved()`, `rotate()` | `Shape.move()` |
| CadQuery 2.8.0 | `Workplane.translate()`, `Workplane.rotate()`, `moved()` | `Shape.move()` |
| CBPF | `move()`, `rotate()` | |

OpenSCAD has no variables that hold a shape; you write or call the shape again.

**Watch out.** In build123d and CadQuery `Shape.move()` changes the shape itself.
In CBF `hole.move(x=15)` on a line of its own does nothing: use the result.

**Considered.** Refusing a second use without `copy()` makes a copy visible, but no
other program does it, and it needs hidden state in every shape.
