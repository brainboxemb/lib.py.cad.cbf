"""The openings of a mounting rail in a flat plate; the length decides how many fit.

---
api:
  - API-CIRCLE
  - API-EXTRUDE
  - API-LINEAR
  - API-PLANE
  - API-PROFILE-AT
  - API-PROFILE-CUT
  - API-PROFILE-PATTERN
  - API-RECTANGLE
  - API-SKETCH
"""

from cbf import Circle, Linear, Plane, Rectangle, Sketch

length, width = 250, 50
pitch, half_hole, half_slot = 50, 6.25, 5

with Sketch(Plane.XY) as section:
    hole = Circle(r=half_hole).at(x=-10, y=12.5)
    slot = Rectangle(25, 2 * half_slot).at(x=8, y=37.5)
    holes = hole.pattern(Linear(y=pitch, within=length - 12.5 - half_hole))
    slots = slot.pattern(Linear(y=2 * pitch, within=length - 37.5 - half_slot))
    Rectangle(width, length).at(y=length / 2) - holes - slots

model = section.extrude(2)
