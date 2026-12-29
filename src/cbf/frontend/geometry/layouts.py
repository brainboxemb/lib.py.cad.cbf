"""Where the copies of a pattern are. A layout does not know which shape it repeats.

---
architecture: [ARCH-PATTERN-01]
"""

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry.axis import Axis
from cbf.ir.values import Vector, number, vector


class Layout:
    """The places of a pattern, which any number of shapes can use."""

    def __init__(self, places: ir.Layout) -> None:
        self.places = places


class Linear(Layout):
    """Copies in a row, each one step further.

    ---
    api: [API-LINEAR]
    """

    def __init__(
        self,
        count: int,
        *,
        x: float = 0,
        y: float = 0,
        z: float = 0,
        centered: bool = False,
    ) -> None:
        step = vector((x, y, z), "step")
        if not any(step):
            raise InvalidModelError(
                "Linear needs a step along x, y or z, as in Linear(4, x=20)."
            )
        super().__init__(ir.Grid((ir.Way(count, step),), centered))


class Rectangular(Layout):
    """Copies in rows and columns.

    ---
    api: [API-RECTANGULAR]
    """

    def __init__(
        self,
        first: int,
        second: int,
        *,
        x: float = 0,
        y: float = 0,
        z: float = 0,
        centered: bool = False,
    ) -> None:
        dx, dy, dz = vector((x, y, z), "step")
        steps = [
            step
            for step in ((dx, 0.0, 0.0), (0.0, dy, 0.0), (0.0, 0.0, dz))
            if any(step)
        ]
        if len(steps) != 2:
            raise InvalidModelError(
                "Rectangular needs a step along two of x, y and z, as in "
                "Rectangular(3, 2, x=30, y=40)."
            )
        ways = zip((first, second), steps, strict=True)
        super().__init__(ir.Grid(tuple(ir.Way(*way) for way in ways), centered))


class Circular(Layout):
    """Copies around an axis, which turn along.

    ---
    api: [API-CIRCULAR]
    """

    def __init__(
        self,
        count: int,
        *,
        angle: float = 360,
        axis: Axis = Axis.Z,
        center: tuple[float, ...] = (0, 0),
    ) -> None:
        if not isinstance(axis, Axis):
            raise InvalidModelError(
                f"axis must be an Axis, such as {Axis.Z}, got {axis!r}."
            )
        if not 0 < abs(number(angle, "angle")) <= 360:
            raise InvalidModelError(
                f"angle must be at most a full turn of 360, and not 0, got {angle!r}."
            )
        place = _center(center)
        super().__init__(ir.Ring(count, angle, axis.value.lower(), place))


def places_of(layout: object) -> ir.Layout:
    """Return the places of a layout, or explain what pattern needs."""
    if not isinstance(layout, Layout):
        raise InvalidModelError(
            f"pattern needs a layout, as in pattern(Linear(4, x=20)), got {layout!r}."
        )
    return layout.places


def _center(value: object) -> Vector:
    if not isinstance(value, tuple | list) or len(value) not in (2, 3):
        raise InvalidModelError(
            f"center must be a point, as in (10, 5) or (0, 0, 20), got {value!r}."
        )
    x, y, z = (*value, 0) if len(value) == 2 else value
    return vector((x, y, z), "center")
