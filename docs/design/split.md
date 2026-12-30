# Detailed design: split

The ideas are in [splitting](../architecture/splitting.md). [How to read this](README.md).

### DESIGN-SPLIT-01. Keeping one side of a solid

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.split_body`. It can keep one piece, and refuses a side of more pieces |
| MitCAD 0.98.0 | native: a `split_body` feature that keeps a side, also of more pieces |
| Choice | use that command. **CBF adds this** for SolidCraft: it splits into all pieces and removes the other side |
| Not chosen | an intersection with a large cube |
| Shown by | [PROBE-SPLIT-03](../../probes/split_side_solidcraft.py), [PROBE-SPLIT-04](../../probes/split_side_mitcad.py) |

### DESIGN-SPLIT-02. A plane that misses

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses a plane that does not go through the body |
| MitCAD 0.98.0 | the same |
| Choice | **Refused**, for both sides, with one message |
| Not chosen | the whole solid for the one side, and an error for the other |
| Shown by | [PROBE-SPLIT-03](../../probes/split_side_solidcraft.py), [PROBE-SPLIT-04](../../probes/split_side_mitcad.py) |
