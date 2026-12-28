"""A cube with round corners and three bores; the CBPF catalog has it as csg_cube.

---
api: [API-BOX, API-CYLINDER, API-SPHERE, API-AXIS, API-JOIN, API-CUT, API-INTERSECT]
"""

from cbf import Axis, Box, Cylinder, Sphere

size = 50

body = Sphere(r=size / 1.5) & Box(size, size, size)
bore_x = Cylinder(r=size / 3, h=size, axis=Axis.X)
bore_y = Cylinder(r=size / 3, h=size, axis=Axis.Y)
bore_z = Cylinder(r=size / 3, h=size, axis=Axis.Z)

model = body - (bore_x + bore_y + bore_z)
