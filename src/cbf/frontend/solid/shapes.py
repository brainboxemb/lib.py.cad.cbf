"""The basic 3D shapes a model author starts with.

---
architecture: [ARCH-ORIGIN-01]
complexity: medium
reason: A list of small classes, one for every basic shape.
"""

from cbf import ir
from cbf.frontend.geometry import Anchor, Axis
from cbf.frontend.sizes import diameter
from cbf.frontend.solid.orientation import orient
from cbf.frontend.solid.shape import Shape
from cbf.frontend.source import model_line


def _face(side: str) -> property:
    """Make the property that names one face of a shape, wherever the shape is."""
    return property(lambda shape: shape._face(side), doc=f"The {side} face.")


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
        node = ir.Box(length, width, height, source=model_line())
        super().__init__(*orient(node, anchor))


class TaperedBox(Shape):
    """A box with another length and width at the top, with its center at the origin.

    ---
    api: [API-TAPERED-BOX]
    architecture: [ARCH-TAPER-01]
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
        top_length: float,
        top_width: float,
        anchor: Anchor = Anchor.CENTER,
    ) -> None:
        sizes = (length, width, height, top_length, top_width)
        node, flat = orient(ir.TaperedBox(*sizes, source=model_line()), anchor)
        # The other sides lean, so they are not on the bounding box.
        super().__init__(node, {side: flat[side] for side in ("top", "bottom")})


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
        node = ir.Cylinder(diameter("cylinder", d, r), h, source=model_line())
        super().__init__(*orient(node, anchor, axis))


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
        node = ir.Sphere(diameter("sphere", d, r), source=model_line())
        super().__init__(*orient(node, anchor))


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
        node = ir.Cone(diameter("cone", d, r), top, h, source=model_line())
        super().__init__(*orient(node, anchor, axis))


class Torus(Shape):
    """A ring around Z with its center at the origin.

    ---
    api: [API-TORUS]
    """

    side = _face("side")

    def __init__(
        self, *, major: float, minor: float, anchor: Anchor = Anchor.CENTER
    ) -> None:
        node = ir.Torus(major, minor, source=model_line())
        super().__init__(*orient(node, anchor))
