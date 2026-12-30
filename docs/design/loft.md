# Detailed design: loft

The ideas are in [tapering](../architecture/tapering.md). [How to read this](README.md).

### DESIGN-LOFT-01. A loft is a command of its own

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.loft` |
| MitCAD 0.98.0 | native: a `loft` feature |
| Choice | use that command. Between two rectangles or two circles the volumes are equal |
| Known gap | from one kind of shape to another each program finds its own way: 26310.5 and 26344.1 mm3 for a square to a circle |
| Shown by | [PROBE-LOFT-01](../../probes/loft_solidcraft.py), [PROBE-LOFT-02](../../probes/loft_mitcad.py) |

### DESIGN-LOFT-02. Round corners

| | |
| --- | --- |
| SolidCraft 0.77.0 | a wall for every line and every arc |
| MitCAD 0.98.0 | the same with `tangent_edges=keep`. Without it, lines and arcs that run on into each other become one wall, and the solid is another one |
| Choice | `tangent_edges=keep` |
| Shown by | [PROBE-LOFT-01](../../probes/loft_solidcraft.py), [PROBE-LOFT-02](../../probes/loft_mitcad.py) |

### DESIGN-LOFT-03. How many sketches

| | |
| --- | --- |
| SolidCraft 0.77.0 | two or more, with a smooth wall through all of them |
| MitCAD 0.98.0, no probe | the same, but the wall takes another way |
| Choice | two, and one shape on each |
| Later | a loft to a point ([#71](https://github.com/brainboxemb/lib.py.cad.cbf/issues/71)) |
| Shown by | [PROBE-LOFT-01](../../probes/loft_solidcraft.py) |

### DESIGN-LOFT-04. Where the sketches are

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses two sketches in one plane |
| MitCAD 0.98.0 | makes a body without volume of them, and gives no error |
| Choice | **Refused** when the author writes it: the planes must be parallel, with a distance between them |
| Shown by | [PROBE-LOFT-01](../../probes/loft_solidcraft.py), [PROBE-LOFT-02](../../probes/loft_mitcad.py) |
