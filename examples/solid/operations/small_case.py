"""A case for a small board, with posts for its screws and a window for a plug.

---
api:
  - API-ANCHOR
  - API-AT
  - API-AXIS
  - API-BOX
  - API-CHAMFER
  - API-CIRCLE
  - API-CUT
  - API-EDGES-ALONG
  - API-EDGES-AROUND
  - API-EXTRUDE
  - API-FILLET
  - API-HOLE
  - API-JOIN
  - API-PROFILE-AT
  - API-SHELL
  - API-SKETCH
  - API-THIS
"""

from cbf import Anchor, Axis, Box, Circle, Edges, Sketch, this

body = Box(90, 60, 30, anchor=Anchor.BOTTOM).fillet(5, Edges.along(Axis.Z))
case = body.shell(2, open=this.top).chamfer(0.5, Edges.around(this.top))

corners = [(x, y) for x in (-34, 34) for y in (-19, 19)]
with Sketch(case.inside.bottom) as floor:
    for x, y in corners:
        Circle(d=7).at(x, y)
posts = floor.extrude(6).hole(this.top, d=2.5, at=corners, depth=5)

window = Box(20, 10, 8).at(y=-30, z=15)

model = case + posts - window
