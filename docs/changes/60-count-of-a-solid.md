# A pattern repeats steps of the timeline

**Kind:** a wrong choice in the design of CBF, in both programs.

**Agreed:** a feature is a step on the timeline. So you repeat one step, or a list of steps.

In CAD you cut a hole once, and you repeat that hole. The hole is a feature: a step in the history of the part. A
fillet or a chamfer on it can go along. CBF does something else for a solid: it makes separate copies of the tool, and
cuts them all away in one step. The volume is right, but the history is not what you would make yourself, and two
things that are normal in CAD are not possible.

## Smallest example

```python
from cbf import Box, Cylinder, Linear, Parameter, Type

count = Parameter(3, Type.COUNT)
holes = Cylinder(d=6, h=20).at(x=-40).pattern(Linear(count, x=15))

model = Box(100, 20, 10) - holes
```

By hand, the volume is `100*20*10 - count*pi*3**2*10`.

| count | Expected | CBF, both programs | CBPF, SolidCraft 0.77.0 |
| --- | --- | --- | --- |
| 3 | 19151.77 | **refused** | 19151.77 |
| 2 | 19434.51 | **refused** | 19434.51 |
| 6 | 18303.54 | **refused** | 18303.54 |

The two things that are not possible:

- The number of copies cannot follow a parameter. The cut has a list with the name of every copy, and that list does not
  grow.
- A fillet or a chamfer cannot be repeated together with its hole. You can only finish the rims after the pattern, and
  that is again a list of names.

## Where it is

ARCH-PATTERN-01 and DESIGN-PATTERN-01 say that a pattern repeats bodies. DESIGN-PATTERN-01 rejected repeating the cut,
because "CBF must know the history of a solid". DESIGN-PARAMETER-04 then refuses a count that follows. One exception
exists already: a cut through everything from a sketch is repeated as a feature (`backends/plan/openings.py`).

## What the programs can do

Measured in a plate of 200 x 40 x 10, with 3, 5, 2 and again 3 copies. The number was changed in the open design, and
every volume was compared with the volume by hand. For a fillet, one copy was measured and multiplied.

| What is repeated as a feature | SolidCraft 0.77.0 | MitCAD 0.98.0, `identical` |
| --- | --- | --- |
| extrude, as cut and as join | right | right |
| revolve, as cut and as join | right | right |
| cylinder of the program itself, as cut and as join | not measured | right |
| hole with a chamfer on the rim | right | right |
| hole with a fillet at the bottom | right | right |
| boss with a fillet at the foot | right | right |
| two cuts together, such as a hole and its countersink | right | right |
| a pattern of a pattern | right | right |
| one place left out, while the count changes | right | right |
| start with 1 copy | right | right |
| cuts that split the plate into pieces | right | right |
| a combine: a cut or a join with a separate body | right | **refused by MitCAD** |

- MitCAD also has `adjust`. It misses pieces when the plate is split, and a boss that is not on the plate. So CBF keeps
  `identical`, as DESIGN-THROUGH-04 already does.
- In SolidCraft, repeat only the combine. Repeating the tool together with the combine gives wrong volumes, without a
  message.
- Grids and circles were not measured here for these features. PROBE-PATTERN-05 and 06 measured the through cut.

MitCAD says: "a combine has no tool body to repeat". So CBF must cut directly with the shape, and not first make a
body. Both programs can do that for an extrude and a revolve.

## Solution

**A pattern of something that is cut or joined repeats that cut or join. Always, also with a plain number.** One rule is
easier to understand than a rule that depends on a parameter.

### How you write it

A hole with a chamfer is two steps. You make the first one, and you name both steps in a list:

```python
plate = Box(100, 20, 10)
hole = Cylinder(d=6, h=20).at(x=-40)
drilled = plate - hole
beveled = drilled.chamfer(1, Edges.between(plate.top, hole.side))

model = beveled.pattern([hole, beveled], Linear(count, x=15))
```

First what you repeat, then how. CBPF has the same order: `plate.linear_pattern([hole, beveled], count=3, spacing=15)`.
For one step you need no list: `drilled.pattern(hole, Linear(count, x=15))`.

- A cut or a join is named by its shape, `hole`, or by the solid after it, `drilled`. A fillet or a chamfer only has the
  solid after it.
- The first step is a cut or a join. The order in the list does not matter.
- The solid already has the first one. So the layout begins there: no `centered=True`, and the first place cannot be left
  out.
- You can only repeat a step that the solid has, and before you move the solid.
- `plate - hole.pattern(layout)` stays as the short form, and gives the same pattern in the CAD program.
- `solid.pattern(layout)`, with only a layout, still means copies of the whole solid.

A block `with Feature("hole") as hole:` was proposed too. It is not needed for this: a step is there already.

### When copies of bodies are still needed

- The copies are separate parts, or a shape on their own that you use later.
- An intersection with a pattern.
- In MitCAD: a tool that cannot be cut or joined directly, such as a tool that has a hole or a fillet itself. A plain
  number still works as now with `plate - tool.pattern(layout)`. A count that follows, or `plate.pattern(tool, layout)`,
  is refused with a message that says so.

### `hole.side` and `Edges.between`

- After the pattern, `hole.side` is that face on every copy, as `holes.side` already was.
- A chamfer after the pattern stays possible with a plain number. When the count follows, the list of rims does not grow.
  Then CBF refuses it. Until now that went wrong without a message for a cut through everything.

### What changes in existing models

- Nothing in the text of a model, and the volumes stay the same.
- The timeline in the CAD program changes: a cut and a pattern of it, and no loose bodies and combine.
- A later edit by hand in the CAD program that points at a copy can lose its face, because the names change.
- A fillet or chamfer on copies of which the count follows is an error, see above.

## Not in this change

- A mirror of steps, `plate.mirror(hole, Plane.YZ)`, and switching steps off with a parameter.
- MitCAD refuses a pattern of a cut of which the first one misses the solid. SolidCraft accepts it. CBF says so in its message.

## Ready when

- Scenarios change the count to 3, 6, 2 and 3 again for a cylinder, a revolve, a join and a hole with its chamfer, measured
  in both programs.
- Every example and every model of the catalog keeps its volume and its size in both programs.
- What stays refused has a message that tells what to do instead.
