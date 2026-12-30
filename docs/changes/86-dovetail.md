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

slide = Dovetail(width=12, height=2, clearance=0.2, lip=0.8, radius=0.2)
two = Linear(2, y=40, centered=True)

# tube
coupler = Box(20, 80, 3, anchor=Anchor.TOP) + slide.rail(16, lead=0.3).pattern(two)
clamp = Box(16, 16, 6, anchor=Anchor.TOP) - slide.groove(16)

# tube receiver
coupler = Box(20, 80, 5, anchor=Anchor.TOP) - slide.groove(20).pattern(two)
clamp = Box(16, 16, 4, anchor=Anchor.TOP) + slide.rail(16, lead=0.3)
```

What rail and groove share is in `Dovetail`:

| Size | What it is |
| --- | --- |
| `width` | the rail where it is widest, halfway its length |
| `height` | how far the rail stands out |
| `clearance` | the room between rail and groove. You always give it |
| `angle=45` | between the sloping side and the face that the rail stands on |
| `lip=0` | the straight edge at the wide side |
| `neck=0` | the straight part at the foot |
| `radius=0` | makes every corner of the outline round, also at the foot |
| `chamfer=0` | cuts every corner off instead. Give one of the two |
| `taper=0` | the angle of each side along the length, so that the slide gets narrower and wedges |

What only one of them has is in the method:

| You write | You get |
| --- | --- |
| `slide.rail(16)` | a rail of 16 long |
| `slide.rail(16, lead=0.3)` | its right end gets narrower and lower over the last 0.3, so that it finds the groove |
| `slide.groove(16)` | the groove, to cut away |
| `slide.groove(16, lead=0.3)` | its left end, where the rail comes in, gets wider and deeper |
| `slide.groove(16, entry=17)` | a pocket of 17 long before the left end, to put the rail in from above |

So a few sizes make very different slides: a sharp one, a print with round corners, and with `angle=75` and a large radius
one like a piece of a puzzle. For a row of tails you use `pattern`.

- **The rail has exactly the sizes that you give. The groove is larger**, by `clearance` measured square to each side. So
  the clearance is in one place, also when the coupler and the clamp are in two files: put `slide` in a file that both
  import.
- **Round corners fit too.** Where the rail is round with 0.2, the groove around it is round with 0.4, so the room stays
  the same. At the foot both have the same radius, because the two faces touch there.
- `rail(...)` and `groove(...)` are solids like any other. You place, repeat, cut and join them.
- **The origin is on the face, in the middle of the length**, without the pocket, and the slide runs along x. The rail
  stands on the face. The groove goes down from it, so both go on the same place. On an upright face you rotate it:
  `slide.rail(16).rotate(x=-90, y=90)` stands out along y and slides along z.
- With a taper the right end is the narrow one. The rail goes on until it wedges: about `clearance / tan(taper)` further,
  which is 3.8 for 0.2 and 3 degrees. For a wedge you choose a small clearance.
- For a stop, make the groove shorter than the part and move it to one end.
- The faces have the names of a box: `left` and `right` are the ends and `side` is both flanks. A rail has a `top`,
  a groove a `bottom`.
- Every size can be a parameter, also the angles. Only 0 is fixed: a corner that is sharp in the file stays sharp.

**Refused, with a message that says what fits**: sizes that leave no foot, such as a width of 15 with a height of 8 under
45 degrees; a `lip` and `neck` that together are not less than the height; a `radius`, `chamfer` or `lead` for which a
straight part is too short; a `neck` too short for the clearance; both `radius` and `chamfer`; and a clearance below 0.

**Not part of it**

- `back_width` and `slope` of BOSL2. They are other ways to write `taper` and `angle`.
- Another radius for each corner.
- A click or a lock at the end.

## What the programs do

SolidCraft has no command for a dovetail. For both programs it is a sketch with an outline and an extrude, or a loft when
it gets narrower. CBF has these already, so nothing changes in the backends.

A trial with today's CBF gave the same volumes in SolidCraft 0.77.0 and MitCAD 0.98.0 as a calculation that does not use
the code of the trial. Each rail is 30 long on a plate of 30 x 40 x 3, and each groove is in a block of 30 x 40 x 12, with
a clearance of 0.2:

| Slide | Plate with rail | Block with groove |
| --- | --- | --- |
| 20 x 5, sharp | 5850.00 | 11940.55 |
| the same with `radius=0.5` | 5850.00 | 11958.35 |
| the same with `chamfer=0.5` | 5850.00 | 11950.55 |
| 12 x 2.05, `lip=0.8`, `neck=0.65`, `radius=0.2` | 4303.95 | 13595.92 |
| 15 x 8, `angle=75`, `radius=1.5` | 6685.54 | 11137.13 |

- The first two rails are equal because the foot gets as much as the edge loses.
- With `taper=3` the volumes stay the same, because the width is that of the middle. So a test must also measure one half:
  that is right too, with 3, 1, 5 and 3 degrees again.
- A rail in its groove shares nothing with it, in both programs: round, cut off, and with a taper of 3 degrees. That one
  can go 3.6 further, and touches at 4.0, as calculated.
- With width, height, clearance, angle, radius and taper as parameters, every change in the open design, to and fro, gave
  the calculated volume. The round corner that turns over ([#58](https://github.com/brainboxemb/lib.py.cad.cbf/issues/58))
  did not happen here, but it stays a reason to test this.
- **`lead` must be made here.** A chamfer afterwards on the end of a round rail is refused by MitCAD, and in a round groove
  by both programs.

## Different from CBPF

CBPF has no dovetail. Its example and its couplers draw both outlines with their own numbers. That shows in the result:

| Pair | Room in CBPF | Here, with 0.2 |
| --- | --- | --- |
| tube receiver | 0.2 beside it, 0.25 below it, but only 0.14 on the sloping side | 0.2 everywhere |
| tube | 0.45 at the neck and 0.35 at the head; the sloping sides are not parallel | 0.2 everywhere |

The outlines of the old rails can be made, with `width=6.6, height=1.7, lip=0.4, neck=0.3, angle=49.6` for tube and
`width=12, height=2.05, lip=0.8, neck=0.65` for the clamp of tube receiver. The old grooves get other sizes, because the
room is now equal. Their fit was never tested, so 0.2 is a start and not a proven value.

## Compared with BOSL2

| BOSL2 | Here |
| --- | --- |
| `dovetail("male", ...)` and `dovetail("female", ...)`, each with all sizes | one `Dovetail`, so the sizes cannot differ |
| `$slop` for the clearance, 0 when you forget it | `clearance`, which you always give |
| `radius` or `chamfer` on the edges that stand out, `round=True` for all corners | always all corners |
| `taper` or `back_width`, `angle` or `slope` | `taper` and `angle`, which here is measured from the face |
| `entry_slot_length` | `entry` |
| no straight edge, no neck, no lead | `lip`, `neck` and `lead`, which the clamps use |

**Not chosen**

- *The clearance half on the rail and half on the groove.* The rail then does not have the size that you wrote.
- *Round only the edges that stand out.* The rail is then weakest at its sharp foot, and the room in the corners differs.
- *A shape for in a sketch.* The outline is square to the face that it stands on, so you would first make a plane.

## What it means for existing models

Nothing.

## Tests

- The volumes of the table above, and of a slide with `lead` and with `entry`, calculated by hand.
- One half of a slide with a taper.
- A rail in its groove for every kind of corner: they share nothing. Moved further than the clearance they do.
- Parameters changed to and fro in both programs, also the angles and the radius.
- Every refusal above.

## Ready when

- These tests pass in both programs, and the API definition, the guide and an example with both versions are there.
