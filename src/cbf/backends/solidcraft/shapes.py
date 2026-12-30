"""How SolidCraft makes each basic shape.

---
architecture: [ARCH-PLAN-01]
probes: [PROBE-PLACE-01]
"""

from functools import singledispatch
from typing import Any

from cbf import ir
from cbf.backends.base import Command
from cbf.backends.parameters import split
from cbf.errors import NotSupportedError
from cbf.ir.frame import Frame, rotation_matrix


@singledispatch
def shape(
    solid: ir.Node, frame: Frame, result: dict[str, Any], body: str | None
) -> list[Command]:
    """Create one basic shape in its final position.

    Without a body name the shape must fit in one command; an empty list means
    that it does not.
    """
    raise NotSupportedError(f"SolidCraft cannot build {type(solid).__name__} yet.")


@shape.register
def _box(solid: ir.Box, frame, result, body) -> list[Command]:
    size = {"length": solid.length, "width": solid.width, "height": solid.height}
    corner = (-solid.length / 2, -solid.width / 2, -solid.height / 2)
    if not frame.is_rotated:
        corner = frame.point(corner)
        return [Command("solid.box", {**size, "corner": list(corner), **result})]
    return _create_and_move(
        Command("solid.box", {**size, "corner": list(corner), **result}), frame, body
    )


@shape.register
def _tapered_box(solid: ir.TaperedBox, frame, result, body) -> list[Command]:
    """Make a wedge, which narrows along Y, and turn it so that this side is the top.

    ---
    architecture: [ARCH-TAPER-01]
    probes: [PROBE-WEDGE-01]
    """
    length, width = solid.length, solid.width
    size = {"length": length, "width": solid.height, "height": width}
    top = {
        "top_x_min": (length - solid.top_length) / 2,
        "top_x_max": (length + solid.top_length) / 2,
        "top_z_min": (width - solid.top_width) / 2,
        "top_z_max": (width + solid.top_width) / 2,
    }
    corner = [-length / 2, -solid.height / 2, -width / 2]
    create = Command("solid.wedge", {**size, **top, "corner": corner, **result})
    stands = frame.inside(Frame(rotation_matrix((90.0, 0.0, 0.0))))
    return _create_and_move(create, stands, body)


@shape.register
def _cylinder(solid: ir.Cylinder, frame, result, body) -> list[Command]:
    params = {"diameter": solid.diameter, **_stand(solid.height, frame)}
    return [Command("solid.cylinder", {**params, **result})]


@shape.register
def _cone(solid: ir.Cone, frame, result, body) -> list[Command]:
    params = {
        "diameter": solid.diameter,
        "top_diameter": solid.top_diameter,
        **_stand(solid.height, frame),
    }
    return [Command("solid.cone", {**params, **result})]


@shape.register
def _sphere(solid: ir.Sphere, frame, result, body) -> list[Command]:
    params = {"diameter": solid.diameter, "center": list(frame.origin)}
    return [Command("solid.sphere", {**params, **result})]


@shape.register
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
    return [create, *turn(body, frame, f"{create.name} has no direction")]


def turn(body: str, frame: Frame, reason: str) -> list[Command]:
    """Put a body that was made at the origin where this frame is."""
    fixed, moving = split(frame.origin)
    matrix = [[*row, offset] for row, offset in zip(frame.rotation, fixed, strict=True)]
    move = {"bodies": [body], "matrix": [*matrix, [0.0, 0.0, 0.0, 1.0]]}
    commands = [Command("solid.move", move, reason=reason)]
    if moving:  # A matrix takes only numbers.
        further = {"bodies": [body], "translate": list(moving)}
        commands.append(Command("solid.move", further, reason=reason))
    return commands
