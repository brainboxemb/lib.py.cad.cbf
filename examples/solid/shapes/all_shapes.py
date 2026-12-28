"""Every basic shape, standing next to each other on the XY plane.

---
api:
  - API-BOX
  - API-CYLINDER
  - API-CONE
  - API-SPHERE
  - API-TORUS
  - API-ANCHOR
  - API-AT
  - API-JOIN
"""

from cbf import Anchor, Box, Cone, Cylinder, Sphere, Torus

on_plane = Anchor.BOTTOM

model = (
    Box(20, 20, 20, anchor=on_plane).at(x=-60)
    + Cylinder(d=20, h=20, anchor=on_plane).at(x=-30)
    + Cone(d=20, top_d=10, h=20, anchor=on_plane)
    + Sphere(d=20, anchor=on_plane).at(x=30)
    + Torus(major=10, minor=4, anchor=on_plane).at(x=65)
)
