# Detailed design: combining solids

The ideas are in [cutting](../architecture/cutting.md), [combining](../architecture/combining.md) and [loose pieces](../architecture/pieces.md). [How to read this](README.md).

### DESIGN-COMBINE-01. Everything is cut at once

| | |
| --- | --- |
| SolidCraft 0.76.0 | a second cut misses a piece that got another name, without an error |
| MitCAD 0.98.0 | the same |
| Choice | `a - b - c` is one `combine` with two tools |
| Not chosen | one cut for each step, as in the model |
| Shown by | [PROBE-CUT-01](../../probes/cut_after_split_solidcraft.py), [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) |

### DESIGN-COMBINE-02. A cut that misses

| | |
| --- | --- |
| SolidCraft, no probe | accepts it |
| MitCAD 0.98.0 | a box that cuts directly is refused; a separate combine accepts it |
| Choice | the solid stays as it was. In MitCAD every tool is a body of its own. Why a miss gives no error was not written down |
| Shown by | [PROBE-CUT-02](../../probes/cut_that_misses_mitcad.py) |

### DESIGN-COMBINE-03. A join is one body

| | |
| --- | --- |
| SolidCraft 0.76.0 | native, with `touching=one_body` |
| MitCAD 0.98.0 | native, with `one_body` |
| Choice | one body, also when the solids do not touch |
| Not chosen | a body for each part; the next command would miss one |
| Shown by | [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-04. More than one intersection

| | |
| --- | --- |
| SolidCraft 0.76.0 | several tools count as one shape together |
| MitCAD 0.98.0 | the same |
| Choice | `a & b & c` is two commands; `a & (b + c)` is one |
| Not chosen | one command for both; it gives another solid |
| Shown by | [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-05. Going on after a solid fell apart

| | |
| --- | --- |
| SolidCraft 0.76.0 | uses only the piece that kept the name, without an error |
| MitCAD 0.98.0 | the same |
| Choice | **CBF adds this**: it joins the pieces to one body first. The design has one step more |
| Not chosen | going on with one piece; the model would be wrong |
| Shown by | [PROBE-SPLIT-01](../../probes/use_after_split_solidcraft.py), [PROBE-SPLIT-02](../../probes/use_after_split_mitcad.py) |

### DESIGN-COMBINE-06. A warning for loose pieces

| | |
| --- | --- |
| SolidCraft 0.76.0 | a cut makes a body of every piece when it splits something |
| MitCAD 0.98.0 | a cut always does; an intersection stays one body |
| Choice | a warning, and the model is still built. MitCAD gives no warning for an intersection |
| Not chosen | an error; pieces can be what the author wants |
| Shown by | [PROBE-PIECES-01](../../probes/cut_loose_pieces_solidcraft.py), [PROBE-PIECES-02](../../probes/cut_loose_pieces_mitcad.py), [PROBE-COMBINE-01](../../probes/combine_solidcraft.py), [PROBE-COMBINE-02](../../probes/combine_mitcad.py) |

### DESIGN-COMBINE-07. Keeping one side of a solid

| | |
| --- | --- |
| SolidCraft 0.76.0 | a split refuses a side of two pieces, and a plane that misses |
| MitCAD 0.98.0 | a split refuses a plane that misses |
| Choice | **Later**: see [splitting](../architecture/splitting.md) |
| Shown by | [PROBE-SPLIT-03](../../probes/split_side_solidcraft.py), [PROBE-SPLIT-04](../../probes/split_side_mitcad.py) |
