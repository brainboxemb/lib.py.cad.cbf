"""Write MitCAD commands for a placed model.

MitCAD places a shape on a plane, and that plane may have any direction. So
every basic shape fits in one command. A cut is always a separate combine,
because MitCAD refuses a shape that cuts directly and happens to miss.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01, ARCH-EDGE-01]
probes:
  - PROBE-PLACE-02
  - PROBE-CUT-02
  - PROBE-COMBINE-02
  - PROBE-CONE-01
  - PROBE-SPLIT-02
  - PROBE-FILLET-02
"""

from functools import singledispatch
from itertools import count
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.edges import Search, search
from cbf.backends.frame import Frame
from cbf.backends.plan import Finished, Part, Placed, PlacedFace
from cbf.errors import NotSupportedError
from cbf.ir import Source

_BOX_SIDES = {
    "top": "top",
    "bottom": "bottom",
    "front": "side0",
    "right": "side1",
    "back": "side2",
    "left": "side3",
}


def translate(part: Part) -> list[Command]:
    """Return the commands that build one body from a placed model."""
    commands: list[Command] = []
    _build(part, commands, count(1), {})
    return commands


def _build(
    part: Part,
    commands: list[Command],
    numbers: count,
    features: dict[Placed, str],
    is_used: bool = False,
) -> str:
    """Add the commands for a part and return the id of its body.

    A part that is used in another operation must be one body, because the next
    command knows only one id. `features` remembers which feature made each shape.
    """
    if isinstance(part, Placed):
        definition = _solid(part.solid, part.frame)
        new = {"operation": "new_body", "participants": []}
        uid = _add(commands, numbers, {**definition, **new})
        features.setdefault(part, uid)
        return f"{uid}.b0"

    target = _build(part.base, commands, numbers, features, is_used=True)
    if isinstance(part, Finished):
        wanted = search(part, features, _side)
        finish = _finish(part, target, wanted)
        _add(commands, numbers, finish, source=part.source, wanted=wanted)
        return target
    tools = [
        _build(tool, commands, numbers, features, is_used=True) for tool in part.tools
    ]
    combine = _combine(part.operation, target, tools)
    is_one = is_used or part.operation == "join"
    _add(commands, numbers, combine, one_body=is_one, source=part.source)
    return target


def _finish(part: Finished, target: str, wanted: Search) -> dict[str, Any]:
    """Round edges or cut them off."""
    if part.operation == "fillet":
        size = {"radius": part.size}
    else:
        size = {"size": {"type": "equal_distance", "distance": part.size}}
    return {"type": part.operation, "body": target, "edges": wanted.names, **size}


def _side(face: PlacedFace) -> str:
    """Return how MitCAD names a side of a shape."""
    if isinstance(face.shape.solid, ir.Box):
        return _BOX_SIDES[face.side]
    return "side0" if face.side == "side" else face.side


def join(number: int, target: str, tools: list[str]) -> Command:
    """Join bodies to one body, also when they do not touch."""
    combine = {**_combine("join", target, tools), "one_body": True}
    return Command("add_feature", {"uid": f"F{number}", "def": combine})


def _combine(operation: str, target: str, tools: list[str]) -> dict[str, Any]:
    return {
        "type": "combine",
        "target": target,
        "tools": tools,
        "operation": operation,
        "keep_tools": False,
        "new_component": False,
    }


def _add(
    commands: list[Command],
    numbers: count,
    definition: dict[str, Any],
    one_body: bool = False,
    source: Source | None = None,
    wanted: Search | None = None,
) -> str:
    """Add a feature under an id that we choose, so later commands can use it."""
    uid = f"F{next(numbers)}"
    params = {"uid": uid, "def": definition}
    commands.append(
        Command("add_feature", params, one_body=one_body, source=source, search=wanted)
    )
    return uid


def _plane(frame: Frame, bottom: float) -> dict[str, list[float]]:
    """Return the plane on which a shape stands."""
    return {
        "origin": list(frame.point((0.0, 0.0, bottom))),
        "normal": list(frame.direction((0.0, 0.0, 1.0))),
        "x_axis": list(frame.direction((1.0, 0.0, 0.0))),
    }


@singledispatch
def _solid(solid: ir.Node, frame: Frame) -> dict[str, Any]:
    """Describe one basic shape in its final position."""
    raise NotSupportedError(f"MitCAD cannot build {type(solid).__name__} yet.")


@_solid.register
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


@_solid.register
def _cylinder(solid: ir.Cylinder, frame) -> dict[str, Any]:
    return {
        "type": "cylinder",
        "plane": _plane(frame, -solid.height / 2),
        "center": [0.0, 0.0],
        "diameter": solid.diameter,
        "height": solid.height,
        "symmetric": False,
    }


@_solid.register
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


@_solid.register
def _sphere(solid: ir.Sphere, frame) -> dict[str, Any]:
    return {
        "type": "sphere",
        "plane": _plane(frame, 0.0),
        "center": [0.0, 0.0],
        "diameter": solid.diameter,
    }


@_solid.register
def _torus(solid: ir.Torus, frame) -> dict[str, Any]:
    return {
        "type": "torus",
        "plane": _plane(frame, 0.0),
        "center": [0.0, 0.0],
        "diameter": solid.major * 2,
        "section_diameter": solid.minor * 2,
        "position": "on_center",
    }
