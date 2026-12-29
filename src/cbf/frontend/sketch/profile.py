"""What you can draw on a sketch."""

from typing import ClassVar

from cbf import ir
from cbf.frontend.solid.shapes import diameter
from cbf.frontend.source import model_line
from cbf.ir.values import Vector, vector


class Profile:
    """A 2D shape. It never changes; every operation returns a new one.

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
        if Profile.drawn is not None:
            used = {id(shape) for shape in made_from}
            Profile.drawn = [item for item in Profile.drawn if id(item) not in used]
            Profile.drawn.append(self)

    def copy(self) -> "Profile":
        """Return an equal shape, which is drawn as well when a sketch is open.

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
        node = ir.Cut(self.node, other.node, model_line())
        return Profile(node, self.origin, (self, other))

    def __add__(self, other: "Profile") -> "Profile":
        """Join this shape and other into one shape.

        ---
        api: [API-PROFILE-JOIN]
        """
        if not isinstance(other, Profile):
            return NotImplemented
        return Profile(ir.Join(self.node, other.node), self.origin, (self, other))

    def __and__(self, other: "Profile") -> "Profile":
        """Keep only the area that this shape and other share.

        ---
        api: [API-PROFILE-INTERSECT]
        """
        if not isinstance(other, Profile):
            return NotImplemented
        node = ir.Intersect(self.node, other.node, model_line())
        return Profile(node, self.origin, (self, other))

    def move(self, x: float = 0, y: float = 0) -> "Profile":
        """Move this shape on the sketch from where it is now.

        ---
        api: [API-PROFILE-MOVE]
        """
        node = ir.Move(self.node, (x, y, 0))
        ox, oy, _ = self.origin
        dx, dy, _ = node.offset
        return Profile(node, (ox + dx, oy + dy, 0.0), (self,))

    def at(self, x: float = 0, y: float = 0) -> "Profile":
        """Put the origin of this shape at a position on the sketch.

        ---
        api: [API-PROFILE-AT]
        """
        target = vector((x, y, 0), "position")
        ox, oy, _ = self.origin
        node = ir.Move(self.node, (target[0] - ox, target[1] - oy, 0))
        return Profile(node, target, (self,))

    def rotate(self, angle: float) -> "Profile":
        """Rotate this shape on the sketch around its own origin.

        ---
        api: [API-PROFILE-ROTATE]
        """
        node = ir.Rotate(self.node, (0, 0, angle), self.origin)
        return Profile(node, self.origin, (self,))


class Rectangle(Profile):
    """A rectangle with its center at the origin of the sketch.

    ---
    api: [API-RECTANGLE]
    """

    def __init__(self, length: float, width: float) -> None:
        super().__init__(ir.Rectangle(length, width))


class Circle(Profile):
    """A circle with its center at the origin of the sketch.

    ---
    api: [API-CIRCLE]
    """

    def __init__(self, *, d: float | None = None, r: float | None = None) -> None:
        super().__init__(ir.Circle(diameter("circle", d, r)))
