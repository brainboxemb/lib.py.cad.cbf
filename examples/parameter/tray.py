"""A tray with its own parameters, which you can change when you open this file.

---
api: [API-ANCHOR, API-BOX, API-COMPONENT-CLASS, API-CUT, API-MOVE, API-PARAMETER]
"""

from cbf import Anchor, Box, Parameter, component


@component
class Tray:
    """A square tray that stands on the origin."""

    size = Parameter(60)
    wall = Parameter(3)

    def build(self):
        inside = self.size - 2 * self.wall
        block = Box(self.size, self.size, 20, anchor=Anchor.BOTTOM)
        space = Box(inside, inside, 20, anchor=Anchor.BOTTOM)
        return block - space.move(z=self.wall)


model = Tray()
