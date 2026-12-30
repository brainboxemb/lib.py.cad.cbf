# Detailed design: shell

The ideas are in [shell](../architecture/shell.md). [How to read this](README.md).

### DESIGN-SHELL-01. A shell is a command of its own

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.shell` |
| MitCAD 0.98.0 | native: a `shell` feature |
| Choice | `shell(2, open=this.top)` uses that command, so you find it in the design and can change it there. The volumes are equal |
| Not chosen | cutting with a smaller solid; you can do that already |
| Shown by | [PROBE-SHELL-03](../../probes/shell_solidcraft.py), [PROBE-SHELL-04](../../probes/shell_mitcad.py) |

### DESIGN-SHELL-02. Which faces are open

| | |
| --- | --- |
| SolidCraft 0.77.0 | any number of faces. None gives a closed hollow. It can go on to faces that run on smoothly |
| MitCAD 0.98.0 | the same, and it goes on unless you say that it must not |
| Choice | only the faces that the author names. `this.side` is all sides, with their round corners |
| Not chosen | the top as the default |
| Shown by | [PROBE-SHELL-03](../../probes/shell_solidcraft.py), [PROBE-SHELL-04](../../probes/shell_mitcad.py) |

### DESIGN-SHELL-03. The faces inside

| | |
| --- | --- |
| SolidCraft 0.77.0 | a face inside has the name of the face outside in its own name |
| MitCAD 0.98.0 | the same |
| Choice | `inside`, with the same faces as the shape. What is left of an open face keeps its name |
| Later | the inside of a combined solid ([#65](https://github.com/brainboxemb/lib.py.cad.cbf/issues/65)) |
| Shown by | [PROBE-SHELL-01](../../probes/hollow_box_solidcraft.py), [PROBE-SHELL-02](../../probes/hollow_box_mitcad.py) |

### DESIGN-SHELL-04. A wall that does not fit

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses it, also when only a narrow part of the solid has no room |
| MitCAD 0.98.0 | refuses it when nothing would be hollow, and leaves a narrow part full |
| Choice | pass on what the program does. **CBF adds this** in MitCAD: after a fillet or a chamfer it measures whether the wall is broken, and refuses that |
| Known gap | a narrow part is full in MitCAD and refused in SolidCraft; a chamfer that cuts slits in upright corners is refused in MitCAD and made in SolidCraft |
| Shown by | [PROBE-SHELL-03](../../probes/shell_solidcraft.py), [PROBE-SHELL-04](../../probes/shell_mitcad.py) |

### DESIGN-SHELL-05. Where the walls are

| | |
| --- | --- |
| SolidCraft 0.77.0 | inside the old faces, outside them, or both |
| MitCAD 0.98.0 | the same, and it can give a wall its own thickness |
| Choice | inside |
| Later | walls outside; another thickness for one wall ([#66](https://github.com/brainboxemb/lib.py.cad.cbf/issues/66)) |
| Shown by | [PROBE-SHELL-03](../../probes/shell_solidcraft.py), [PROBE-SHELL-04](../../probes/shell_mitcad.py) |
