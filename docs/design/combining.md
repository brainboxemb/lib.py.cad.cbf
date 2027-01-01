# Detailed design: combining solids

The ideas are in [cutting](../architecture/cutting.md), [combining](../architecture/combining.md) and [loose pieces](../architecture/pieces.md). [How to read this](README.md).

### DESIGN-COMBINE-01. Cuts after a split

| | |
| --- | --- |
| SolidCraft 0.77.0 | a second cut misses a piece that got another name, without an error |
| MitCAD 0.98.0 | the same |
| Choice | from the cut that splits the solid, one `combine` with all shapes. **CBF adds this**: it takes that cut back first, with `timeline.delete` in SolidCraft and `undo` in MitCAD |
| Not chosen | joining the pieces before every next cut; the design gets more steps, and the warning about pieces would be about every cut |
| Shown by | [PROBE-CUT-01](../../probes/cut_after_split_solidcraft.py), [PROBE-CUT-03](../../probes/cut_taken_back_solidcraft.py), [PROBE-CUT-04](../../probes/cut_taken_back_mitcad.py), [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) |

### DESIGN-COMBINE-02. A cut that misses

| | |
| --- | --- |
| SolidCraft, no probe | accepts it |
| MitCAD 0.98.0 | a box that cuts directly is refused; a separate combine accepts it |
| Choice | the solid stays as it was. In MitCAD CBF then uses a body and a combine. Why a miss gives no error was not written down |
| Shown by | [PROBE-CUT-02](../../probes/cut_that_misses_mitcad.py) |

### DESIGN-COMBINE-03. A join is one body

| | |
| --- | --- |
| SolidCraft 0.77.0 | native, with `touching=one_body` |
| MitCAD 0.98.0 | native, with `one_body` |
| Choice | one body, also when the solids do not touch |
| Not chosen | a body for each part; the next command would miss one |
| Shown by | [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-04. More than one intersection

| | |
| --- | --- |
| SolidCraft 0.77.0 | several tools count as one shape together |
| MitCAD 0.98.0 | the same |
| Choice | `a & b & c` is two commands; `a & (b + c)` is one |
| Not chosen | one command for both; it gives another solid |
| Shown by | [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-05. Going on after a solid fell apart

| | |
| --- | --- |
| SolidCraft 0.77.0 | uses only the piece that kept the name, without an error |
| MitCAD 0.98.0 | the same |
| Choice | **CBF adds this**: it joins the pieces to one body first. The design has one step more |
| Not chosen | going on with one piece; the model would be wrong |
| Shown by | [PROBE-SPLIT-01](../../probes/use_after_split_solidcraft.py), [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) |

### DESIGN-COMBINE-06. A warning for loose pieces

| | |
| --- | --- |
| SolidCraft 0.77.0 | a cut makes a body of every piece when it splits something |
| MitCAD 0.98.0 | a cut always does; an intersection stays one body |
| Choice | a warning, and the model is still built. MitCAD gives no warning for an intersection |
| Not chosen | an error; pieces can be what the author wants |
| Shown by | [PROBE-PIECES-01](../../probes/cut_loose_pieces_solidcraft.py), [PROBE-PIECES-02](../../probes/cut_loose_pieces_mitcad.py), [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-07. Every cut is a step

| | |
| --- | --- |
| SolidCraft 0.77.0 | native: a basic shape, an extrude or a revolve cuts at once |
| MitCAD 0.98.0 | native: the same, when it hits something |
| Choice | `a - b - c` is two cuts, as you would make them. Cuts of which a size follows a parameter stay one combine, because another value can split the solid |
| Not chosen | one combine for everything, as before; and cuts apart with a parameter. SolidCraft then misses a piece without a message, and MitCAD refuses the new value |
| Shown by | [PROBE-CUT-01](../../probes/cut_after_split_solidcraft.py), [PROBE-CUT-02](../../probes/cut_that_misses_mitcad.py) |
