"""A plate with a tilted hole.

---
api: [API-BOX, API-CYLINDER, API-CUT, API-ROTATE, API-AT]
"""

from cbf import Box, Cylinder

plate = Box(60, 40, 10)
hole = Cylinder(d=8, h=40)

model = plate - hole.rotate(y=30).at(x=10)
