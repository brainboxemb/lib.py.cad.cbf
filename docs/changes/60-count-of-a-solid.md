# A pattern repeats the feature

**Kind:** a wrong choice in the design of CBF, in both programs. This is a proposal. Nothing is built yet.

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

## Proposal

**A pattern of something that is cut or joined repeats that cut or join. Always, also with a plain number.** One rule is
easier to understand than a rule that depends on a parameter.

- One shape: CBF makes one direct cut or join, and repeats it.
- A tool of several shapes, `screw + sink`: one cut for each, repeated together.
- A hole with its chamfer or fillet: that is one feature, and it is repeated as one.

### How you write it

A hole with a chamfer is one feature. So you make it as one feature, and you repeat that one feature:

```python
plate = Box(100, 20, 10)
with Feature("hole") as hole:
    drill = Cylinder(d=6, h=20).at(x=-40)
    part = plate - drill
    part = part.chamfer(1, Edges.between(plate.top, drill.side))

model = part.pattern(hole, Linear(count, x=15))
```

First what you repeat, then how. CBPF has the same order: `plate.linear_pattern(hole, count=3, spacing=15)`.

A single cut or join needs no block. Then the tool itself says which feature you mean:

```python
hole = Cylinder(d=6, h=20).at(x=-40)
plate = plate - hole
model = plate.pattern(hole, Linear(count, x=15))
```

| | Now in CBF | Proposal | CBPF |
| --- | --- | --- | --- |
| One cut | `plate - hole.pattern(layout)` | the same, or `plate.pattern(hole, layout)` | `plate.linear_pattern(hole, ...)` |
| Hole with a chamfer | not possible | one `with Feature("hole") as hole:`, then `plate.pattern(hole, layout)` | `[hole, beveled]`, because a `with feature(...)` holds one step |

The rules of a block:

- It holds the steps that belong together, on one solid: cuts, joins, fillets and chamfers. The first one is a cut or a
  join. Anything else, or an empty block, gives an error.
- A fillet or chamfer in it is on an edge that the feature itself made. The edges of the plate are not part of a hole.
- The shapes for the tool may be made inside or before the block. They are not steps.
- The name is the name in the history of the CAD program. Two features of one solid cannot have the same name.
- You can only repeat a feature on a solid that has it.

`plate - hole.pattern(layout)` stays as the short form, so existing models keep working. It gives the same feature
pattern. `solid.pattern(layout)`, with only a layout, still means separate copies of the whole solid.

### The same feature for a mirror, and later for on and off

- **Mirror:** `plate.mirror(hole, Plane.YZ)` fits in the same way: first what, then where. A hole with a chamfer and a
  boss with a fillet were mirrored as features in both programs, and the volumes were right. `solid.mirror(plane)` stays
  the image of the whole solid.
- **On and off:** the block says which steps belong together, so they can also be switched off together. Both programs
  can switch off a step with a parameter. Switching off a whole block was not measured, and how you write it is not
  part of this proposal.

### When copies of bodies are still needed

- The copies are separate parts, or a shape on their own that you use later.
- An intersection with a pattern.
- In MitCAD: a tool that cannot be cut or joined directly, such as a tool that has a hole or a fillet itself. The post
  in `examples/solid/shapes/posts.py` is one. SolidCraft can repeat the combine. In MitCAD a plain number still works as
  now, and a count that follows stays refused, with a message that says so.

`skip` is no reason for bodies: both programs can leave out a place in a feature pattern.

### `holes.side` and `Edges.between`

- Both programs give the faces of a copy a name that contains the name of the first one: `F3:side:c1@F4.1` in SolidCraft
  and `F9:inst1(F3:side(c2))` in MitCAD. So `holes.side` can keep its meaning: that face on every copy. That CBF finds
  the rims with these names must still be shown by a probe.
- A chamfer after the pattern stays possible with a plain number. When the count follows, the list of rims does not
  grow. CBF then refuses it and says: put the chamfer in the `Feature` of the hole.

### What changes in existing models

- Nothing in the text of a model, and the volumes must stay the same.
- The history in the CAD program changes: a cut and a pattern of it, and no loose bodies and combine. This concerns
  `flange`, `countersunk_plate`, `star_knob` and `mft_top` in the examples, and `star_knob`, `mft_top` and `wall_hook` in
  the catalog.
- A later edit by hand in the CAD program that points at a copy can lose its face, because the names change.

### What it costs

This is more than a small repair. ARCH-PATTERN-01, DESIGN-PATTERN-01 and DESIGN-PARAMETER-04 change. ARCH-CUT-01 also
needs attention: it cuts everything at once, because a cut can split a solid, after which a second cut misses a piece.
Two cuts of which the first one splits the plate were not measured.

## Order of work

1. Probes in both programs for the table above, a grid, a circle, the names of the rims, and two cuts that split.
2. A cut or join of a pattern repeats the feature. The text of models stays the same, and a count can follow.
3. `plate.pattern(hole, layout)`, and `with Feature(...)` for a hole with its chamfer or fillet.
4. The same for a mirror.

## Ready when

- The example above, one with a revolve, and one with a chamfer are scenarios with 3, 6, 2 and 3 copies, measured in both
  programs.
- The models that are named above keep their volume in both programs.
- What stays refused has a message that tells what to do instead.
