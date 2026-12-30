# A rail and a groove that fit: dovetail

## What it is for

The HUB75 edge and corner coupler hold a tube clamp that slides on. There are two versions, and it is not known yet
which one is best:

- *tube*: the coupler has rails, and the clamp has a groove
- *tube receiver*: the coupler has grooves, and the clamp has a rail

So the same slide must be easy to turn around. Now you draw both outlines point by point, and calculate the room
between them at every corner.

## How you write it

`Dovetail` describes the slide once. From it you make the rail and the groove:

```python
from cbf import Anchor, Box, Dovetail, Linear

slide = Dovetail(width=12, height=2, clearance=0.2, lip=0.8)
two = Linear(2, y=40, centered=True)

# tube
coupler = Box(20, 80, 3, anchor=Anchor.TOP) + slide.rail(16).pattern(two)
clamp = Box(16, 16, 6, anchor=Anchor.TOP) - slide.groove(16)

# tube receiver
coupler = Box(20, 80, 5, anchor=Anchor.TOP) - slide.groove(20).pattern(two)
clamp = Box(16, 16, 4, anchor=Anchor.TOP) + slide.rail(16)
```

| Size | What it is |
| --- | --- |
| `width` | the rail where it is widest |
| `height` | how far the rail stands out |
| `clearance` | the room between rail and groove, the same on every side. You always give it |
| `angle=45` | between the sloping side and the face that the rail stands on |
| `lip=0` | the straight edge at the wide side, so that it is not sharp |
| `neck=0` | the straight part at the foot |

- **The rail has exactly the sizes that you give. The groove is larger**, by `clearance` measured square to each side.
  So the clearance is in one place, also when the coupler and the clamp are in two files: put `slide` in a file that
  both import.
- `rail(length)` and `groove(length)` are solids like any other. You place, repeat, cut and join them.
- **The origin is on the face, in the middle of the length**, and the slide runs along x. The rail stands on the face.
  The groove goes down from it, so both go on the same place. On an upright face you rotate it:
  `slide.rail(16).rotate(x=-90, y=90)` stands out along y and slides along z.
- For a stop, make the groove shorter than the part and move it to one end.
- The faces have the names of a box: `left` and `right` are the ends and `side` is both flanks. A rail has a `top`,
  a groove a `bottom`.
- Every size can be a parameter, also the angle.

**Refused, with a message**: sizes that leave no foot, such as a width of 15 with a height of 8 under 45 degrees; a `lip`
and `neck` that together are not less than the height; a clearance below 0; and a `neck` that is there but too short for
the clearance. The groove turns a little lower than the rail, by `clearance * tan(45 - angle / 2)`. That is
0.08 for 0.2 under 45 degrees.

**Not part of it**

- A slide that gets narrower along its length, so that it wedges. BOSL2 has `taper`.
- Round corners in the outline. You can fillet the edges afterwards.
- A wide place in the middle of a groove to put the rail in. BOSL2 has `entry_slot_length`.
- A chamfer with two different distances, as on the end of the old rail. CBF has only equal ones.

## What the programs do

SolidCraft has no command for a dovetail. For both programs it is a sketch with an outline and an extrude, which CBF has
already. So nothing changes in the backends, and no probe is needed.

A trial with today's CBF gave the volume by hand in SolidCraft 0.77.0 and MitCAD 0.98.0:

| Model | By hand | Both programs |
| --- | --- | --- |
| rail 20 x 5, 30 long | 2250 | 2250 |
| groove for it with 0.2, in a block of 30 x 40 x 12 | 11942.953 | 11942.953 |
| the coupler with rails above | 5521.92 | 5521.92 |
| the clamp with a groove above | 1119.489 | 1119.489 |
| the coupler with grooves above | 6958.722 | 6958.722 |
| the clamp with a rail above | 1384.96 | 1384.96 |

- A rail in its groove touches it nowhere: both programs say that the two share nothing.
- With width, height, clearance and angle as parameters, nine changes in the open design, to and fro, each gave the volume
  by hand.

## Different from CBPF

CBPF has no dovetail. Its example and its couplers draw both outlines with their own numbers. That shows in the result:

| Pair | Room in CBPF | Here, with 0.2 |
| --- | --- | --- |
| tube receiver | 0.2 beside it, 0.25 below it, but only 0.14 on the sloping side | 0.2 everywhere |
| tube | 0.45 at the neck and 0.35 at the head; the sloping sides are not parallel | 0.2 everywhere |

The old rails can be made: `Dovetail(6.6, 1.7, lip=0.4, neck=0.3, angle=49.6, ...)` for tube, and
`Dovetail(12, 2.05, lip=0.8, neck=0.65, ...)` for the clamp of tube receiver. The old grooves get other sizes, because the
room is now equal. Neither pair was ever printed and tried, so 0.2 is a start and not a proven value.

**Not chosen**

- *`Dovetail(..., male=True)`, as BOSL2 does.* Then you write all sizes twice, and they can differ.
- *A clearance of 0 when you leave it out.* That gives parts that do not go together, and you see it only after printing.
- *The clearance half on the rail and half on the groove.* The rail then does not have the size that you wrote.
- *A shape for in a sketch.* The outline is square to the face that it stands on, so you would first make a plane.

## What it means for existing models

Nothing.

## Tests

- The volumes of the table above, and the size of the rail and the groove.
- A rail in its groove, with a clearance and without a lip or neck: they share nothing. With the rail made 0.21 larger on
  each side they do.
- Parameters changed to and fro in both programs, also the angle.
- A chamfer on the end of a rail that stands on a plate, chosen with `Edges.between`.
- Every refusal above.

## Ready when

- These tests pass in both programs, and the API definition, the guide and an example with both versions are there.
