"""A plate that stands up, with a hole and a round bite out of its edge.

---
api:
  - API-CIRCLE
  - API-EXTRUDE
  - API-PLANE
  - API-PROFILE-AT
  - API-PROFILE-CUT
  - API-RECTANGLE
  - API-SKETCH
"""

from cbf import Circle, Plane, Rectangle, Sketch

with Sketch(Plane.XZ) as front:
    plate = Rectangle(60, 40)
    hole = Circle(d=10).at(x=-15)
    bite = Circle(d=20).at(x=30)
    plate - hole - bite

model = front.extrude(8)
