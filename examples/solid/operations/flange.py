"""A flange with a bore, and six bolt holes that are countersunk at once.

---
api:
  - API-CHAMFER
  - API-CIRCULAR
  - API-CUT
  - API-CYLINDER
  - API-EDGES-BETWEEN
  - API-MOVE
  - API-PATTERN
"""

from cbf import Circular, Cylinder, Edges

disc = Cylinder(d=100, h=12)
bore = Cylinder(d=40, h=20)
bolt = Cylinder(d=9, h=20).move(x=35)
bolts = bolt.pattern(Circular(6))

flange = disc - bore - bolts
model = flange.chamfer(2, Edges.between(disc.top, bolts.side))
