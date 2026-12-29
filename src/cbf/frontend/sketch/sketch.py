"""Draw on a plane, and make a solid of the drawing.

---
architecture: [ARCH-SKETCH-01, ARCH-COPY-01]
"""

from functools import reduce
from typing import Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import FACING, Plane
from cbf.frontend.sketch.profile import Profile
from cbf.frontend.solid.shape import Face, Shape
from cbf.ir import Frame
from cbf.ir.values import number, size


class Sketch:
    """A drawing on a plane or on a flat face of a shape.

    Draw in a with block. When the block ends, the sketch is finished.

    ---
    api: [API-SKETCH]
    architecture: [ARCH-SKETCH-01]
    """

    def __init__(self, plane: Plane | Face) -> None:
        if isinstance(plane, Face):
            plane = plane.plane
        if not isinstance(plane, Plane):
            raise InvalidModelError(
                "A sketch needs a plane, such as Plane.XZ, or a flat face, such as "
                f"plate.top, got {plane!r}."
            )
        self._plane = plane
        self._profile: ir.Node | None = None

    def __enter__(self) -> Self:
        if self._profile:
            raise InvalidModelError("This sketch is finished; start a new one.")
        if Profile.drawn is not None:
            raise InvalidModelError("Finish the open sketch before you start another.")
        Profile.drawn = []
        return self

    def __exit__(self, problem: object, *_: object) -> None:
        drawn, Profile.drawn = Profile.drawn, None
        if problem:
            return
        if not drawn:
            raise InvalidModelError("Nothing is drawn on this sketch.")
        self._profile = reduce(ir.Join, [shape.node for shape in drawn])

    def extrude(self, distance: float, *, centered: bool = False) -> "Extrusion":
        """Make a solid by giving the drawing a height.

        ---
        api: [API-EXTRUDE]
        """
        if not self._profile:
            raise InvalidModelError(
                "Draw in a with block, and extrude the sketch after it."
            )
        if centered:
            low = -size(distance, "distance") / 2
        else:
            low = min(number(distance, "distance"), 0.0)
        return Extrusion(self._profile, self._plane.frame, low, distance)


class Extrusion(Shape):
    """A solid with a constant section. Its bottom is the side where it starts."""

    side = property(lambda solid: solid.face("side"), doc="Every wall.")

    def __init__(
        self, profile: ir.Node, plane: Frame, low: float, distance: float
    ) -> None:
        extrude = ir.Extrude(profile, abs(distance))
        flat = {
            "top": plane.moved((0.0, 0.0, low + extrude.height)),
            "bottom": plane.moved((0.0, 0.0, low)).inside(FACING["bottom"]),
        }
        node = ir.Place(extrude, plane.moved((0.0, 0.0, low)))
        super().__init__(node, flat, plane.origin)
        self._goes_down = distance < 0

    @property
    def top(self) -> Face:
        """The end that is not on the sketch."""
        return self.face("bottom" if self._goes_down else "top")

    @property
    def bottom(self) -> Face:
        """The end that is on the sketch."""
        return self.face("top" if self._goes_down else "bottom")
