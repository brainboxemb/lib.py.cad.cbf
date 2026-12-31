# Parts that fit

Two parts of exactly the same size do not fit in each other. This page says how much room to give, and why there are two
kinds of it. How you write it is in the [modeling guide](modeling.md#correct-a-size-for-the-printer).

## Two kinds of room

| | Clearance | Compensation |
| --- | --- | --- |
| What it is | the room that the parts need to move, or to go together | what the printer makes too thick, or a hole too small |
| Would a perfect printer need it? | yes | no |
| Belongs to | the design | the printer, the material and its settings |
| When it changes | when the fit must be looser or tighter | with another printer or another material |
| In CBF | `clearance=` of a `Dovetail`, or a size that you make larger yourself | `Compensation` |

Keep them apart. With one number for both, you cannot see later how much room was meant, and another printer changes your
design.

## An example

A pin of 10 must turn in a hole, with 0.2 of room all around. The printer makes every wall 0.1 too thick.

| | Pin | Hole | Room for each side |
| --- | --- | --- | --- |
| What you want | 10 | 10.4 | 0.2 |
| In the model, with `Compensation(0.1)` | 9.8 | 10.6 | 0.4 |
| After printing | 10 | 10.4 | 0.2 |

```python
from cbf import Box, Compensation, Component, Cylinder, grow, shrink

PRINT = Compensation(0.1)
diameter = 10
clearance = 0.2

with Component("Hinge") as model:
    with Component("Pin"):
        Cylinder(d=shrink(diameter, PRINT), h=20)
    with Component("Plate"):
        Box(30, 30, 5) - Cylinder(d=grow(diameter + 2 * clearance, PRINT), h=6)
```

So first add the clearance, on one of the two parts. Then correct each part that you print. A bought part, such as a steel
rod, gets no compensation.

## Correct it in one place

Many slicers can move the walls too. They call it *XY compensation* or *horizontal expansion*. **Do not correct the same
thing in the model and in the slicer, because it counts double.** The parts then get too loose.

| | In the model | In the slicer |
| --- | --- | --- |
| What changes | only the sizes that you choose | every wall of the part, in the flat plane of the print |
| Upright, across the layers | also, when you choose such a size | no |
| What you see in the design | the size that goes to the printer | the size that you want |
| Good for | a few places that must fit | a printer that makes everything too thick |

The STEP file has the corrected sizes as well. For a part that is milled or bought, use the component without a
compensation.

## Find your values

1. Set the correction in the slicer to 0, or leave it as it always is and do not change it afterwards.
2. Print a block of 20 with a hole of 10, in the material and with the settings of the real part.
3. Measure both. Half of the difference is the compensation for one side: a block of 20.2 needs 0.1, and a hole of 9.7
   needs 0.15.
4. When they differ, make two: one for the outside and one for holes.
5. Then print a short piece of the real fit, with a few clearances beside each other, such as 0.1, 0.2 and 0.3. Take the
   one that feels right.

Put the compensation in one file, and import it in your models. With another printer you change only that file.

## Look out for

- **The direction of the print.** Across the layers a size goes in steps of one layer, and can need another value than in
  the flat plane.
- **The first layer** is often wider than the rest. Give the edge there a small chamfer, or let the slicer correct it.
- **A sloping wall.** Moving it by 0.1 square to the wall is not the same as making the width 0.2 smaller. `Dovetail`
  calculates that for you.
