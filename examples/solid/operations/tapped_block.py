"""A block that you screw down through two holes, and that takes two bolts on top.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-COUNTERSINK
  - API-DRILL-POINT
  - API-HOLE
  - API-THIS
  - API-THREAD
differs:
  volume: 13.814778
  reason: >-
    The model asks for M6, and each program chooses the bore for it. SolidCraft drills
    5 mm, the usual drill. MitCAD drills 4.917 mm, the smallest diameter of the thread.
"""

from cbf import Anchor, Box, Countersink, DrillPoint, Thread, this

block = Box(80, 30, 15, anchor=Anchor.BOTTOM)

screws = block.hole(this.top, d=4.5, at=[(-32, 0), (32, 0)], head=Countersink(9))

model = screws.hole(
    this.top, Thread("M6"), at=[(-12, 0), (12, 0)], depth=10, bottom=DrillPoint()
)
