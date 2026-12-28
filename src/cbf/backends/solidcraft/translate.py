"""Write SolidCraft commands for a placed model.

---
architecture: [ARCH-PLAN-01, ARCH-CUT-01]
probes: [PROBE-PLACE-01, PROBE-CUT-01]
"""

from collections.abc import Iterator
from functools import singledispatch
from itertools import count
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.frame import Frame
from cbf.backends.plan import Part, Placed
from cbf.errors import NotSupportedError


def translate(part: Part) -> list[Command]:
    """Return the commands that build one body from a placed model."""
    commands: list[Command] = []
    _build(part, commands, _names())
    return commands


def _names() -> Iterator[str]:
    return (f"Body{number}" for number in count(1))


def _build(
    part: Part, commands: list[Command], names: Iterator[str], is_tool: bool = False
) -> str:
    """Add the commands for a part and return the name of its body."""
    if isinstance(part, Placed):
        body = next(names)
        new = {"operation": "new", "body_name": body}
        commands.extend(_solid(part.solid, part.frame, new, body))
        return body

    target = _build(part.base, commands, names)
    first = part.tools[0]
    if not is_tool and len(part.tools) == 1 and isinstance(first, Placed):
        cut = {"operation": "cut", "targets": [target]}
        direct = _solid(first.solid, first.frame, cut, None)
        if direct:
            commands.extend(direct)
            return target
    tools = [_build(tool, commands, names, is_tool=True) for tool in part.tools]
    combine = {
        "operation": "cut",
        "target": target,
        "tools": tools,
        "keep_tools": False,
    }
    commands.append(Command("solid.combine", combine, one_body=is_tool))
    return target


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
    if body is None:
        return []
    matrix = [
        [*row, offset] for row, offset in zip(frame.rotation, frame.origin, strict=True)
    ]
    return [
        Command("solid.box", {**size, "corner": list(corner), **result}),
        Command(
            "solid.move",
            {"bodies": [body], "matrix": [*matrix, [0.0, 0.0, 0.0, 1.0]]},
            reason="solid.box has no direction",
        ),
    ]


@_solid.register
def _cylinder(solid: ir.Cylinder, frame, result, body) -> list[Command]:
    base = frame.point((0.0, 0.0, -solid.height / 2))
    params = {
        "diameter": solid.diameter,
        "height": solid.height,
        "base": list(base),
        "axis": list(frame.direction((0.0, 0.0, 1.0))),
    }
    return [Command("solid.cylinder", {**params, **result})]
