# Detailed design: basic solids and their place

The ideas are in [planning](../architecture/planning.md), [origin](../architecture/origin.md) and [copying](../architecture/copying.md). [How to read this](README.md).

### DESIGN-SOLID-01. A basic solid is one command of the program

| | |
| --- | --- |
| SolidCraft 0.76.0 | native: `solid.box`, `solid.cylinder`, `solid.cone`, `solid.sphere`, `solid.torus` |
| MitCAD 0.98.0 | native: a feature `box`, `cylinder`, `cone`, `sphere` or `torus` |
| Choice | use that command |
| Shown by | [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py), [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) |

### DESIGN-SOLID-02. A solid is made at its final place

| | |
| --- | --- |
| SolidCraft 0.76.0 | a cylinder and a cone take a base and a direction. A box and a torus have no direction |
| MitCAD 0.98.0 | every shape stands on a plane with any origin and direction |
| Choice | CBF calculates the place, so `at`, `move` and `rotate` give no command. **CBF adds this** in SolidCraft: one move for a box or a torus that is turned |
| Not chosen | a move and a rotation in the design for every step in the model |
| Shown by | [PROBE-PLACE-01](../../probes/place_cylinder_solidcraft.py), [PROBE-PLACE-02](../../probes/place_solids_mitcad.py) |

### DESIGN-SOLID-03. A cone that is as wide at the top as at the bottom

| | |
| --- | --- |
| SolidCraft, no probe | native: a cone |
| MitCAD 0.98.0 | refuses it, and asks for a cylinder |
| Choice | such a cone is a cylinder, so in MitCAD CBF makes a cylinder (**CBF adds this**). The model gets the same solid in both programs |
| Why | a model may calculate both diameters, and they can happen to be equal. This reason was written down afterwards and is not confirmed yet |
| Shown by | [PROBE-CONE-01](../../probes/cone_equal_ends_mitcad.py) |
