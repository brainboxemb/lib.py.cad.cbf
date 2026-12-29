"""A free outline of lines and arcs.

---
api: [API-OUTLINE]
architecture: [ARCH-SKETCH-01]
complexity: medium
reason: Every kind of segment has a method of its own, with its own explanation.
"""

import math
from typing import Self

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.sketch.profile import Profile
from cbf.ir import Point
from cbf.ir.values import number, point, size

_SAME_PLACE = 1e-9
"""Steps such as 0.1 + 0.2 do not come back at exactly the same number."""


class Outline(Profile):
    """The area inside lines and arcs, drawn one after the other.

    Every step draws one segment, from where the outline is now. close goes back to the
    start and makes it a shape.

    ---
    api: [API-OUTLINE]
    rules: [OUTLINE-01, OUTLINE-02, OUTLINE-03]
    """

    def __init__(self, x: float, y: float) -> None:
        self._start = self._here = point((x, y), "start")
        self._segments: list[ir.Segment] = []
        self._shape: ir.Node | None = None
        super().__init__(None)

    @property
    def node(self) -> ir.Node:
        """The shape in the model; there is none until the outline is closed."""
        if self._shape is None:
            raise InvalidModelError(
                f"{self._line}: This outline is still open. End it with close()."
            )
        return self._shape

    @node.setter
    def node(self, node: ir.Node | None) -> None:
        self._shape = node

    def right(
        self, distance: float, *, radius: float | None = None, name: str | None = None
    ) -> Self:
        """Draw a line to the right.

        ---
        api: [API-OUTLINE-RIGHT]
        """
        return self.line_by(size(distance, "distance"), 0, radius=radius, name=name)

    def left(
        self, distance: float, *, radius: float | None = None, name: str | None = None
    ) -> Self:
        """Draw a line to the left.

        ---
        api: [API-OUTLINE-LEFT]
        """
        return self.line_by(-size(distance, "distance"), 0, radius=radius, name=name)

    def up(
        self, distance: float, *, radius: float | None = None, name: str | None = None
    ) -> Self:
        """Draw a line up.

        ---
        api: [API-OUTLINE-UP]
        """
        return self.line_by(0, size(distance, "distance"), radius=radius, name=name)

    def down(
        self, distance: float, *, radius: float | None = None, name: str | None = None
    ) -> Self:
        """Draw a line down.

        ---
        api: [API-OUTLINE-DOWN]
        """
        return self.line_by(0, -size(distance, "distance"), radius=radius, name=name)

    def line_by(
        self,
        x: float,
        y: float,
        *,
        radius: float | None = None,
        name: str | None = None,
    ) -> Self:
        """Draw a line to a point that is this far from here.

        ---
        api: [API-OUTLINE-LINE-BY]
        """
        here_x, here_y = self._here
        end = (here_x + number(x, "x"), here_y + number(y, "y"))
        return self._draw(ir.Segment(end, None, radius, name))

    def line_to(
        self,
        x: float,
        y: float,
        *,
        radius: float | None = None,
        name: str | None = None,
    ) -> Self:
        """Draw a line to a point on the sketch.

        ---
        api: [API-OUTLINE-LINE-TO]
        """
        return self._draw(ir.Segment((x, y), None, radius, name))

    def arc_to(
        self,
        x: float,
        y: float,
        *,
        through: Point,
        radius: float | None = None,
        name: str | None = None,
    ) -> Self:
        """Draw an arc to a point on the sketch, through another point.

        ---
        api: [API-OUTLINE-ARC-TO]
        """
        return self._draw(ir.Segment((x, y), through, radius, name))

    def close(self, *, radius: float | None = None, name: str | None = None) -> Self:
        """Draw the last line, back to the start, and finish the outline.

        ---
        api: [API-OUTLINE-CLOSE]
        """
        self._refuse_when_closed()
        if self._segments and math.dist(self._here, self._start) < _SAME_PLACE:
            if radius is not None or name is not None:
                raise InvalidModelError(
                    "The outline is already back at its start, so close draws no line. "
                    "Give the radius or the name to the last segment."
                )
            last = self._segments[-1]
            self._segments[-1] = ir.Segment(
                self._start, last.through, last.radius, last.name
            )
        else:
            self._draw(ir.Segment(self._start, None, radius, name))
        has_arc = any(segment.through for segment in self._segments)
        if len(self._segments) < (2 if has_arc else 3):
            raise InvalidModelError(
                "This outline has no area. Draw at least two lines before close, or "
                "one arc."
            )
        self.node = ir.Outline(tuple(self._segments), source=self._line)
        return self

    def _draw(self, segment: ir.Segment) -> Self:
        self._refuse_when_closed()
        if math.dist(self._here, segment.end) < _SAME_PLACE:
            raise InvalidModelError("This segment ends where it starts.")
        self._segments.append(segment)
        self._here = segment.end
        return self

    def _refuse_when_closed(self) -> None:
        if self._shape is not None:
            raise InvalidModelError("This outline is closed; start a new one.")
