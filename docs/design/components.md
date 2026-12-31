# Detailed design: components

The ideas are in [components](../architecture/components.md). [How to read this](README.md).

### DESIGN-COMPONENT-01. A component is one of the program

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `component.create`. A new solid goes to the active component |
| MitCAD 0.98.0 | native: `create_component`. A new solid goes to the active component. A new design starts with an empty `Component1` |
| Choice | use it. **CBF adds this** in MitCAD: remove the empty component. Afterwards the whole design is active again |
| Not chosen | making the solids first, and components of them later; that adds steps to the timeline |
| Shown by | [PROBE-COMPONENT-01](../../probes/component_solidcraft.py), [PROBE-COMPONENT-02](../../probes/component_mitcad.py) |

### DESIGN-COMPONENT-02. One part, and more places

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `occurrence.copy`, and `occurrence.move` with a matrix. It draws at places in the world, so a part is made before it is moved |
| MitCAD 0.98.0 | native: `copy_occurrence` with a matrix. It draws in the component itself |
| Choice | make a part once and place it again. CBF calculates the place, so `at`, `move` and `rotate` give one matrix |
| Shown by | [PROBE-COMPONENT-01](../../probes/component_solidcraft.py), [PROBE-COMPONENT-02](../../probes/component_mitcad.py) |

### DESIGN-COMPONENT-03. The name of a component

| | |
| --- | --- |
| SolidCraft 0.77.0 | accepts a name twice. It calls the design `root`, in capitals or not |
| MitCAD 0.98.0 | refuses a name twice, and `Root`. It reads a name such as `C0` as an id |
| Choice | a name is one part. **Refused**: `root`, and a name for two different parts. **CBF adds this**: the commands get the numbers of the program, so that a name is never read as one. For a class with `@component`, CBF writes the sizes that differ in the name, and a size that follows a parameter only when two parts would get one name |
| Not chosen | giving the second part another name by itself |
| Shown by | [PROBE-COMPONENT-01](../../probes/component_solidcraft.py), [PROBE-COMPONENT-02](../../probes/component_mitcad.py) |

### DESIGN-COMPONENT-04. Changing a component from the outside

| | |
| --- | --- |
| SolidCraft 0.77.0 | a cut makes a separate part of that place; a fillet changes the part at every place |
| MitCAD 0.98.0 | refuses it |
| Choice | **Refused**: change the solid in the block |
| Later | a cut with a component as the tool, which leaves the component as it is. Both programs can do that ([#72](https://github.com/brainboxemb/lib.py.cad.cbf/issues/72)) |
| Shown by | [PROBE-COMPONENT-01](../../probes/component_solidcraft.py), [PROBE-COMPONENT-02](../../probes/component_mitcad.py) |

### DESIGN-COMPONENT-05. The color of a component

The idea is in [materials](../architecture/materials.md).

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `appearance.assign` on a component. The components in it stay as they are. It reads a name such as `1` as a number |
| MitCAD 0.98.0 | native: `set_body_appearance` on each body, with an appearance that you make first. A second appearance with the same name is refused |
| Choice | use it. **CBF adds this** in MitCAD: one appearance for each color, for every body of the component |
| Not chosen | a color as a name, such as `red`; the programs do not have the same names |
| Later | gloss, transparency, and the color of one face ([#73](https://github.com/brainboxemb/lib.py.cad.cbf/issues/73)) |
| Shown by | [PROBE-MATERIAL-01](../../probes/material_solidcraft.py), [PROBE-MATERIAL-02](../../probes/material_mitcad.py) |

### DESIGN-COMPONENT-06. The material of a component

The idea is in [materials](../architecture/materials.md).

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: `material.create` and `material.assign`, on bodies only. Its own materials, such as `Steel`, cannot change, and nobody can use their names. Capitals do not matter. It can have a color, below that of the component |
| MitCAD 0.98.0 | native: `create_material` and `set_component_material`. It refuses a name twice, also one of its own; `PETG` and `petg` are two names. It shows the color of a material on a component only with `appearance_id` |
| Choice | use it. **CBF adds this**: it uses the material of the program when name and density are the same. With another density, or a color, the density comes behind the name: `Steel (7.9 g/cm³)`. **Refused**: one name for two densities or colors. SolidCraft writes the colors that you see in a STEP file, and MitCAD none |
| Not chosen | only a name, with the density of the program; `Oak` is 0.75 in SolidCraft and MitCAD calls it `Wood - Oak`, with 0.755. `Materials` has the ones that are the same in both, and `PLA`, which MitCAD calls `PLA Plastic` |
| Later | strength and other properties ([#73](https://github.com/brainboxemb/lib.py.cad.cbf/issues/73)) |
| Shown by | [PROBE-MATERIAL-01](../../probes/material_solidcraft.py), [PROBE-MATERIAL-02](../../probes/material_mitcad.py) |
