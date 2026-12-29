"""A plate with round corners, two slots to adjust it, and a hole that holds an M8 nut.

---
api:
  - API-AXIS
  - API-EXTRUDE
  - API-PLANE
  - API-POLYGON
  - API-PROFILE-AT
  - API-PROFILE-CUT
  - API-PROFILE-MIRROR
  - API-PROFILE-ROTATE
  - API-RECTANGLE
  - API-SKETCH
  - API-SLOT
"""

from cbf import Axis, Plane, Rectangle, RegularPolygon, Sketch, Slot

with Sketch(Plane.XY) as section:
    slot = Slot(18, 6).at(x=28).rotate(90)
    nut = RegularPolygon(6, across_flats=13)
    Rectangle(80, 40, radius=6) - nut - slot - slot.mirror(Axis.Y)

model = section.extrude(6)
