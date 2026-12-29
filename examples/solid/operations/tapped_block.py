"""A block that you screw down through two holes, and that takes two bolts on top.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-COUNTERSINK
  - API-DRILL-POINT
  - API-HOLE
  - API-THREAD
"""

from cbf import Anchor, Box, Countersink, DrillPoint, Thread

block = Box(80, 30, 15, anchor=Anchor.BOTTOM)

screws = block.hole(block.top, d=4.5, at=[(-32, 0), (32, 0)], head=Countersink(9))

model = screws.hole(
    block.top, Thread("M6"), at=[(-12, 0), (12, 0)], depth=10, bottom=DrillPoint()
)
