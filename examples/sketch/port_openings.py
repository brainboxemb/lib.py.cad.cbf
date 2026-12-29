"""A case with openings for its connectors, drawn on the front.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-CIRCLE
  - API-CUT
  - API-EXTRUDE
  - API-PROFILE-AT
  - API-RECTANGLE
  - API-SKETCH
"""

from cbf import Anchor, Box, Circle, Rectangle, Sketch

case = Box(95, 66, 24, anchor=Anchor.BOTTOM)

with Sketch(case.front) as ports:
    Rectangle(10, 4).at(x=-31, y=9.5)
    Rectangle(16, 7).at(x=-10, y=11)
    Circle(d=7).at(x=12, y=11)

model = case - ports.extrude(-8)
