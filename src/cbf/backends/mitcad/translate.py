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
from cbf.backends.plan import Drawing, Finished, Part, Placed, corners
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame


def translate(part: Part) -> list[Command]:
    """Return the commands that build one body from a placed model."""
    commands: list[Command] = []
    _build(part, commands, count(1))
    return commands


def _build(
    part: Part,
    commands: list[Command],
    numbers: count,
    is_used: bool = False,
) -> str:
    """Add the commands for a part and return the id of its body.

    A part that is used in another operation must be one body, because the next
    command knows only one id.
    """
    if isinstance(part, Placed):
        if isinstance(part.solid, Drawing):
            _add(commands, numbers, _sketch(part.solid, part.frame))
        definition = _solid(part.solid, part.frame)
        new = {"operation": "new_body", "participants": []}
        uid = _add(commands, numbers, {**definition, **new}, shape=part.named)
        return f"{uid}.b0"

    target = _build(part.base, commands, numbers, is_used=True)
    if isinstance(part, Finished):
        definition = _finish(part, target)
        _add(commands, numbers, definition, source=part.source, finish=part)
        return target
    tools = [_build(tool, commands, numbers, is_used=True) for tool in part.tools]
    combine = _combine(part.operation, target, tools)
    is_one = is_used or part.operation == "join"
    _add(commands, numbers, combine, one_body=is_one, source=part.source)
    return target


def _finish(part: Finished, target: str) -> dict[str, Any]:
    """Round edges or cut them off."""
    if part.operation == "fillet":
        size = {"radius": part.size}
    else:
        size = {"size": {"type": "equal_distance", "distance": part.size}}
    edges = [choice.text for choice in part.edges]
    return {"type": part.operation, "body": target, "edges": edges, **size}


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
    commands: list[Command], numbers: count, definition: dict[str, Any], **details: Any
) -> str:
    """Add a feature under an id that we choose, so later commands can use it."""
    uid = f"F{next(numbers)}"
    params = {"uid": uid, "def": definition}
    commands.append(Command("add_feature", params, **details))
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


@_solid.register
def _drawing(solid: Drawing, frame) -> dict[str, Any]:
    """Give the last sketch a height; its areas are only known when it is drawn."""
    return {
        "type": "extrude",
        "profiles": "all",
        "extent": {"type": "distance", "distance": solid.height},
        "flip": False,
    }


def _sketch(drawing: Drawing, frame: Frame) -> dict[str, Any]:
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
