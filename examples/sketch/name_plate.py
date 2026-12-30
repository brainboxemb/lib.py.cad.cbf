"""A name plate with raised letters and an engraved number.

---
api:
  - API-ALIGN
  - API-BOX
  - API-CUT
  - API-EXTRUDE
  - API-JOIN
  - API-PROFILE-AT
  - API-SKETCH
  - API-TEXT
"""

from cbf import Align, Box, Sketch, Text

plate = Box(80, 30, 4)

with Sketch(plate.top) as name:
    Text("TILE", height=10).at(y=5)

with Sketch(plate.top) as number:
    Text("#1", height=6, align=Align.LEFT).at(x=-35, y=-8)

model = plate + name.extrude(1) - number.extrude(-1)
