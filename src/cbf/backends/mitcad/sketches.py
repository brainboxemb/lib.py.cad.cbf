"""How MitCAD draws a sketch and gives it a height.

---
architecture: [ARCH-SKETCH-01]
"""

from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.plan import Drawing, corners
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def extrude(drawing: Drawing) -> dict[str, Any]:
    """Give the last sketch a height; its areas are only known when it is drawn."""
    return {
        "type": "extrude",
        "profiles": "all",
        "extent": {"type": "distance", "distance": drawing.height},
        "flip": False,
    }


def sketch(drawing: Drawing, frame: Frame) -> dict[str, Any]:
    """Draw every shape of a drawing in one sketch."""
    entities: list[dict[str, Any]] = []
    for shape in drawing.shapes:
        entities += _outline(shape.solid, shape.frame, len(entities) + 1)
    directions = {
        "x_axis": list(frame.direction((1.0, 0.0, 0.0))),
        "y_axis": list(frame.direction((0.0, 1.0, 0.0))),
    }
    return {
        "type": "sketch",
        "plane": "xy",
        "frame": {"origin": list(frame.origin), **directions},
        "entities": entities,
        "constraints": [],
        "dimensions": [],
    }


@singledispatch
def _outline(shape: ir.Node, frame: Frame, first: int) -> list[dict[str, Any]]:
    """Draw one 2D shape; its points and curves are numbered from the first free one."""
    raise NotSupportedError(f"MitCAD cannot draw {type(shape).__name__} yet.")


@_outline.register
def _rectangle(shape: ir.Rectangle, frame, first) -> list[dict[str, Any]]:
    points = [f"p{first + index}" for index in range(4)]
    return [
        *(
            {"id": name, "type": "point", "at": list(corner)}
            for name, corner in zip(points, corners(shape, frame), strict=True)
        ),
        *(
            {
                "id": f"c{first + 4 + index}",
                "type": "line",
                "start": points[index],
                "end": points[(index + 1) % 4],
            }
            for index in range(4)
        ),
    ]


@_outline.register
def _circle(shape: ir.Circle, frame, first) -> list[dict[str, Any]]:
    center, circle = f"p{first}", f"c{first + 1}"
    radius = shape.diameter / 2
    return [
        {"id": center, "type": "point", "at": list(frame.origin[:2])},
        {"id": circle, "type": "circle", "center": center, "radius": radius},
    ]
