---
id: ARCH-SPLIT-01
title: A piece is chosen by its place, with a plane
status: proposed
proven_by: [PROBE-SPLIT-03, PROBE-SPLIT-04]
---

# A piece is chosen by its place, with a plane

This page is a proposal for later. No code uses it yet.

**Problem.** After `a - b` a solid can be several pieces, and a model author may need
one of them. The names and the order of the pieces come from the CAD program, so a
model cannot rely on them.

**Direction.** `solid.split(plane)` gives two solids, `.positive` and `.negative`. The
author chooses by place, so the choice stays the same in every CAD program and when the
model changes. A side is a normal solid; everything works on it.

```python
bar = Box(60, 10, 10) - Box(20, 20, 20)

model = bar.split(Plane.YZ).positive
```

- The plane lies in the coordinates of the model, not of the solid.
- `Plane` is a helper and belongs in `geometry/`. As in CBPF, XY points to +Z, XZ to -Y
  and YZ to +X.
- `keep=` of CBPF is not needed: `split(plane).positive` says the same.

**What the split commands of the programs do.**

| Case | SolidCraft | MitCAD |
| --- | --- | --- |
| A side that is one piece | works | works |
| A side that is several pieces | refused | works |
| A plane that misses the solid | refused | refused |

So the result would depend on the program and on the shape. An intersection with a cube
that covers one side of the plane gave the same result in both programs. Its price is
that the design shows a large cube instead of a plane.
