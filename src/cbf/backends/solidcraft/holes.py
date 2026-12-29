"""How SolidCraft drills holes.

---
architecture: [ARCH-HOLE-01]
probes: [PROBE-HOLE-01, PROBE-HOLE-03, PROBE-THREAD-01]
"""

from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.plan import Drilled


def hole(part: Drilled, body: str, name: str) -> list[Command]:
    """Draw a point for every hole, and drill them with one command."""
    plane = {
        "origin": list(part.frame.origin),
        "x_dir": list(part.frame.direction((1.0, 0.0, 0.0))),
        "y_dir": list(part.frame.direction((0.0, 1.0, 0.0))),
    }
    params = {"sketch": name, "targets": [body]}
    if part.thread:
        params |= {"thread": part.thread.name, "modeled": part.thread.modeled}
    else:
        params["diameter"] = part.diameter
    if part.depth is not None:
        params["depth"] = part.depth
    return [
        Command("sketch.create", {"plane": plane, "name": name}),
        *(Command("sketch.point", {"point": list(point)}) for point in part.points),
        Command("sketch.finish", {}),
        Command("solid.hole", {**params, **_ends(part)}),
    ]


def _ends(part: Drilled) -> dict[str, Any]:
    """Describe the start and the bottom; the bottom is flat without a tip_angle."""
    tip = {"tip_angle": part.bottom.angle} if part.bottom else {}
    match part.head:
        case ir.Countersink(diameter, angle):
            sink = {"cs_diameter": diameter, "cs_angle": angle}
            return {"type": "countersink", **sink, **tip}
        case ir.Counterbore(diameter, depth):
            bore = {"cb_diameter": diameter, "cb_depth": depth}
            return {"type": "counterbore", **bore, **tip}
    return {"type": "drilled" if tip else "simple", **tip}
