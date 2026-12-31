# Detailed design: parameters

The ideas are in [parameters](../architecture/parameters.md). [How to read this](README.md).

### DESIGN-PARAMETER-01. A parameter with a name and a type

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `parameters.add`, with a formula and a unit; a parameter without a unit is only a number |
| MitCAD 0.98.0 | native: `add_parameter`, the same |
| Choice | use that, with the name of the variable. A name that one of the programs refuses is **refused** in both, so a model works in both |
| Not chosen | another name in the design than in the file, such as `size_1` |
| Shown by | [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py), [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py) |

### DESIGN-PARAMETER-02. Where a formula is not possible

| | |
| --- | --- |
| SolidCraft 0.77.0 | the matrix of a move and the origin of a scale take only numbers. A free point on a sketch goes along with the others |
| MitCAD 0.98.0 | the origin of a plane, the matrix of a move, the point of a scale and a point on a sketch take only numbers. A dimension follows, and so does a construction plane at a distance |
| Choice | **CBF adds this**: a second move, a construction plane, dimensions, and a hold on points that stay. Only for what follows a parameter; the rest of the design stays as it was |
| Not chosen | dimensions on every sketch, also without parameters; that makes every design larger |
| Shown by | [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py), [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py) |

### DESIGN-PARAMETER-03. The functions of cadmath

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: the usual functions; 2.5 is rounded to 3 |
| MitCAD 0.98.0 | the same |
| Choice | only functions that both have, with angles in degrees. `cadmath.round` rounds as they do, and not as Python, which makes 2 of 2.5 |
| Shown by | [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py), [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py) |

### DESIGN-PARAMETER-04. A number of copies that follows

| | |
| --- | --- |
| SolidCraft 0.77.0 | the count of a pattern on a sketch follows, and an extrude of all areas takes the new ones along |
| MitCAD 0.98.0 | the count of a pattern on a sketch is only a number; that of a pattern of features follows |
| Choice | shapes on a sketch, and a solid that is cut away or joined: the program repeats that step (DESIGN-PATTERN-01). In MitCAD CBF cuts the first shape of a sketch and repeats that cut, so there it has to be a cut |
| Refused | loose copies of a solid, because every copy gets a name, and a fillet or chamfer on copies of which the number follows, because its list of edges does not grow |
| Shown by | [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py), [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py), [PROBE-PATTERN-07](../../probes/pattern_steps_solidcraft.py), [PROBE-PATTERN-08](../../probes/pattern_steps_mitcad.py) |

### DESIGN-PARAMETER-05. Helpers that are not in the programs

| | |
| --- | --- |
| SolidCraft 0.77.0 | no function for a half or a middle |
| MitCAD 0.98.0 | the same |
| Choice | **CBF adds this**: `half` and `midpoint` in `cbf.helpers`. The program gets the calculation, such as `size / 2` |
| Not chosen | in `cadmath`; that has only functions that you can also use in the parameter table of the programs |
| Shown by | [PROBE-PARAMETER-01](../../probes/parameter_solidcraft.py), [PROBE-PARAMETER-02](../../probes/parameter_mitcad.py) |

### DESIGN-PARAMETER-06. A correction for the printer

The idea is in [compensation](../architecture/compensation.md).

| | |
| --- | --- |
| Both programs, no probe | we did not look for one, because CBF needs only a calculation |
| Choice | **CBF adds this**: `grow` and `shrink` calculate the size. The program gets the calculation, with its own `min` and `max` |
| Not chosen | moving faces of the solid afterwards; then you cannot say which sizes have to fit |
