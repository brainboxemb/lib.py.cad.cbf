"""The basic 3D shapes a model author starts with."""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import FACING, Anchor, Axis
from cbf.frontend.solid.shape import Shape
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


def _face(side: str) -> property:
    """Make the property that names one face of a shape, wherever the shape is."""
    return property(lambda shape: shape.face(side), doc=f"The {side} face.")


class Box(Shape):
    """A box with its center at the origin.

    ---
    api: [API-BOX]
    """

    top = _face("top")
    bottom = _face("bottom")
    left = _face("left")
    right = _face("right")
    front = _face("front")
    back = _face("back")
    side = _face("side")

    def __init__(
        self,
        length: float,
        width: float,
        height: float,
        *,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(*_put(ir.Box(length, width, height), anchor))


class Cylinder(Shape):
    """A cylinder with its center at the origin.

    ---
    api: [API-CYLINDER]
    """

    top = _face("top")
    bottom = _face("bottom")
    side = _face("side")

    def __init__(
        self,
        *,
        h: float,
        d: float | None = None,
        r: float | None = None,
        axis: Axis = Axis.Z,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        node = ir.Cylinder(diameter("cylinder", d, r), h)
        super().__init__(*_put(node, anchor, axis))


class Sphere(Shape):
    """A sphere with its center at the origin.

    ---
    api: [API-SPHERE]
    """

    side = _face("side")

    def __init__(
        self,
        *,
        d: float | None = None,
        r: float | None = None,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        super().__init__(*_put(ir.Sphere(diameter("sphere", d, r)), anchor))


class Cone(Shape):
    """A cone, or a cone without its point, with its center at the origin.

    ---
    api: [API-CONE]
    """

    top = _face("top")
    bottom = _face("bottom")
    side = _face("side")

    def __init__(
        self,
        *,
        h: float,
        d: float | None = None,
        r: float | None = None,
        top_d: float | None = None,
        top_r: float | None = None,
        axis: Axis = Axis.Z,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        if top_d is None and top_r is None:
            top_d = 0
        top = diameter("cone", top_d, top_r, "top_")
        node = ir.Cone(diameter("cone", d, r), top, h)
        super().__init__(*_put(node, anchor, axis))


class Torus(Shape):
    """A ring around Z with its center at the origin.

    ---
    api: [API-TORUS]
    """

    side = _face("side")

    def __init__(
        self, *, major: float, minor: float, anchor: Anchor = Anchor.CENTER
    ) -> None:
        super().__init__(*_put(ir.Torus(major, minor), anchor))


def diameter(shape: str, d: float | None, r: float | None, prefix: str = "") -> float:
    """Return the diameter from the one of both that was given."""
    if (d is None) == (r is None):
        raise InvalidModelError(
            f"Give a {shape} either {prefix}d or {prefix}r, not both."
        )
    return d if r is None else r * 2


def _put(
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
