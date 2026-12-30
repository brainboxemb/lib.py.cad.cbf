"""A clamp for a tube, split in two halves that lie apart.

---
api:
  - API-AXIS
  - API-BOX
  - API-CUT
  - API-CYLINDER
  - API-HOLE
  - API-JOIN
  - API-MOVE
  - API-PLANE
  - API-SPLIT
  - API-THIS
"""

from cbf import Axis, Box, Cylinder, Plane, this

tube = Cylinder(d=20, h=60, axis=Axis.X)
clamp = Box(40, 50, 30).hole(this.top, d=5, at=[(0, 18), (0, -18)]) - tube

halves = clamp.split(Plane.XY)

model = halves.positive.move(z=20) + halves.negative
