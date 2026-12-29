"""A round foot with a wide post, made with the class of another model file.

---
api:
  - API-ANCHOR
  - API-AT
  - API-CHAMFER
  - API-CUT
  - API-CYLINDER
  - API-EDGES-BETWEEN
  - API-JOIN
  - API-SOLID
"""

import posts

from cbf import Anchor, Cylinder, Edges

post = posts.Post(height=30, diameter=24, bore=10).at(z=8)
post = post.chamfer(2, Edges.between(post.top, post.side))

foot = Cylinder(d=80, h=8, anchor=Anchor.BOTTOM)
foot -= Cylinder(d=10, h=8, anchor=Anchor.BOTTOM)

model = foot + post
