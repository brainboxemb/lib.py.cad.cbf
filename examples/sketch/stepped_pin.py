"""A pin with a round head, turned from one outline.

---
api:
  - API-AXIS
  - API-CHAMFER
  - API-EDGES-BETWEEN
  - API-OUTLINE
  - API-OUTLINE-CLOSE
  - API-OUTLINE-LEFT
  - API-OUTLINE-RIGHT
  - API-OUTLINE-UP
  - API-PLANE
  - API-REVOLVE
  - API-SKETCH
  - API-THIS
"""

from cbf import Axis, Edges, Outline, Plane, Sketch, this

with Sketch(Plane.XZ) as half:
    (
        Outline(0, 0)
        .right(5, name="end")
        .up(20, name="shaft")
        .right(4)
        .up(6, radius=3)
        .left(9)
        .close()
    )

pin = half.revolve(Axis.Y)
model = pin.chamfer(1, Edges.between(this.face("end"), this.face("shaft")))
