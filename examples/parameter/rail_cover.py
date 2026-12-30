"""A cover for a rail, of which the number of holes follows its length.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-CADMATH-FLOOR
  - API-CIRCLE
  - API-CUT
  - API-EXTRUDE
  - API-LINEAR
  - API-PARAMETER
  - API-PROFILE-PATTERN
  - API-SHELL
  - API-SKETCH
  - API-THIS
"""

from cbf import Anchor, Box, Circle, Linear, Parameter, Sketch, cadmath, this

length = Parameter(100)
width = Parameter(40)
wall = Parameter(3)
bolt = Parameter(4.5)
holes = Parameter(cadmath.floor((length - 20) / 25) + 1)

cover = Box(length, width, 20, anchor=Anchor.BOTTOM).shell(wall, open=this.bottom)
with Sketch(cover.top) as drill:
    Circle(d=bolt).pattern(Linear(holes, x=25, centered=True))

model = cover - drill.extrude(-wall)
