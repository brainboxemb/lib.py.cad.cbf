"""Two ways to slide a clamp on a coupler, made from the same slide.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-COMPONENT
  - API-COMPONENT-AT
  - API-CUT
  - API-DOVETAIL
  - API-DOVETAIL-GROOVE
  - API-DOVETAIL-RAIL
  - API-JOIN
  - API-LINEAR
  - API-PATTERN
  - API-ROTATE
"""

from cbf import Anchor, Box, Component, Dovetail, Linear

slide = Dovetail(width=12, height=2, clearance=0.2, lip=0.8, radius=0.2)
two = Linear(2, y=40, centered=True)

with Component("Slides") as slides:
    # The rails are on the coupler, and the clamp slides over one.
    with Component("Tube") as tube:
        with Component("Coupler with rails"):
            Box(20, 80, 3, anchor=Anchor.TOP) + slide.rail(16).pattern(two)
        with Component("Clamp with groove") as clamp:
            block = Box(16, 16, 6, anchor=Anchor.TOP) - slide.groove(16)
            block.rotate(x=180)
        clamp.at(x=12, y=20)
    tube.at(x=-30)

    # The other way round: the clamp slides into the coupler.
    with Component("Tube receiver") as receiver:
        with Component("Coupler with grooves"):
            Box(20, 80, 5, anchor=Anchor.TOP) - slide.groove(20).pattern(two)
        with Component("Clamp with rail") as clamp:
            block = Box(16, 16, 4, anchor=Anchor.TOP) + slide.rail(16)
            block.rotate(x=180)
        clamp.at(x=-12, y=20)
    receiver.at(x=30)

model = slides
