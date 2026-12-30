"""The solids that a sketch can become, and their faces.

---
architecture: [ARCH-SKETCH-01, ARCH-EDGE-01, ARCH-TAPER-01]
"""

from collections.abc import Iterator

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import FACING
from cbf.frontend.solid.face import Face
from cbf.frontend.solid.shape import Shape
from cbf.frontend.source import model_line
from cbf.ir import Frame


class Swept(Shape):
    """A solid that was made of a sketch."""

    side = property(lambda solid: solid._face("side"), doc="Every wall.")

    def __init__(
        self, swept: ir.Swept, plane: Frame, low: float, flat: dict[str, Frame]
    ) -> None:
        super().__init__(
            ir.Place(swept, plane.moved((0.0, 0.0, low))), flat, plane.origin
        )
        self._names = list(_names(swept.profile))

    def face(self, name: str) -> Face:
        """Return the face that one segment of an outline made.

        ---
        api: [API-FACE]
        rules: [FACE-01]
        """
        count = self._names.count(name)
        if count > 1:
            raise InvalidModelError(
                f"This sketch has {count} segments with the name {name!r}."
            )
        if not count:
            known = ", ".join(self._names) or "none"
            raise InvalidModelError(
                f"This sketch has no segment with the name {name!r}. Names: {known}."
            )
        return self._face(ir.face_of(name))


class Extrusion(Swept):
    """A solid with a constant section. Its bottom is the side where it starts."""

    def __init__(
        self, profile: ir.Node, plane: Frame, low: float, distance: float
    ) -> None:
        extrude = ir.Extrude(profile, abs(distance), source=model_line())
        flat = {
            "top": plane.moved((0.0, 0.0, low + extrude.height)),
            "bottom": plane.moved((0.0, 0.0, low)).inside(FACING["bottom"]),
        }
        super().__init__(extrude, plane, low, flat)
        self._goes_down = distance < 0

    @property
    def top(self) -> Face:
        """The end that is not on the sketch."""
        return self._face("bottom" if self._goes_down else "top")

    @property
    def bottom(self) -> Face:
        """The end that is on the sketch."""
        return self._face("top" if self._goes_down else "bottom")


class Lofted(Swept):
    """A solid from one sketch to another. Its bottom is on the first sketch."""

    def __init__(self, loft: ir.Loft, plane: Frame) -> None:
        lies = loft.lies
        is_above = lies.origin[2] > 0
        faces_up = lies.direction((0.0, 0.0, 1.0))[2] > 0
        back = FACING["bottom"]
        end = plane.inside(lies)
        flat = {
            "top": end if faces_up == is_above else end.inside(back),
            "bottom": plane.inside(back) if is_above else plane,
        }
        super().__init__(loft, plane, 0.0, flat)

    @property
    def top(self) -> Face:
        """The end on the other sketch."""
        return self._face("top")

    @property
    def bottom(self) -> Face:
        """The end on the first sketch."""
        return self._face("bottom")


class Opening(Swept):
    """What an extrude through everything cuts away. It only has a side.

    ---
    architecture: [ARCH-THROUGH-01]
    """

    is_opening = True

    def __init__(self, profile: ir.Node, plane: Frame, both: bool) -> None:
        if not _is_joined(profile):
            raise InvalidModelError(
                "through_all=True cannot cut with a drawing that was made with - or &. "
                "Give a distance."
            )
        super().__init__(ir.Through(profile, both, source=model_line()), plane, 0.0, {})


class Revolution(Swept):
    """A solid that is round about an axis. All its faces are its side."""

    def __init__(self, revolve: ir.Revolve, plane: Frame) -> None:
        super().__init__(revolve, plane, 0.0, {})


def _names(profile: ir.Node) -> Iterator[str]:
    """Give the name of every segment that has one, as often as it is drawn."""
    match profile:
        case ir.Outline(segments):
            yield from (segment.name for segment in segments if segment.name)
        case ir.Move(child) | ir.Rotate(child) | ir.Pattern(child) | ir.Mirror(child):
            yield from _names(child)
        case ir.Join(one, other) | ir.Cut(one, other) | ir.Intersect(one, other):
            yield from _names(one)
            yield from _names(other)


def _is_joined(profile: ir.Node) -> bool:
    """Tell whether a drawing only has shapes that are there together."""
    match profile:
        case ir.Move(child) | ir.Rotate(child) | ir.Pattern(child) | ir.Mirror(child):
            return _is_joined(child)
        case ir.Join(one, other):
            return _is_joined(one) and _is_joined(other)
    return isinstance(profile, ir.Flat)
