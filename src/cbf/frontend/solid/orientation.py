"""Turn a basic shape along its axis, and put its anchor at the origin.

---
architecture: [ARCH-ORIGIN-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import FACING, Anchor, Axis
from cbf.frontend.solid.solid import ORIGIN
from cbf.ir import Frame
from cbf.ir.values import Vector

_TURN_FROM_Z: dict[Axis, Vector] = {
    Axis.X: (0.0, 90.0, 0.0),
    Axis.Y: (-90.0, 0.0, 0.0),
}
_ENDS: dict[Axis, dict[str, str]] = {
    Axis.X: {"top": "right", "bottom": "left"},
    Axis.Y: {"top": "back", "bottom": "front"},
}
"""Where the ends of a shape along Z point to, after it was turned along its axis."""


def orient(
    solid: ir.Centered, anchor: Anchor, axis: Axis = Axis.Z
) -> tuple[ir.Node, dict[str, Frame]]:
    """Turn a shape along its axis, and then put its anchor at the origin.

    Also return how a sketch lies on its flat faces.

    ---
    architecture: [ARCH-ORIGIN-01]
    """
    for name, value, kind in (("axis", axis, Axis), ("anchor", anchor, Anchor)):
        if not isinstance(value, kind):
            raise InvalidModelError(
                f"{name} must be an {kind.__name__}, such as {list(kind)[-1]}, "
                f"got {value!r}."
            )
    node: ir.Node = solid
    x, y, z = solid.half_size
    if axis is not Axis.Z:
        node = ir.Rotate(node, _TURN_FROM_Z[axis], ORIGIN)
        x, y, z = (z, y, x) if axis is Axis.X else (x, z, y)
    side_x, side_y, side_z = anchor.value
    middle = (-side_x * x, -side_y * y, -side_z * z)
    if anchor is not Anchor.CENTER:
        node = ir.Move(node, middle)
    flat = {
        side: _on_side(_ENDS.get(axis, {}).get(side, side), middle, (x, y, z))
        for side in solid.sides
        if side in FACING
    }
    return node, flat


def _on_side(side: str, middle: Vector, half_size: Vector) -> Frame:
    """Lay a sketch on a side of the bounding box, straight above the origin."""
    facing = FACING[side]
    outside = facing.direction((0.0, 0.0, 1.0))
    distance = sum(
        out * (out * half + place)
        for out, half, place in zip(outside, half_size, middle, strict=True)
    )
    return facing.moved((0.0, 0.0, distance))
