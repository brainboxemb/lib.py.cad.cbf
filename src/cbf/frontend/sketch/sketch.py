"""Draw on a plane, and make a solid of the drawing.

---
architecture: [ARCH-SKETCH-01, ARCH-COPY-01, ARCH-TAPER-01]
"""

from functools import reduce
from typing import Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Axis, Plane
from cbf.frontend.sketch.profile import Profile
from cbf.frontend.sketch.swept import Extrusion, Lofted, Opening, Revolution
from cbf.frontend.solid.face import Face
from cbf.frontend.solid.this import FaceOfThis
from cbf.frontend.source import model_line
from cbf.ir.values import number, size

_SAME = 1e-9
"""In mm. Two planes that are closer than this are one plane."""


class Sketch:
    """A drawing on a plane or on a flat face of a shape.

    Draw in a with block. When the block ends, the sketch is finished.

    ---
    api: [API-SKETCH]
    architecture: [ARCH-SKETCH-01]
    """

    def __init__(self, plane: Plane | Face) -> None:
        if isinstance(plane, FaceOfThis):
            raise InvalidModelError(
                f"A sketch cannot use {plane}, because there is no shape before the "
                "dot. Name the shape, as in Sketch(plate.top)."
            )
        self._is_on_face = isinstance(plane, Face)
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

    def extrude(
        self,
        distance: float | None = None,
        *,
        centered: bool = False,
        through_all: bool = False,
    ) -> Extrusion | Opening:
        """Make a solid by giving the drawing a height.

        ---
        api: [API-EXTRUDE]
        rules: [THROUGH-01]
        """
        profile = self._finished()
        if (distance is None) != through_all or (centered and through_all):
            raise InvalidModelError(
                "Give extrude either a distance or through_all=True, not both."
            )
        if through_all:
            return Opening(profile, self._plane.frame, both=not self._is_on_face)
        if centered:
            low = -size(distance, "distance") / 2
        else:
            low = min(number(distance, "distance"), 0.0)
        return Extrusion(profile, self._plane.frame, low, distance)

    def revolve(self, axis: Axis) -> Revolution:
        """Make a solid by turning the drawing once around an axis of the sketch.

        ---
        api: [API-REVOLVE]
        """
        if axis not in (Axis.X, Axis.Y):
            raise InvalidModelError(
                f"A sketch turns around its own Axis.X or Axis.Y, got {axis!r}."
            )
        name = "x" if axis is Axis.X else "y"
        node = ir.Revolve(self._finished(), name, source=model_line())
        return Revolution(node, self._plane.frame)

    def loft(self, other: "Sketch") -> Lofted:
        """Make a solid from this drawing to the one on another sketch.

        ---
        api: [API-LOFT]
        architecture: [ARCH-TAPER-01]
        """
        if not isinstance(other, Sketch):
            raise InvalidModelError(
                f"loft needs another sketch, as in foot.loft(tip), got {other!r}."
            )
        start, end = _only_shape(self._finished()), _only_shape(other._finished())
        lies = other._plane.frame.seen_from(self._plane.frame)
        if not other._plane.frame.is_parallel(self._plane.frame):
            raise InvalidModelError("The two sketches of a loft must be parallel.")
        if abs(lies.origin[2]) < _SAME:
            raise InvalidModelError(
                "The two sketches of a loft lie in one plane. Give one of them another "
                "place, as in Plane.XY.offset(30)."
            )
        node = ir.Loft(start, end, lies, source=model_line())
        return Lofted(node, self._plane.frame)

    def _finished(self) -> ir.Node:
        """Return what is drawn, when the with block is over."""
        if not self._profile:
            raise InvalidModelError(
                "Draw in a with block, and make a solid of the sketch after it."
            )
        return self._profile


def _only_shape(profile: ir.Node) -> ir.Node:
    """Return a drawing of one shape, and refuse any other one.

    ---
    rules: [LOFT-02]
    """
    inner = profile
    while isinstance(inner, ir.Move | ir.Rotate | ir.Mirror):
        inner = inner.child
    if not isinstance(inner, ir.Flat) or isinstance(inner, ir.Text):
        raise InvalidModelError(
            "A sketch for a loft must have one shape. Make a hole with a second loft, "
            "and cut that away."
        )
    return profile
