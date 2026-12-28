"""A block with round corners and one smooth round along its whole top rim.

---
api: [API-BOX, API-AXIS, API-FILLET, API-EDGES-ALONG, API-EDGES-BETWEEN]
"""

from cbf import Axis, Box, Edges

body = Box(60, 40, 20)
case = body.fillet(8, Edges.along(body, Axis.Z))

model = case.fillet(3, Edges.between(case.side, case.top))
