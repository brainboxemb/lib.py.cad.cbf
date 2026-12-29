"""A plate with two holes.

---
api: [API-BOX, API-CYLINDER, API-COPY, API-CUT, API-MOVE]
"""

from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=20)

model = plate - hole - hole.copy().move(x=15)
