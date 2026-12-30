"""A strip with a row of beveled holes, of which you can change the number.

---
api:
  - API-BOX
  - API-CHAMFER
  - API-AT
  - API-CUT
  - API-CYLINDER
  - API-EDGES-BETWEEN
  - API-LINEAR
  - API-PARAMETER
  - API-PATTERN
  - API-TYPE
"""

from cbf import Box, Cylinder, Edges, Linear, Parameter, Type

holes = Parameter(4, Type.COUNT)
pitch = Parameter(20)
length = Parameter(holes * pitch)

strip = Box(length, 20, 5)
hole = Cylinder(d=6, h=10).at(x=(pitch - length) / 2)
drilled = strip - hole
beveled = drilled.chamfer(1, Edges.between(strip.top, hole.side))

model = beveled.pattern([hole, beveled], Linear(holes, x=pitch))
