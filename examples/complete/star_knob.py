"""A knob with six grips, turned from one outline; the CBPF catalog has it as star_knob.

---
api:
  - API-ANCHOR
  - API-AT
  - API-AXIS
  - API-CHAMFER
  - API-CUT
  - API-CYLINDER
  - API-EDGES-BETWEEN
  - API-FACE
  - API-FILLET
  - API-OUTLINE
  - API-OUTLINE-ARC-TO
  - API-OUTLINE-CLOSE
  - API-OUTLINE-RIGHT
  - API-OUTLINE-UP
  - API-PLANE
  - API-REVOLVE
  - API-SKETCH
"""

from math import cos, radians, sin, sqrt

from cbf import Anchor, Axis, Cylinder, Edges, Outline, Plane, Sketch

height, rim_height = 35, 16
head, stem = 27, 14  # radius
crown = 130  # radius of the round top


def drop(x):
    """Return how far the crown is below its middle."""
    return crown - sqrt(crown**2 - x**2)


shoulder_height = height - drop(head) - rim_height

with Sketch(Plane.XZ) as profile:
    (
        Outline(0, 0)
        .right(stem, name="base")
        .up(shoulder_height, name="stem")
        .right(head - stem, name="shoulder")
        .up(rim_height)
        .arc_to(0, height, through=(head / 2, height - drop(head / 2)))
        .close()
    )

knob = profile.revolve(Axis.Y)
under_head = Edges.between(knob.face("stem"), knob.face("shoulder"))
foot = Edges.between(knob.face("base"), knob.face("stem"))
model = knob.fillet(2, under_head).chamfer(1, foot)

for angle in range(30, 390, 60):
    x, y = 39 * cos(radians(angle)), 39 * sin(radians(angle))
    model -= Cylinder(r=17, h=40, anchor=Anchor.BOTTOM).at(x, y)

model -= Cylinder(d=10, h=20, anchor=Anchor.BOTTOM)
