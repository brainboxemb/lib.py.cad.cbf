# Detailed design: edges

The ideas are in [edges](../architecture/edges.md). [How to read this](README.md).

### DESIGN-EDGE-01. An edge is chosen by the faces beside it

| | |
| --- | --- |
| SolidCraft 0.77.0 | a face keeps the number of the feature that made it, but an edge name can move to another hole |
| MitCAD 0.98.0 | a face keeps the number of the feature that made it |
| Choice | the author names shapes and sides. CBF turns the names of the program into those, just before the fillet |
| Not chosen | names or numbers of the program in a model |
| Shown by | [PROBE-EDGE-01](../../probes/edge_names_solidcraft.py), [PROBE-EDGE-02](../../probes/edge_makers_solidcraft.py), [PROBE-EDGE-03](../../probes/edge_makers_mitcad.py) |

### DESIGN-EDGE-02. Two flush faces that became one

| | |
| --- | --- |
| SolidCraft 0.77.0 | keeps one of the two names, and can tell which face is at a point |
| MitCAD 0.98.0 | keeps both names |
| Choice | the edges of the whole new face. **CBF adds this** in SolidCraft: it asks for a point on every face before the solids are combined |
| Not chosen | refusing it, as CBF did first |
| Shown by | [PROBE-EDGE-03](../../probes/edge_makers_mitcad.py), [PROBE-EDGE-04](../../probes/merged_faces_solidcraft.py) |

### DESIGN-EDGE-03. Going on along a smooth chain

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: a setting |
| MitCAD 0.98.0 | always goes on, and can list the chains |
| Choice | `tangent_chain` chooses. **Refused** in MitCAD when the chain goes on and the model does not ask for it |
| Not chosen | letting MitCAD change more edges than the model says |
| Shown by | [PROBE-FILLET-01](../../probes/fillet_solidcraft.py), [PROBE-FILLET-02](../../probes/fillet_mitcad.py) |

### DESIGN-EDGE-04. Edges where faces run on into each other

| | |
| --- | --- |
| SolidCraft 0.77.0 | can select the edges that are not smooth |
| MitCAD 0.98.0 | tells for every edge how it runs |
| Choice | leave smooth edges alone; an error when all are smooth |
| Not chosen | calculating it in CBF |
| Shown by | [PROBE-SMOOTH-01](../../probes/smooth_edges_solidcraft.py), [PROBE-SMOOTH-02](../../probes/smooth_edges_mitcad.py) |

### DESIGN-EDGE-05. A radius that does not fit

| | |
| --- | --- |
| SolidCraft 0.77.0 | refuses it |
| MitCAD 0.98.0 | refuses most, but can make a wrong solid of a radius around a whole top |
| Choice | pass on the refusal of the program. **CBF adds this** in MitCAD: it compares the outer sizes before and after a fillet, and refuses a solid that became larger |
| Not chosen | calculating in CBF which radius fits; comparing the volume, because a fillet in an inside corner adds material |
| Known gap | a wrong solid of MitCAD that did not become larger is not noticed |
| Shown by | [PROBE-FILLET-01](../../probes/fillet_solidcraft.py), [PROBE-FILLET-02](../../probes/fillet_mitcad.py), [PROBE-FILLET-03](../../probes/fillet_size_mitcad.py) |

### DESIGN-EDGE-06. The inner rim of a hollow box

| | |
| --- | --- |
| SolidCraft 0.77.0 | the faces inside have names of their own |
| MitCAD 0.98.0 | the same |
| Choice | `inside` gives the faces inside, see [DESIGN-SHELL-03](shell.md#design-shell-03-the-faces-inside) |
| Shown by | [PROBE-SHELL-01](../../probes/hollow_box_solidcraft.py), [PROBE-SHELL-02](../../probes/hollow_box_mitcad.py) |

### DESIGN-EDGE-07. The faces of the shape that you work on

| | |
| --- | --- |
| SolidCraft 0.77.0 | not in the program; a face has a name that holds the number of its feature |
| MitCAD 0.98.0 | the same |
| Choice | `this.top` is the top of the shape before the dot. **CBF adds this**: it is that face before anything goes to a program |
| Not chosen | loose names such as `top`, because models use those for their own shapes; a function, as in `lambda case: case.top` |
| Shown by | [PROBE-EDGE-01](../../probes/edge_names_solidcraft.py), [PROBE-EDGE-03](../../probes/edge_makers_mitcad.py) |

### DESIGN-EDGE-08. A solid with many faces or edges

| | |
| --- | --- |
| SolidCraft 0.77.0, no probe | gives all faces and edges at once |
| MitCAD 0.98.0 | gives all at once, or a part when you ask for it. MitCAD 0.100.0 gives only the first 40 when you do not |
| Choice | CBF asks MitCAD for one part after another until it has them all. An answer that is not complete is an error |
| Not chosen | choosing from the first part, because the right edge can be in the next one |
| Shown by | [PROBE-EDGE-05](../../probes/many_edges_mitcad.py) |
