"""How SolidCraft repeats bodies, and shapes on a sketch.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-01, PROBE-PATTERN-03]
"""

import math

from cbf.backends.base import Command
from cbf.backends.plan import Grid, Layout, Patterned, Place, Repeated, Ring


def repeat(part: Patterned, bodies: list[str], names: list[str]) -> Command:
    """Repeat the bodies of the base; every place after the first needs a name."""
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
    params |= {"bodies": bodies, "body_names": names}
    if layout.skip:
        # SolidCraft counts the first body as 1.
        params["skip"] = sorted(1 + number_of(layout, one) for one in layout.skip)
    return Command(name, params, source=part.source, layout=layout)


def repeat_drawing(part: Repeated, numbers: tuple[int, ...]) -> Command:
    """Repeat shapes on the open sketch; the builder fills in their curves."""
    layout = part.layout
    if isinstance(layout, Ring):
        name = "sketch.pattern.circular"
        params = {
            "center": list(layout.axis.origin[:2]),
            "count": layout.turn.count,
            "angle": layout.turn.angle,
        }
    else:
        name = "sketch.pattern.rectangular"
        params = {}
        for number, way in zip(("", "2"), layout.ways, strict=False):
            params[f"dir{number}"] = list(way.step[:2])
            params[f"count{number}"] = way.count
            params[f"spacing{number}"] = math.hypot(*way.step)
    return Command(name, params, source=part.source, repeats=numbers)


def leave_out(part: Repeated) -> list[Command]:
    """Turn copies on the sketch into construction lines, which make no solid.

    SolidCraft lets go of the whole pattern when a copy is deleted.

    ---
    probes: [PROBE-PATTERN-03]
    """
    if not part.layout.skip:
        return []
    numbers = sorted(number_of(part.layout, place) for place in part.layout.skip)
    params = {"value": True}
    return [
        Command("sketch.construction", params, source=part.source, omits=tuple(numbers))
    ]


def number_of(layout: Layout, place: Place) -> int:
    """Return the number of a copy; it is the other way around of place_of."""
    if len(place) == 2:
        first, second = place
        return first * layout.ways[1].count + second
    return place[0]


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid SolidCraft counts the last way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        return divmod(number, layout.ways[1].count)
    return (number,)
