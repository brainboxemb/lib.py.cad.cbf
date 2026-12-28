"""The basic 3D shapes a model author starts with."""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Anchor, Axis
from cbf.frontend.solid.solid import ORIGIN, Solid
from cbf.ir import Face
from cbf.ir.values import Vector

_TURN_FROM_Z: dict[Axis, Vector] = {
    Axis.X: (0.0, 90.0, 0.0),
    Axis.Y: (-90.0, 0.0, 0.0),
}


def _face(side: str) -> property:
    """Make the property that names one face of a shape, wherever the shape is."""
    return property(lambda shape: Face(shape.node, side), doc=f"The {side} face.")


class Box(Solid):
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
        super().__init__(_put(ir.Box(length, width, height), anchor))


class Cylinder(Solid):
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
        node = ir.Cylinder(_diameter("cylinder", d, r), h)
        super().__init__(_put(node, anchor, axis))


class Sphere(Solid):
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
        super().__init__(_put(ir.Sphere(_diameter("sphere", d, r)), anchor))


class Cone(Solid):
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
        top = _diameter("cone", top_d, top_r, "top_")
        node = ir.Cone(_diameter("cone", d, r), top, h)
        super().__init__(_put(node, anchor, axis))


class Torus(Solid):
    """A ring around Z with its center at the origin.

    ---
    api: [API-TORUS]
    """

    side = _face("side")

    def __init__(
        self, *, major: float, minor: float, anchor: Anchor = Anchor.CENTER
    ) -> None:
        super().__init__(_put(ir.Torus(major, minor), anchor))


def _diameter(shape: str, d: float | None, r: float | None, prefix: str = "") -> float:
    """Return the diameter from the one of both that was given."""
    if (d is None) == (r is None):
        raise InvalidModelError(
            f"Give a {shape} either {prefix}d or {prefix}r, not both."
        )
    return d if r is None else r * 2


def _put(solid: ir.Basic, anchor: Anchor, axis: Axis = Axis.Z) -> ir.Node:
    """Turn a shape along its axis, and then put its anchor at the origin.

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
    if anchor is Anchor.CENTER:
        return node
    side_x, side_y, side_z = anchor.value
    return ir.Move(node, (-side_x * x, -side_y * y, -side_z * z))
