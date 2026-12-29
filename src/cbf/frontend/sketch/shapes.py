"""The 2D shapes that you describe with only a few sizes.

---
architecture: [ARCH-SKETCH-01]
"""

from cbf import ir
from cbf.frontend.sizes import diameter
from cbf.frontend.sketch.profile import Profile
from cbf.frontend.source import model_line


class Rectangle(Profile):
    """A rectangle with its center at the origin of the sketch.

    ---
    api: [API-RECTANGLE]
    """

    def __init__(
        self, length: float, width: float, *, radius: float | None = None
    ) -> None:
        super().__init__(ir.Rectangle(length, width, radius, source=model_line()))


class Circle(Profile):
    """A circle with its center at the origin of the sketch.

    ---
    api: [API-CIRCLE]
    """

    def __init__(self, *, d: float | None = None, r: float | None = None) -> None:
        super().__init__(ir.Circle(diameter("circle", d, r), source=model_line()))


class Slot(Profile):
    """A slot along the x of the sketch, with its center at the origin.

    ---
    api: [API-SLOT]
    """

    def __init__(self, length: float, width: float) -> None:
        super().__init__(ir.Slot(length, width, source=model_line()))


class Ellipse(Profile):
    """An ellipse with its center at the origin of the sketch.

    ---
    api: [API-ELLIPSE]
    """

    def __init__(self, length: float, width: float) -> None:
        super().__init__(ir.Ellipse(length, width, source=model_line()))


class RegularPolygon(Profile):
    """A shape with equal sides and its center at the origin of the sketch.

    ---
    api: [API-POLYGON]
    """

    def __init__(self, sides: int, *, across_flats: float) -> None:
        super().__init__(ir.RegularPolygon(sides, across_flats, source=model_line()))
