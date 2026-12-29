"""Write SolidCraft commands for a placed model.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01, ARCH-COMBINE-01, ARCH-EDGE-01]
probes:
  - PROBE-PLACE-01
  - PROBE-CUT-01
  - PROBE-COMBINE-01
  - PROBE-SPLIT-01
  - PROBE-FILLET-01
"""

from collections.abc import Iterator
from dataclasses import replace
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
    _build(part, commands, _names())
    return commands


def _names() -> Iterator[str]:
    return (f"Body{number}" for number in count(1))


def _build(
    part: Part,
    commands: list[Command],
    names: Iterator[str],
    is_used: bool = False,
) -> str:
    """Add the commands for a part and return the name of its body.

    A part that is used in another operation must be one body, because the next
    command knows only one name.
    """
    if isinstance(part, Placed):
        body = next(names)
        new = {"operation": "new", "body_name": body}
        made = _solid(part.solid, part.frame, new, body)
        commands.extend(_remember(made, shape=part.named))
        return body

    target = _build(part.base, commands, names, is_used=True)
    if isinstance(part, Finished):
        commands.append(_finish(part, target))
        return target
    first = part.tools[0]
    is_single = len(part.tools) == 1 and isinstance(first, Placed)
    if part.operation == "cut" and is_single and not is_used:
        cut = {"operation": "cut", "targets": [target]}
        direct = _solid(first.solid, first.frame, cut, None)
        if direct:
            commands.extend(_remember(direct, shape=first.named, source=part.source))
            return target
    tools = [_build(tool, commands, names, is_used=True) for tool in part.tools]
    if part.operation == "join":
        commands.append(join(target, tools))
    else:
        combine = _combine(part.operation, target, tools)
        commands.append(
            Command("solid.combine", combine, one_body=is_used, source=part.source)
        )
    return target


def _remember(commands: list[Command], **details: Any) -> Iterator[Command]:
    """Add details to the one command that makes a solid."""
    for command in commands:
        yield replace(command, **details) if "operation" in command.params else command


def _finish(part: Finished, target: str) -> Command:
    """Round edges or cut them off."""
    params = {
        "body": target,
        "edges": [choice.text for choice in part.edges],
        "radius" if part.operation == "fillet" else "distance": part.size,
        "tangent_chain": part.tangent_chain,
    }
    return Command(f"solid.{part.operation}", params, source=part.source, finish=part)


def join(target: str, tools: list[str]) -> Command:
    """Join bodies to one body, also when they do not touch."""
    combine = _combine("join", target, tools)
    return Command("solid.combine", {**combine, "touching": "one_body"})


def _combine(operation: str, target: str, tools: list[str]) -> dict[str, Any]:
    return {
        "operation": operation,
        "target": target,
        "tools": tools,
        "keep_tools": False,
    }


@singledispatch
def _solid(
    solid: ir.Node, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Create one basic shape in its final position.

    Without a body name the shape must fit in one command; an empty list means
    that it does not.
    """
    raise NotSupportedError(f"SolidCraft cannot build {type(solid).__name__} yet.")


@_solid.register
def _box(solid: ir.Box, frame, result, body) -> list[Command]:
    size = {"length": solid.length, "width": solid.width, "height": solid.height}
    corner = (-solid.length / 2, -solid.width / 2, -solid.height / 2)
    if not frame.is_rotated:
        corner = frame.point(corner)
        return [Command("solid.box", {**size, "corner": list(corner), **result})]
    return _create_and_move(
        Command("solid.box", {**size, "corner": list(corner), **result}), frame, body
    )


@_solid.register
def _cylinder(solid: ir.Cylinder, frame, result, body) -> list[Command]:
    params = {"diameter": solid.diameter, **_stand(solid.height, frame)}
    return [Command("solid.cylinder", {**params, **result})]


@_solid.register
def _cone(solid: ir.Cone, frame, result, body) -> list[Command]:
    params = {
        "diameter": solid.diameter,
        "top_diameter": solid.top_diameter,
        **_stand(solid.height, frame),
    }
    return [Command("solid.cone", {**params, **result})]


@_solid.register
def _sphere(solid: ir.Sphere, frame, result, body) -> list[Command]:
    params = {"diameter": solid.diameter, "center": list(frame.origin)}
    return [Command("solid.sphere", {**params, **result})]


@_solid.register
def _torus(solid: ir.Torus, frame, result, body) -> list[Command]:
    size = {"major": solid.major, "minor": solid.minor}
    if not frame.is_rotated:
        return [
            Command("solid.torus", {**size, "center": list(frame.origin), **result})
        ]
    return _create_and_move(
        Command("solid.torus", {**size, "center": [0.0, 0.0, 0.0], **result}),
        frame,
        body,
    )


@_solid.register
def _drawing(solid: Drawing, frame, result, body) -> list[Command]:
    plane = {
        "origin": list(frame.origin),
        "x_dir": list(frame.direction((1.0, 0.0, 0.0))),
        "y_dir": list(frame.direction((0.0, 1.0, 0.0))),
    }
    one_body = {"touching": "one_body"} if body else {}
    extrude = {"distance": solid.height, "profiles": "all", **result, **one_body}
    return [
        Command("sketch.create", {"plane": plane}),
        *(_outline(shape.solid, shape.frame) for shape in solid.shapes),
        Command("sketch.finish", {}),
        Command("solid.extrude", extrude),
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


def _stand(height: float, frame: Frame) -> dict[str, Any]:
    """Put a round shape with its bottom in place and along its direction."""
    return {
        "height": height,
        "base": list(frame.point((0.0, 0.0, -height / 2))),
        "axis": list(frame.direction((0.0, 0.0, 1.0))),
    }


def _create_and_move(create: Command, frame: Frame, body: str | None) -> list[Command]:
    """Move a shape that was created at the origin, when it needs a direction."""
    if body is None:
        return []
    matrix = [
        [*row, offset] for row, offset in zip(frame.rotation, frame.origin, strict=True)
    ]
    move = {"bodies": [body], "matrix": [*matrix, [0.0, 0.0, 0.0, 1.0]]}
    reason = f"{create.name} has no direction"
    return [create, Command("solid.move", move, reason=reason)]
