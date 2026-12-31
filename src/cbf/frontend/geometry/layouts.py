"""Where the copies of a pattern are. A layout does not know which shape it repeats.

---
architecture: [ARCH-PATTERN-01]
complexity: medium
reason: Every layout stands beside the checks of what an author gives.
"""

import math
from collections.abc import Sequence
from dataclasses import replace

from cbf import ir
from cbf.errors import InvalidModelError
from cbf.frontend.geometry.axis import Axis
from cbf.ir.closeness import ROUNDING
from cbf.ir.linked import size_of, value_of, whole
from cbf.ir.values import Vector, number, vector
from cbf.ir.values import angle as checked_angle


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
        count: int | None = None,
        *,
        x: float = 0,
        y: float = 0,
        z: float = 0,
        within: float | None = None,
        centered: bool = False,
        skip: Sequence[int] = (),
    ) -> None:
        step = vector((x, y, z), "step")
        if not any(step):
            raise InvalidModelError(
                "Linear needs a step along x, y or z, as in Linear(4, x=20)."
            )
        if (count is None) == (within is None):
            raise InvalidModelError("Give Linear either a count or within, not both.")
        if count is None:
            count = _fitting(size_of(step), within)
        way = ir.Way(count, step)
        super().__init__(ir.Grid((way,), centered, _left_out(skip, way.count)))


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
        skip: Sequence[tuple[int, int]] = (),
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
        ways = (ir.Way(first, steps[0]), ir.Way(second, steps[1]))
        super().__init__(
            ir.Grid(ways, centered, _left_out(skip, *(way.count for way in ways)))
        )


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
        skip: Sequence[int] = (),
    ) -> None:
        if not isinstance(axis, Axis):
            raise InvalidModelError(
                f"axis must be an Axis, such as {Axis.Z}, got {axis!r}."
            )
        turn = checked_angle(angle, "angle")
        if not 0 < abs(turn) <= 360:
            raise InvalidModelError(
                f"angle must be at most a full turn of 360, and not 0, got {angle!r}."
            )
        place = _center(center)
        ring = ir.Ring(count, turn, axis.value.lower(), place)
        super().__init__(replace(ring, skip=_left_out(skip, ring.count)))


def _fitting(step: float, within: object) -> int:
    """Return how many fit when the last one is at most this far from the first."""
    length = number(within, "within")
    if length < 0:
        raise InvalidModelError(f"Nothing fits within {within!r}.")
    # A length of 0.3 holds three steps of 0.1, although a computer says 2.99...
    steps = length / step + ROUNDING
    return whole("floor", math.floor(value_of(steps)), steps) + 1


def _left_out(skip: object, *counts: int) -> tuple[ir.CopyPlace, ...]:
    """Return the places to leave out, or explain which one is wrong."""
    if not isinstance(skip, list | tuple):
        raise InvalidModelError(f"skip must be a list of places, got {skip!r}.")
    places = [_place(item, counts) for item in skip]
    for item, place in zip(skip, places, strict=True):
        if places.count(place) > 1:
            raise InvalidModelError(f"skip has the place {item!r} more than once.")
    if len(places) == math.prod(counts):
        raise InvalidModelError("skip leaves nothing of this pattern.")
    return tuple(sorted(places))


def _place(item: object, counts: tuple[int, ...]) -> ir.CopyPlace:
    """Read one place: a number, or a number for each direction."""
    place = (item,) if len(counts) == 1 else item
    if (
        not isinstance(place, tuple | list)
        or len(place) != len(counts)
        or not all(type(one) is int for one in place)
    ):
        example = "2" if len(counts) == 1 else "(4, 3)"
        raise InvalidModelError(f"A place in skip is like {example}, got {item!r}.")
    if not all(0 <= one < count for one, count in zip(place, counts, strict=True)):
        last = ", ".join(str(count - 1) for count in counts)
        last = last if len(counts) == 1 else f"({last})"
        raise InvalidModelError(
            f"skip has the place {item!r}, but the last one is {last}. The first is 0."
        )
    return tuple(place)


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
