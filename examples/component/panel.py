"""A panel with three knobs of one class, of which one has a wider bore.

---
api:
  - API-ANCHOR
  - API-BOX
  - API-COMPONENT
  - API-COMPONENT-AT
  - API-COMPONENT-CLASS
  - API-CUT
  - API-CYLINDER
"""

from cbf import Anchor, Box, Component, Cylinder, Solid, component


@component
class Knob(Solid):
    """A round knob that stands on the origin."""

    diameter = 30
    height = 16
    bore = 10

    def build(self):
        knob = Cylinder(d=self.diameter, h=self.height, anchor=Anchor.BOTTOM)
        return knob - Cylinder(d=self.bore, h=self.height, anchor=Anchor.BOTTOM)


with Component("Panel") as panel:
    with Component("Plate"):
        Box(160, 60, 6, anchor=Anchor.BOTTOM)
    Knob().at(x=-50, z=6)
    Knob().at(z=6)
    Knob(bore=12).at(x=50, z=6)

model = panel
