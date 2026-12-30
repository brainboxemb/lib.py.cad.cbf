"""A plinth with sides that lean in, and a socket that gets wider to the top.

---
api:
  - API-ANCHOR
  - API-AT
  - API-BOX
  - API-CUT
  - API-CYLINDER
  - API-DRAFT
  - API-JOIN
  - API-TAPERED-BOX
"""

from cbf import Anchor, Box, Cylinder, TaperedBox

base = Box(60, 40, 6, anchor=Anchor.TOP)
body = TaperedBox(60, 40, 24, top_length=44, top_width=28, anchor=Anchor.BOTTOM)
socket = Cylinder(d=12, h=20, anchor=Anchor.BOTTOM).at(z=4)

model = (base + body - socket).draft(2, socket.side, fixed=socket.bottom)
