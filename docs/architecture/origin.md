---
id: ARCH-ORIGIN-01
title: A basic shape has the middle of its bounding box at the origin and stands along Z
status: accepted
proven_by: [BOX-01, CYL-01, SPH-01, CONE-01, TORUS-01, ANCHOR-01, ANCHOR-02]
---

# A basic shape has the middle of its bounding box at the origin and stands along Z

**Problem.** Every model depends on where a new shape is and which way it points. When
that changes later, every existing model changes with it.

**Choice.** CBF uses the defaults of CBPF.

- Every basic shape has the middle of its bounding box at the origin.
- A box has its length along X, its width along Y and its height along Z.
- A cylinder and a cone stand along Z. `axis` turns them. The bottom of a cone is at the
  low side of the axis.
- A torus lies around Z.
- `anchor` puts another point of the bounding box at the origin, such as
  `Anchor.BOTTOM`. It is chosen after `axis`. That point is the origin for `at` and
  `rotate`.

**Compared with other libraries**, with the default arguments:

| | CBF and CBPF | build123d | CadQuery | OpenSCAD and PythonSCAD |
| --- | --- | --- | --- | --- |
| Box | middle | middle | middle | corner at the origin |
| Cylinder along Z | middle | middle | middle | stands on z = 0 |
| Sphere | middle | middle | middle | middle |
| Cone along Z, bottom low | middle | middle | stands on z = 0 | stands on z = 0 |
| Torus around Z | middle | middle | middle | has no torus |
| Another point | `anchor=` | `align=` | `centered=` | `center=` |

Measured on 2026-12-28 in build123d 0.15.0, CadQuery 2.8.0 (`Workplane.box`, `cylinder`
and `sphere`, `Solid.makeCone` and `makeTorus`) and PythonSCAD 1.2.2. CBPF comes from its
source, OpenSCAD from its
[manual](https://files.openscad.org/documentation/manual/Primitive_Solids.html).

**Different from CBPF.** `at(..., anchor=...)` does not exist. CBPF allows it only for a
basic shape that was not rotated or combined. Give the anchor to the shape itself, which
always works: `Box(20, 10, 6, anchor=Anchor.BOTTOM).at(z=20)`.
