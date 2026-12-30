# Detailed design: basic solids and their place

The ideas are in [planning](../architecture/planning.md), [origin](../architecture/origin.md) and [copying](../architecture/copying.md). [How to read this](README.md).

### DESIGN-SOLID-01. A basic solid is one command of the program

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.box`, `solid.cylinder`, `solid.cone`, `solid.sphere`, `solid.torus` |
| MitCAD 0.98.0 | native: a feature `box`, `cylinder`, `cone`, `sphere` or `torus` |
| Choice | use that command |
| Shown by | [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py), [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) |

### DESIGN-SOLID-02. A solid is made at its final place

| | |
| --- | --- |
| SolidCraft 0.77.0 | a cylinder and a cone take a base and a direction. A box and a torus have no direction |
| MitCAD 0.98.0 | every shape stands on a plane with any origin and direction |
| Choice | CBF calculates the place, so `at`, `move` and `rotate` give no command. **CBF adds this** in SolidCraft: one move for a box or a torus that is turned |
| Not chosen | a move and a rotation in the design for every step in the model |
| Shown by | [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py), [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) |

### DESIGN-SOLID-03. A cone that is as wide at the top as at the bottom

| | |
| --- | --- |
| SolidCraft, no probe | native: a cone |
| MitCAD 0.98.0 | refuses it, and asks for a cylinder |
| Choice | **Refused** for both, when the author writes it, with the advice to use `Cylinder`. Ends that differ only by the rounding of a calculation count as equal |
| Not chosen | making a cylinder of it in MitCAD, as CBF did first. A backend should not repair a model |
| Shown by | [PROBE-CONE-01](../../probes/cone_equal_ends_mitcad.py) |

### DESIGN-SOLID-04. An own shape is the solids in it

| | |
| --- | --- |
| SolidCraft 0.77.0, no probe | gets the commands of the solids that `build()` makes |
| MitCAD 0.98.0, no probe | the same |
| Choice | **CBF adds this**: the class is only in the model file. The programs get the same commands as without a class |
| Not chosen | a component of the program for every class. That is a choice of the author, who can use the class in a [component](components.md) |

### DESIGN-SOLID-05. A box with another size at the top

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `solid.wedge`. It narrows along Y, and its faces have numbers of which the order depends on the sizes |
| MitCAD 0.98.0 | has no such command. A loft between two rectangles gives the same volume |
| Choice | `TaperedBox`. **CBF adds this**: in SolidCraft one move, to turn the wedge with its narrow side up, and a look at the direction of each face to know which one it is. In MitCAD a loft between two rectangles |
| Not chosen | a loft in both programs, because the wedge keeps its five sizes in the design |
| Shown by | [PROBE-WEDGE-01](../../probes/wedge_solidcraft.py), [PROBE-LOFT-02](../../probes/loft_mitcad.py) |
