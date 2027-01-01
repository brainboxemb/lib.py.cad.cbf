"""A mounting plate with two rows of screw holes, made from one hole with its rim.

---
api:
  - API-BOX
  - API-CHAMFER-STEP
  - API-COUNTERSINK
  - API-EDGES-BETWEEN
  - API-HOLE-STEP
  - API-JOIN
  - API-LINEAR
  - API-MIRROR
  - API-PATTERN
  - API-PLANE
  - API-THIS
"""

from cbf import Box, Chamfer, Countersink, Edges, Hole, Linear, Plane, this

plate = Box(160, 60, 8)

hole = Hole(this.top, d=5, at=(-60, -20), head=Countersink(10))
rim = Chamfer(0.5, Edges.between(this.bottom, hole.side))

first = plate + hole + rim
row = first.pattern([hole, rim], Linear(4, x=40))

model = row.mirror(row, Plane.XZ)
