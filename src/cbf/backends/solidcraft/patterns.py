"""How SolidCraft repeats bodies.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-01]
"""

import math

from cbf.backends.base import Command
from cbf.backends.plan import Grid, Layout, Patterned, Place, Ring


def repeat(part: Patterned, bodies: list[str], copies: list[str]) -> Command:
    """Repeat the bodies of the base; the copies get the names that we choose."""
    layout = part.layout
    if isinstance(layout, Ring):
        name = "solid.pattern.circular"
        axis = layout.axis
        params = {
            "axis": {
                "origin": list(axis.origin),
                "dir": list(axis.direction((0.0, 0.0, 1.0))),
            },
            "count": layout.turn.count,
            "angle": layout.turn.angle,
        }
    else:
        name = "solid.pattern.rectangular"
        params = {}
        for number, way in enumerate(layout.ways, 1):
            params[f"dir{number}"] = list(way.step)
            params[f"count{number}"] = way.count
            params[f"spacing{number}"] = math.hypot(*way.step)
    params |= {"bodies": bodies, "body_names": copies}
    return Command(name, params, source=part.source, layout=layout)


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid SolidCraft counts the last way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        return divmod(number, layout.ways[1].count)
    return (number,)
