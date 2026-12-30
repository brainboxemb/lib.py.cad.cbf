# Detailed design: draft

The ideas are in [tapering](../architecture/tapering.md). [How to read this](README.md).

### DESIGN-DRAFT-01. A draft is a command of its own

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.draft` |
| MitCAD 0.98.0 | native: a `draft` feature |
| Choice | use that command, so you find the angle in the design and can change it there. The volumes are equal |
| Known gap | SolidCraft can tilt the side of a tapered box or a loft, and MitCAD refuses a face that leans already |
| Shown by | [PROBE-DRAFT-01](../../probes/draft_solidcraft.py), [PROBE-DRAFT-02](../../probes/draft_mitcad.py) |

### DESIGN-DRAFT-02. The sign of the angle

| | |
| --- | --- |
| SolidCraft 0.77.0 | a positive angle takes material away on the side where the normal of the fixed plane points to |
| MitCAD 0.98.0 | the same |
| Choice | a positive angle always takes material away. **CBF adds this**: it asks where the faces are, and lets the normal point to them. Faces on both sides are refused |
| Not chosen | a direction that the author gives |
| Shown by | [PROBE-DRAFT-01](../../probes/draft_solidcraft.py), [PROBE-DRAFT-02](../../probes/draft_mitcad.py) |

### DESIGN-DRAFT-03. A round edge beside a tilted face

| | |
| --- | --- |
| SolidCraft 0.77.0 | tilts the flat faces and lets a rounded rim follow |
| MitCAD 0.98.0 | refuses flat faces beside round corners that stay, and loses a rounded rim without an error |
| Choice | **Refused** for both: tilt the round corners with the sides, and round the rim after the draft |
| Not chosen | allowing it in SolidCraft only |
| Shown by | [PROBE-DRAFT-01](../../probes/draft_solidcraft.py), [PROBE-DRAFT-02](../../probes/draft_mitcad.py) |

### DESIGN-DRAFT-04. The face that keeps its size

| | |
| --- | --- |
| SolidCraft 0.77.0 | any plane |
| MitCAD 0.98.0 | the same |
| Choice | `fixed` is a flat face of the solid, and you always give it |
| Later | a plane, for example halfway the height ([#70](https://github.com/brainboxemb/lib.py.cad.cbf/issues/70)) |
| Shown by | [PROBE-DRAFT-01](../../probes/draft_solidcraft.py), [PROBE-DRAFT-02](../../probes/draft_mitcad.py) |
