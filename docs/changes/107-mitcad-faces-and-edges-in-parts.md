# MitCAD 0.100.0 gives the faces and edges of a large solid in parts

**Kind:** a mistake in CBF, in MitCAD 0.100.0. You get an error for a model that is right:
`string indices must be integers, not 'str'`. MitCAD 0.98.0 and SolidCraft are fine.

## Smallest example

```python
from cbf import Axis, Box, Cylinder, Edges, Rectangular

holes = Cylinder(d=4, h=30).pattern(Rectangular(4, 3, x=10, y=10, centered=True))
plate = Box(50, 40, 5)
model = (plate - holes).fillet(2, Edges.along(Axis.Z, of=plate))
```

This plate has 48 edges. With 8 by 8 holes in a plate of 90 by 90 it has 70 faces as well.

## Expected and measured

| Plate | By hand | MitCAD 0.98.0 | MitCAD 0.100.0 |
| --- | --- | --- | --- |
| 4 by 3 holes | `50*40*5 - 12*pi*2**2*5 - (4-pi)*2**2*5 = 9228.850` | 9228.850 | refused |
| 8 by 8 holes | `90*90*5 - 64*pi*2**2*5 - (4-pi)*2**2*5 = 36461.593` | 36461.593 | refused |

Of our own 740 scenarios with measurements, 13 fail in MitCAD 0.100.0. All pass in 0.98.0.

## Where it is, and why

CBF asks MitCAD for all `faces` and all `edges` of a body, and expects a list. MitCAD 0.100.0 still gives a list up to 40.
Above that it gives an object with the first 40, the total, and the advice to ask on with `offset` and `limit`. CBF reads
the names of the parts of that object as if they were edges.

This touches every place that looks at a body: `_look_at` and `face_names` in `src/cbf/backends/mitcad/edges.py`, for
fillet, chamfer, shell, draft and holes, and `refuse_broken_wall` in `src/cbf/backends/mitcad/walls.py`.

The issue names only the edges. With only those repaired, 6 of the 13 scenarios still fail, on the faces.

I asked both versions the other questions of CBF as well, with up to 780 edges, 100 areas, 60 bodies and 60 components.
Those answers are still complete.

## Which test missed it

None. The scenarios find it, but GitHub measures with MitCAD 0.98.0.

## Solution

One function in `Design` asks for the faces or edges of a body, always with `offset` and `limit`, until it has the total.
MitCAD 0.98.0 knows both and answers in the same form, so there is one way for both versions. An answer that is not complete
becomes an error, so CBF never chooses from a part of the edges.

Nothing changes in how you write a model, in its shape, or in MitCAD 0.98.0.

**Not chosen**

- *First ask as before, and only ask on after an object.* Then there are two forms to read and test, for nothing.
- *Measure with MitCAD 0.100.0 on GitHub.* That needs a released image. It is a separate step.

## Ready when

- Both plates above measure their volume by hand in MitCAD 0.98.0 and 0.100.0.
- All scenarios with measurements pass in both versions.
- A probe shows that MitCAD gives the faces and edges in parts when CBF asks for that.
- Unit tests check that every part is read, and that an incomplete answer is an error.
