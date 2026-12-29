"""A block with round corners and one smooth round along its whole top rim.

---
api: [API-BOX, API-AXIS, API-FILLET, API-EDGES-ALONG, API-EDGES-BETWEEN, API-THIS]
"""

from cbf import Axis, Box, Edges, this

body = Box(60, 40, 20)
case = body.fillet(8, Edges.along(Axis.Z))

model = case.fillet(3, Edges.between(this.side, this.top))
