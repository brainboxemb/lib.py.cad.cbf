"""A plate for a small motor: a seat for its bearing, and holes for screws.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-COUNTERBORE
  - API-COUNTERSINK
  - API-HOLE
  - API-THIS
"""

from cbf import Anchor, Box, Counterbore, Countersink, this

plate = Box(60, 60, 10, anchor=Anchor.BOTTOM)
corners = [(x, y) for x in (-22, 22) for y in (-22, 22)]

seat = plate.hole(this.top, d=14, head=Counterbore(22, depth=5))
screws = seat.hole(this.top, d=4.5, at=corners, head=Countersink(9))

model = screws.hole(this.front, d=3, at=[(-15, 5), (15, 5)], depth=8)
