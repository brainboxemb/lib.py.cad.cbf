"""A panel with a row of slots and four holes, drawn in one sketch.

---
api:
  - API-CIRCLE
  - API-EXTRUDE
  - API-LINEAR
  - API-PLANE
  - API-PROFILE-CUT
  - API-PROFILE-PATTERN
  - API-RECTANGLE
  - API-RECTANGULAR
  - API-SKETCH
"""

from cbf import Circle, Linear, Plane, Rectangle, Rectangular, Sketch

with Sketch(Plane.XY) as section:
    slots = Rectangle(60, 4).pattern(Linear(5, y=8, centered=True))
    holes = Circle(d=4).pattern(Rectangular(2, 2, x=88, y=48, centered=True))
    Rectangle(100, 60) - slots - holes

model = section.extrude(3)
