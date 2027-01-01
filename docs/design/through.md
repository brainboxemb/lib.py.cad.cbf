# Detailed design: cutting through everything

The ideas are in [cutting through everything](../architecture/through.md). [How to read this](README.md).

### DESIGN-THROUGH-01. Which way it goes

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `through_all` along one direction, and `through_all2` for the other side too |
| MitCAD 0.98.0 | native: an extent `through_all` with `flip`, and `both_sides` |
| Choice | into the material from a face, to both sides from a plane |
| Not chosen | both sides from a face too; that would also cut what stands on the face |
| Shown by | [PROBE-THROUGH-01](../../probes/through_all_solidcraft.py), [PROBE-THROUGH-02](../../probes/through_all_mitcad.py) |

### DESIGN-THROUGH-02. Several cuts in a row

| | |
| --- | --- |
| SolidCraft 0.77.0 | a cut after a split misses the piece that got another name |
| MitCAD 0.98.0 | the same |
| Choice | one cut for each drawing, and one body before the next cut. For copies, see DESIGN-THROUGH-04 |
| Not chosen | a body with a length that CBF calculates; the program can do it itself |
| Shown by | [PROBE-THROUGH-01](../../probes/through_all_solidcraft.py), [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) |

### DESIGN-THROUGH-03. A cut that hits nothing

| | |
| --- | --- |
| SolidCraft 0.77.0 | a warning, and the solid stays as it was |
| MitCAD 0.98.0 | refused |
| Choice | **refused**, with the line of the model. In a pattern the first cut must hit, and at least one copy |
| Shown by | [PROBE-THROUGH-01](../../probes/through_all_solidcraft.py), [PROBE-THROUGH-02](../../probes/through_all_mitcad.py) |

### DESIGN-THROUGH-04. A pattern of a cut

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.pattern` with `features`. It keeps the length of the first cut, and misses places in a pattern of a pattern |
| MitCAD 0.98.0 | native: a pattern of `features`. With `compute` as `adjust` it misses pieces when the solid falls apart, and with `identical` it keeps the length of the first cut |
| Choice | one cut and a pattern of the program, when all copies stay on the plane of the sketch; in MitCAD with `identical`. **CBF adds this**: a cut for every place when copies leave that plane, and in a pattern of a pattern. A mirror is one cut and a mirror of the program |
| Not chosen | a cut for every place, always; then the design has no pattern that you can edit |
| Shown by | [PROBE-PATTERN-05](../../probes/pattern_cut_solidcraft.py), [PROBE-PATTERN-06](../../probes/pattern_cut_mitcad.py) |
