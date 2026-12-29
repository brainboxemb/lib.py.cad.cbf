---
id: ARCH-PLAN-01
title: Place a shape directly instead of creating and moving it
status: accepted
proven_by: [PROBE-PLACE-01, PROBE-PLACE-02, PLACE-01, PLACE-02]
---

# Place a shape directly instead of creating and moving it

**Problem.** A literal translation of the tree creates a shape, rotates it, moves
it and then uses it. For one rotated hole CBPF sent five commands to SolidCraft.
That fills the timeline of the design with steps the author never meant.

**Choice.** A backend works in two steps.

1. `backends/plan/place.py` pushes every move and rotation down the tree. Moving a cut
   is the same as moving all of its parts, so each basic shape ends up with one
   final position, a `Frame`.
2. The translator of the backend writes the best command for that shape and that
   position.

| Shape | SolidCraft | MitCAD |
| --- | --- | --- |
| Box along the axes | one command | one command |
| Rotated box | one command and one move | one command |
| Cylinder or cone in any direction | one command | one command |
| Sphere | one command | one command |
| Torus around Z | one command | one command |
| Rotated torus | one command and one move | one command |
| Extrude on any plane | a sketch and one command | a sketch and one command |

A separate move is allowed only when the CAD program offers nothing better. The
command then carries the reason, and a scenario checks it.

**Consequence.** The plan is plain data, so the tests see an unnecessary move
without starting a CAD program.
