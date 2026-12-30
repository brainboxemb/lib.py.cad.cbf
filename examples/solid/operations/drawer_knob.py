"""An oval drawer knob: half a sphere that was made longer and flatter, on a foot.

---
api:
  - API-ANCHOR
  - API-AT
  - API-CYLINDER
  - API-JOIN
  - API-PLANE
  - API-SCALE
  - API-SPHERE
  - API-SPLIT
"""

from cbf import Anchor, Cylinder, Plane, Sphere

grip = Sphere(d=20).scale(x=2, z=0.8).split(Plane.XY).positive
foot = Cylinder(d=12, h=15, anchor=Anchor.BOTTOM)

model = foot + grip.at(z=15)
