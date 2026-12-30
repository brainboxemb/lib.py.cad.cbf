# Detailed design: scale

The ideas are in [scaling](../architecture/scaling.md). [How to read this](README.md).

### DESIGN-SCALE-01. The program scales

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.scale`, with one factor or one for each axis |
| MitCAD 0.98.0 | native: a `scale` feature, the same |
| Choice | use that command, so you find the factor in the design. The volumes are equal |
| Not chosen | multiplying the sizes of the shapes |
| Shown by | [PROBE-SCALE-01](../../probes/scale_solidcraft.py), [PROBE-SCALE-02](../../probes/scale_mitcad.py) |

### DESIGN-SCALE-02. The point that stays

| | |
| --- | --- |
| SolidCraft 0.77.0 | any point |
| MitCAD 0.98.0 | the same |
| Choice | the origin of the solid |
| Later | another point, when a model needs it ([#68](https://github.com/brainboxemb/lib.py.cad.cbf/issues/68)) |
| Shown by | [PROBE-SCALE-01](../../probes/scale_solidcraft.py), [PROBE-SCALE-02](../../probes/scale_mitcad.py) |

### DESIGN-SCALE-03. A factor for each axis and a turn

| | |
| --- | --- |
| SolidCraft 0.77.0 | scales along the axes of the world, so a turned box gets slanted |
| MitCAD 0.98.0 | the same |
| Choice | the axes of the model at that moment. **CBF adds this**: for a solid that is turned afterwards, it scales first and then moves the body |
| Shown by | [PROBE-SCALE-01](../../probes/scale_solidcraft.py), [PROBE-SCALE-02](../../probes/scale_mitcad.py) |
