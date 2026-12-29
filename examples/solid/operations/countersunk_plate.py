"""A plate with a grid of holes. The countersink is a part of the outline of the hole.

---
api:
  - API-AXIS
  - API-BOX
  - API-CUT
  - API-OUTLINE
  - API-OUTLINE-CLOSE
  - API-OUTLINE-LEFT
  - API-OUTLINE-LINE-BY
  - API-OUTLINE-RIGHT
  - API-OUTLINE-UP
  - API-PATTERN
  - API-PLANE
  - API-RECTANGULAR
  - API-REVOLVE
  - API-SKETCH
"""

from cbf import Axis, Box, Outline, Plane, Rectangular, Sketch

plate = Box(160, 100, 18)

with Sketch(Plane.XZ) as half:
    Outline(0, -10).right(10).up(18).line_by(2, 2).left(12).close()

hole = half.revolve(Axis.Y)
holes = hole.pattern(Rectangular(3, 2, x=50, y=50, centered=True))

model = plate - holes
