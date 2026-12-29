"""How SolidCraft draws a sketch and gives it a height.

---
architecture: [ARCH-SKETCH-01]
probes: [PROBE-SKETCH-03]
"""

from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.plan import Drawing, corners
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def extrude(
    drawing: Drawing, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Draw every shape in one sketch, and extrude all areas together."""
    plane = {
        "origin": list(frame.origin),
        "x_dir": list(frame.direction((1.0, 0.0, 0.0))),
        "y_dir": list(frame.direction((0.0, 1.0, 0.0))),
    }
    one_body = {"touching": "one_body"} if body else {}
    params = {"distance": drawing.height, "profiles": "all", **result, **one_body}
    return [
        Command("sketch.create", {"plane": plane}),
        *(_outline(shape.solid, shape.frame) for shape in drawing.shapes),
        Command("sketch.finish", {}),
        Command("solid.extrude", params),
    ]


@singledispatch
def _outline(shape: ir.Node, frame: Frame) -> Command:
    """Draw one 2D shape on the open sketch."""
    raise NotSupportedError(f"SolidCraft cannot draw {type(shape).__name__} yet.")


@_outline.register
def _rectangle(shape: ir.Rectangle, frame) -> Command:
    points = [list(point) for point in corners(shape, frame)]
    return Command("sketch.line", {"points": points, "closed": True})


@_outline.register
def _circle(shape: ir.Circle, frame) -> Command:
    center = {"center": list(frame.origin[:2]), "diameter": shape.diameter}
    return Command("sketch.circle.center", center)
