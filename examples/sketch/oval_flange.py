"""An oval flange for a pipe, with two holes for bolts.

---
api:
  - API-AXIS
  - API-CIRCLE
  - API-ELLIPSE
  - API-EXTRUDE
  - API-PLANE
  - API-PROFILE-AT
  - API-PROFILE-CUT
  - API-PROFILE-MIRROR
  - API-SKETCH
"""

from cbf import Axis, Circle, Ellipse, Plane, Sketch

with Sketch(Plane.XY) as section:
    bolt = Circle(d=8).at(x=32)
    Ellipse(90, 50) - Circle(d=30) - bolt - bolt.mirror(Axis.Y)

model = section.extrude(8)
