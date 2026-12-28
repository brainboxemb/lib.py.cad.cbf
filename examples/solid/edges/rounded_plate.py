"""A plate with round corners, a round rim on its hole and a chamfer below.

---
api:
  - API-BOX
  - API-CYLINDER
  - API-AXIS
  - API-CUT
  - API-FILLET
  - API-CHAMFER
  - API-EDGES-ALONG
  - API-EDGES-AROUND
  - API-EDGES-BETWEEN
"""

from cbf import Axis, Box, Cylinder, Edges

plate = Box(60, 40, 10)
hole = Cylinder(d=16, h=20)

rounded = plate.fillet(6, Edges.along(plate, Axis.Z))
drilled = rounded - hole
smooth = drilled.fillet(2, Edges.between(plate.top, hole.side))

model = smooth.chamfer(1, Edges.around(plate.bottom))
