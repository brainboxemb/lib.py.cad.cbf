---
id: ARCH-PIECES-01
title: Building warns when a solid falls apart
status: accepted
proven_by: [PROBE-PIECES-01, PROBE-PIECES-02, PROBE-COMBINE-02, BUILD-03]
---

# Building warns when a solid falls apart

**Problem.** `a - b` can leave loose pieces. Often that is a mistake in a size, and
neither the model nor the CAD program says so.

**Choice.** CBF gives a normal Python warning while it builds, with the number of pieces
and the line in the model file. The model is still built, because pieces can also be what
the author wants.

```text
model.py:5: SeparatePiecesWarning: This solid fell apart into 2 separate pieces.
```

- Only a cut, an intersection or a shell that makes *new* pieces gives a warning. A join of solids
  that do not touch does not, and neither does a hole in one of them.
- `a - b - c` gives one warning, about the solid at the end. It names the line of the last operation.
- The line is kept in the `Cut` and `Intersect` nodes. It is no part of the shape: two
  nodes from different lines are equal.

**How the pieces are counted.** Only the CAD program knows them.

| After | SolidCraft | MitCAD |
| --- | --- | --- |
| a cut | makes new bodies only when the cut itself split something | makes a body of every loose piece, also of older ones; CBF remembers how many there were |
| an intersection | the same | stays one body and does not tell |
| a shell with enough open faces | the same | stays one body and does not tell |

**Limit.** With MitCAD there is no warning for an intersection or a shell, nor for the first cut
after one. Build the model in SolidCraft to see it.
