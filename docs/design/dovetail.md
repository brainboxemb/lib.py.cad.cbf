# Detailed design: dovetail

The ideas are in [dovetail](../architecture/dovetail.md). [How to read this](README.md).

### DESIGN-DOVETAIL-01. A rail and a groove

| | |
| --- | --- |
| SolidCraft 0.77.0, no probe | no command for a dovetail |
| MitCAD 0.98.0, no probe | we did not look for one, because a sketch with an extrude works in both |
| Choice | **CBF adds this**: it calculates the outline and draws it on a sketch, with one extrude |

### DESIGN-DOVETAIL-02. Round and cut corners

| | |
| --- | --- |
| Both programs | can round an edge afterwards, but the edges at the foot are only there after the rail is joined, and the groove needs other radii than the rail |
| Choice | **CBF adds this**: the corners are in the sketch. The arc at the foot has no line before it, so it is drawn with three points |

### DESIGN-DOVETAIL-03. An end that is smaller or larger

| | |
| --- | --- |
| SolidCraft 0.77.0, no probe | refuses a chamfer on the end of a groove with round corners |
| MitCAD 0.98.0, no probe | refuses it on a round rail as well |
| Choice | a loft between two outlines, for `taper` over the whole length and for `lead` at one end |

### DESIGN-DOVETAIL-04. A correction for the printer

| | |
| --- | --- |
| Both programs, no probe | nothing for it |
| Choice | **CBF adds this**: every wall of the outline moves by the same distance, before the drawing is made. The round corners keep their radius |
| Not chosen | a smaller radius at the corners that stand out, as an exact offset has. It could become 0 or less, and gives less room |
