"""What you can draw on a sketch.

---
architecture: [ARCH-SKETCH-01, ARCH-COPY-01]
complexity: medium
reason: Everything that an author can do with a 2D shape is in one class.
"""

from typing import ClassVar, Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry import Axis, Layout, Plane, places_of
from cbf.frontend.operands import refuse_itself
from cbf.frontend.sizes import diameter
from cbf.frontend.sketch.repeating import check_pattern
from cbf.frontend.source import model_line
from cbf.ir.values import Vector, vector


class Profile:
    """A 2D shape. at and rotate place the shape itself.

    Everything else returns another shape and leaves this one as it is.

    A shape that is made while a sketch is open, is drawn on that sketch. A shape that
    is used to make another one is not drawn itself.

    ---
    rules: [SKETCH-01]
    architecture: [ARCH-SKETCH-01]
    """

    drawn: ClassVar[list["Profile"] | None] = None
    """What is on the open sketch until now; None when no sketch is open."""

    def __init__(
        self,
        node: ir.Node,
        origin: Vector = (0.0, 0.0, 0.0),
        made_from: tuple["Profile", ...] = (),
    ) -> None:
        self.node = node
        self.origin = origin
        self._line = model_line()
        if Profile.drawn is not None:
            used = {id(shape) for shape in made_from}
            Profile.drawn = [item for item in Profile.drawn if id(item) not in used]
            Profile.drawn.append(self)

    def copy(self) -> "Profile":
        """Return an equal shape at the same place, which is drawn as well.

        ---
        api: [API-PROFILE-COPY]
        """
        return Profile(self.node, self.origin)

    def __sub__(self, other: "Profile") -> "Profile":
        """Remove the area of other from this shape.

        ---
        api: [API-PROFILE-CUT]
        """
        if not isinstance(other, Profile):
            return NotImplemented
        refuse_itself(self, other)
        node = ir.Cut(self.node, other.node, model_line())
        return Profile(node, self.origin, (self, other))

    def __add__(self, other: "Profile") -> "Profile":
        """Join this shape and other into one shape.

        ---
        api: [API-PROFILE-JOIN]
        """
        if not isinstance(other, Profile):
            return NotImplemented
        refuse_itself(self, other)
        node = ir.Join(self.node, other.node, model_line())
        return Profile(node, self.origin, (self, other))

    def __and__(self, other: "Profile") -> "Profile":
        """Keep only the area that this shape and other share.

        ---
        api: [API-PROFILE-INTERSECT]
        """
        if not isinstance(other, Profile):
            return NotImplemented
        refuse_itself(self, other)
        node = ir.Intersect(self.node, other.node, model_line())
        return Profile(node, self.origin, (self, other))

    def pattern(self, layout: Layout) -> "Profile":
        """Return this shape and its copies, together as one shape.

        On a sketch the pattern takes the place of this shape.

        ---
        api: [API-PROFILE-PATTERN]
        rules: [SKETCH-01]
        architecture: [ARCH-PATTERN-01]
        """
        node = ir.Pattern(self.node, places_of(layout), model_line())
        check_pattern(node)
        return Profile(node, self.origin, (self,))

    def move(self, x: float = 0, y: float = 0) -> "Profile":
        """Return a copy, moved on the sketch from where this shape is now.

        A shape that was only just made has no name, so its author wants to place it and
        not to draw it twice.

        ---
        api: [API-PROFILE-MOVE]
        rules: [SKETCH-01]
        architecture: [ARCH-COPY-01]
        """
        if Profile.drawn is not None and self._line == model_line():
            raise InvalidModelError(
                f"{self._line}: move draws a second shape. Use at to place this one."
            )
        node = ir.Move(self.node, (x, y, 0))
        ox, oy, _ = self.origin
        dx, dy, _ = node.offset
        return Profile(node, (ox + dx, oy + dy, 0.0))

    def mirror(self, axis: Axis) -> "Profile":
        """Return the mirror image of this shape, as a second one on the sketch.

        ---
        api: [API-PROFILE-MIRROR]
        rules: [MIRROR-03]
        architecture: [ARCH-MIRROR-01, ARCH-COPY-01]
        """
        if axis not in (Axis.X, Axis.Y):
            raise InvalidModelError(
                f"A sketch mirrors about its own Axis.X or Axis.Y, got {axis!r}."
            )
        plane = Plane.XZ if axis is Axis.X else Plane.YZ
        node = ir.Mirror(self.node, plane.frame, model_line())
        return Profile(node, ir.Frame().mirrored(plane.frame).point(self.origin))

    def at(self, x: float = 0, y: float = 0) -> Self:
        """Put this shape with its origin at a position on the sketch.

        ---
        api: [API-PROFILE-AT]
        """
        target = vector((x, y, 0), "position")
        ox, oy, _ = self.origin
        self.node = ir.Move(self.node, (target[0] - ox, target[1] - oy, 0))
        self.origin = target
        return self

    def rotate(self, angle: float) -> Self:
        """Rotate this shape on the sketch around its own origin.

        ---
        api: [API-PROFILE-ROTATE]
        """
        self.node = ir.Rotate(self.node, (0, 0, angle), self.origin)
        return self


class Rectangle(Profile):
    """A rectangle with its center at the origin of the sketch.

    ---
    api: [API-RECTANGLE]
    """

    def __init__(self, length: float, width: float) -> None:
        super().__init__(ir.Rectangle(length, width, source=model_line()))


class Circle(Profile):
    """A circle with its center at the origin of the sketch.

    ---
    api: [API-CIRCLE]
    """

    def __init__(self, *, d: float | None = None, r: float | None = None) -> None:
        super().__init__(ir.Circle(diameter("circle", d, r), source=model_line()))
