# Detailed design: holes

The ideas are in [holes](../architecture/holes.md). [How to read this](README.md).

### DESIGN-HOLE-01. A hole is a command of its own

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `solid.hole`, also for several places at once |
| MitCAD 0.98.0 | native: a `hole` feature, also for several places at once |
| Choice | `hole` uses that command, so you find a hole in the design and can change it there |
| Not chosen | cutting with a cylinder; `plate - Cylinder(...)` does that already |
| Shown by | [PROBE-HOLE-01](../../probes/hole_solidcraft.py), [PROBE-HOLE-02](../../probes/hole_mitcad.py) |

### DESIGN-HOLE-02. Where a hole starts

| | |
| --- | --- |
| SolidCraft 0.76.0 | a place in space, or points on a sketch. Beside the face it gives a warning, or it drills in what lies deeper |
| MitCAD 0.98.0 | a face with places, or points on a sketch. It refuses only when nothing is hit. A depth starts at the sketch, where SolidCraft starts at the material |
| Choice | points on a sketch, on the face that the author chose. **Refused** when a point is not on that face; CBF asks the program just before the hole |
| Not chosen | leaving it to the programs; the same model would become two different solids |
| Shown by | [PROBE-HOLE-03](../../probes/hole_place_solidcraft.py), [PROBE-HOLE-04](../../probes/hole_place_mitcad.py) |

### DESIGN-HOLE-03. Room for the head of a screw

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: a countersink with a diameter and an angle, a counterbore with a diameter and a depth |
| MitCAD 0.98.0 | native: the same |
| Choice | `head=Countersink(10)` or `head=Counterbore(10, depth=4)`. The depth of the hole starts at the face in both programs, so it includes the head |
| Later | sizes for a screw by name, such as M6. For an M6 bolt the counterbore is 0.1 mm deeper in SolidCraft |
| Shown by | [PROBE-HOLE-01](../../probes/hole_solidcraft.py), [PROBE-HOLE-02](../../probes/hole_mitcad.py) |

### DESIGN-HOLE-04. The bottom of a hole

| | |
| --- | --- |
| SolidCraft 0.76.0 | flat, unless you ask for the point of a drill. Its angle is free, up to 180 degrees |
| MitCAD 0.98.0 | a point of 118 degrees, unless you ask for a flat bottom or another angle |
| Choice | flat, and `bottom=DrillPoint(135)` for the point of a drill; without an angle that is 118 degrees. CBF always tells the program which one |
| Not chosen | a switch and a number on `hole`; what has settings of its own is an object, as a head is |
| Shown by | [PROBE-HOLE-01](../../probes/hole_solidcraft.py), [PROBE-HOLE-02](../../probes/hole_mitcad.py) |

### DESIGN-HOLE-05. Which bodies are drilled

| | |
| --- | --- |
| SolidCraft 0.76.0 | everything in the way, unless you name the body |
| MitCAD 0.98.0 | the same |
| Choice | only the solid that you call `hole` on. When a wide hole makes it fall apart, CBF does the same as after a cut |
| Shown by | [PROBE-HOLE-01](../../probes/hole_solidcraft.py), [PROBE-HOLE-02](../../probes/hole_mitcad.py), [PROBE-HOLE-03](../../probes/hole_place_solidcraft.py), [PROBE-HOLE-04](../../probes/hole_place_mitcad.py) |

### DESIGN-HOLE-06. Thread

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: drills 5 mm for M6, or another diameter that fits the thread |
| MitCAD 0.98.0 | native: always drills 4.917 mm for M6 |
| Choice | **Later**: the programs do not drill the same hole for the same thread |
| Shown by | [PROBE-HOLE-01](../../probes/hole_solidcraft.py), [PROBE-HOLE-02](../../probes/hole_mitcad.py) |
