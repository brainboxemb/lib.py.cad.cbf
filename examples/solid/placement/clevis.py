"""A clevis: one half with its mirror image, and a hole for the pin through both ears.

---
api:
  - API-AT
  - API-AXIS
  - API-BOX
  - API-CUT
  - API-CYLINDER
  - API-JOIN
  - API-MIRROR
  - API-PLANE
"""

from cbf import Axis, Box, Cylinder, Plane

base = Box(40, 30, 6).at(x=20)
ear = Box(6, 30, 27).at(x=11, z=16.5)
bolt = Cylinder(d=6, h=20).at(x=30)

half = base + ear - bolt
pin = Cylinder(d=8, h=40, axis=Axis.X).at(z=18)

model = half + half.mirror(Plane.YZ) - pin
