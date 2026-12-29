"""A plate with four posts for screws and a wide one, all made with one class.

---
api:
  - API-ANCHOR
  - API-AT
  - API-BOX
  - API-CHAMFER
  - API-CUT
  - API-CYLINDER
  - API-EDGES-BETWEEN
  - API-JOIN
  - API-PATTERN
  - API-RECTANGULAR
  - API-SOLID
  - API-THIS
"""

from cbf import Anchor, Box, Cylinder, Edges, Rectangular, Solid, this


class Post(Solid):
    """A round post with a hole for a screw. It stands on the origin."""

    height = 20
    diameter = 12
    bore = 5

    def build(self):
        post = Cylinder(d=self.diameter, h=self.height, anchor=Anchor.BOTTOM)
        self.top = post.top
        self.side = post.side
        return post - Cylinder(d=self.bore, h=self.height, anchor=Anchor.BOTTOM)


plate = Box(80, 50, 6, anchor=Anchor.BOTTOM)
corners = Post().at(z=6).pattern(Rectangular(2, 2, x=60, y=30, centered=True))
corners = corners.chamfer(1, Edges.between(this.top, this.side))

model = plate + corners + Post(height=10, diameter=20, bore=8).at(z=6)
