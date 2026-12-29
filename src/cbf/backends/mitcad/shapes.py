"""How MitCAD makes each basic shape.

MitCAD places a shape on a plane, and that plane may have any direction. So every basic
shape fits in one command.

---
architecture: [ARCH-PLAN-01]
probes: [PROBE-PLACE-02, PROBE-CONE-01]
"""

from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def _plane(frame: Frame, bottom: float) -> dict[str, list[float]]:
    """Return the plane on which a shape stands."""
    return {
        "origin": list(frame.point((0.0, 0.0, bottom))),
        "normal": list(frame.direction((0.0, 0.0, 1.0))),
        "x_axis": list(frame.direction((1.0, 0.0, 0.0))),
    }


@singledispatch
def shape(solid: ir.Node, frame: Frame) -> dict[str, Any]:
    """Describe one basic shape in its final position."""
    raise NotSupportedError(f"MitCAD cannot build {type(solid).__name__} yet.")


@shape.register
def _box(solid: ir.Box, frame) -> dict[str, Any]:
    return {
        "type": "box",
        "plane": _plane(frame, -solid.height / 2),
        "corner": [-solid.length / 2, -solid.width / 2],
        "length": solid.length,
        "width": solid.width,
        "height": solid.height,
        "symmetric": False,
    }


@shape.register
def _cylinder(solid: ir.Cylinder, frame) -> dict[str, Any]:
    return {
        "type": "cylinder",
        "plane": _plane(frame, -solid.height / 2),
        "center": [0.0, 0.0],
        "diameter": solid.diameter,
        "height": solid.height,
        "symmetric": False,
    }


@shape.register
def _cone(solid: ir.Cone, frame) -> dict[str, Any]:
    if solid.diameter == solid.top_diameter:  # MitCAD refuses it as a cone.
        return _cylinder(ir.Cylinder(solid.diameter, solid.height), frame)
    return {
        "type": "cone",
        "plane": _plane(frame, -solid.height / 2),
        "center": [0.0, 0.0],
        "radius": solid.diameter / 2,
        "top_radius": solid.top_diameter / 2,
        "height": solid.height,
        "symmetric": False,
    }


@shape.register
def _sphere(solid: ir.Sphere, frame) -> dict[str, Any]:
    return {
        "type": "sphere",
        "plane": _plane(frame, 0.0),
        "center": [0.0, 0.0],
        "diameter": solid.diameter,
    }


@shape.register
def _torus(solid: ir.Torus, frame) -> dict[str, Any]:
    return {
        "type": "torus",
        "plane": _plane(frame, 0.0),
        "center": [0.0, 0.0],
        "diameter": solid.major * 2,
        "section_diameter": solid.minor * 2,
        "position": "on_center",
    }
