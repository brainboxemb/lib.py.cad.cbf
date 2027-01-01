---
id: ARCH-CUT-01
title: Every cut is a step of its own, unless a next one could miss a piece
status: accepted
proven_by:
  - PROBE-CUT-01
  - PROBE-CUT-02
  - PROBE-CUT-03
  - PROBE-CUT-04
  - CUT-02
  - CUT-03
---

# Every cut is a step of its own, unless a next one could miss a piece

**Problem.** In CAD every hole is a line in the timeline. But a cut can split a solid. The CAD program then keeps the name
for one piece and gives the other piece a new name. A second cut on the old name misses the other piece, without any
error. The model is wrong and nobody notices.

**Choice.** `a - b - c` becomes two cuts, which the program makes directly with `b` and with `c`. Where a next cut could
miss a piece, CBF takes them together: it makes bodies of the shapes, and cuts with all of them in one combine. The solid
is the same.

| What | How it is cut |
| --- | --- |
| a basic shape or an extrude | directly, as a step of its own |
| from the first cut that splits the solid | one combine for that cut and the next ones |
| a size in one of the cuts follows a [parameter](parameters.md) | one combine. Another value can split the solid later, in the program, and then CBF is not there to see it |
| a shape with a hole or a fillet of its own | a body first, so one combine with the cuts beside it |
| an extrude [through everything](through.md) | directly; it has no body |
| a [pattern](patterns.md) or an image | one cut, and the program repeats that step |

**How CBF sees a split.** Only the program knows it. So the builder makes the cut, and asks which bodies there are. When
there are more, it takes that cut back and goes on with bodies. The last cut of a row can split the solid as it likes.

**Differences between the programs.**

- SolidCraft accepts a cut that misses. MitCAD refuses it. Then the builder does the same as after a split.
- SolidCraft tells in its answer which bodies were made. CBF asks MitCAD for the list.
- In SolidCraft a fillet or a chamfer that follows needs the faces as they were before the cut. Those cuts stay one
  combine.

**When something else follows.** After `a - b`, a join or an intersection can still follow.
[ARCH-COMBINE-01](combining.md) says how the pieces stay together then.

**Considered.** One combine for everything, as it was before. That never misses a piece, but the design has loose
shapes in place of holes, and no step that you can repeat or switch off.
