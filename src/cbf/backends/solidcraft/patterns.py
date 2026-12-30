"""How SolidCraft repeats bodies, and shapes on a sketch.

---
architecture: [ARCH-PATTERN-01]
probes: [PROBE-PATTERN-01, PROBE-PATTERN-03, PROBE-MIRROR-01, PROBE-MIRROR-03]
"""

from typing import Any

from cbf.backends.base import Command
from cbf.backends.parameters import direction_of
from cbf.backends.plan import (
    Again,
    Flip,
    Grid,
    Layout,
    Mirrored,
    Patterned,
    Place,
    Repeated,
    Ring,
    refuse_growing,
)
from cbf.ir.linked import size_of


def repeat(part: Patterned | Mirrored | Again, copied: dict[str, Any]) -> Command:
    """Repeat bodies or features. Every new body needs a name, also when it is left out.

    ---
    probes: [PROBE-PATTERN-01, PROBE-PATTERN-05]
    """
    layout = part.layout
    if "bodies" in copied or layout.skip:
        refuse_growing(layout, "a solid that is not cut away or joined", part.source)
    if isinstance(layout, Flip):
        name = "solid.mirror"
        plane = {"origin": list(layout.plane.origin), "normal": list(layout.normal)}
        params = {"plane": plane}
    elif isinstance(layout, Ring):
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
            params[f"dir{number}"] = direction_of(way.step, part.source)
            params[f"count{number}"] = way.count
            params[f"spacing{number}"] = size_of(way.step)
    params |= copied
    if layout.skip:
        # SolidCraft counts the first body as 1.
        params["skip"] = sorted(1 + number_of(layout, one) for one in layout.skip)
    return Command(name, params, source=part.source, layout=layout)


def repeat_drawing(part: Repeated, numbers: tuple[int, ...]) -> Command:
    """Repeat shapes on the open sketch; the builder fills in their curves."""
    layout = part.layout
    if isinstance(layout, Flip):
        name = "sketch.mirror"
        params = {"line": layout.sketch_axis}
    elif isinstance(layout, Ring):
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
            params[f"dir{number}"] = direction_of(way.step, part.source)[:2]
            params[f"count{number}"] = way.count
            params[f"spacing{number}"] = size_of(way.step)
    return Command(name, params, source=part.source, repeats=numbers)


def number_of(layout: Layout, place: Place) -> int:
    """Return the number of a copy; it is the other way around of place_of."""
    if len(place) == 2:
        first, second = place
        return first * int(layout.ways[1].count) + second
    return place[0]


def place_of(layout: Layout, number: int) -> Place:
    """Return the place of a copy; in a grid SolidCraft counts the last way first."""
    if isinstance(layout, Grid) and len(layout.ways) == 2:
        return divmod(number, int(layout.ways[1].count))
    return (number,)
