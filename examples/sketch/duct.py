"""A duct that goes from a wide opening to a small one, with a flange.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-CUT
  - API-HOLE
  - API-JOIN
  - API-LOFT
  - API-PLANE
  - API-PLANE-OFFSET
  - API-RECTANGLE
  - API-SKETCH
  - API-THIS
"""

from cbf import Anchor, Box, Plane, Rectangle, Sketch, this

wall = 2
height = 40


def sketch(z, length, width):
    with Sketch(Plane.XY.offset(z)) as drawing:
        Rectangle(length, width)
    return drawing


outside = sketch(0, 60, 40).loft(sketch(height, 30, 30))
inside = sketch(0, 60 - 2 * wall, 40 - 2 * wall).loft(
    sketch(height, 30 - 2 * wall, 30 - 2 * wall)
)

flange = Box(90, 50, 3, anchor=Anchor.TOP)
opening = Box(60 - 2 * wall, 40 - 2 * wall, 3, anchor=Anchor.TOP)
flange = flange.hole(this.top, d=4, at=[(-38, 0), (38, 0)])

model = flange - opening + (outside - inside)
