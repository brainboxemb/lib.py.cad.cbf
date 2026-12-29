"""Calculate where the copies of a pattern are in the world.

---
architecture: [ARCH-PATTERN-01, ARCH-PLAN-01]
"""

from dataclasses import dataclass, replace
from itertools import product

from cbf import ir
from cbf.ir import Frame
from cbf.ir.values import Vector

type Place = ir.CopyPlace
"""The number of a copy along each direction. The first shape has only zeros."""

_AXES = {
    "x": Frame().rotated((0.0, 90.0, 0.0), (0.0, 0.0, 0.0)),
    "y": Frame().rotated((-90.0, 0.0, 0.0), (0.0, 0.0, 0.0)),
    "z": Frame(),
}
"""A frame of which Z points along each axis."""


@dataclass(frozen=True)
class Grid:
    """Rows and columns in the world. A direction with only one copy is left out."""

    ways: tuple[ir.Way, ...]
    skip: tuple[Place, ...] = ()
    """The places without a copy; never the first one."""

    @property
    def places(self) -> list[Place]:
        """Every place with a copy, first the one of the first shape."""
        every = product(*(range(way.count) for way in self.ways))
        return [place for place in every if place not in self.skip]

    def put(self, frame: Frame, place: Place) -> Frame:
        """Return where a copy is of something with this frame."""
        steps = [way.step for way in self.ways]
        return Frame(
            frame.rotation, Frame(origin=frame.origin).point(_far(steps, place))
        )


@dataclass(frozen=True)
class Ring:
    """Copies around the Z axis of a frame in the world."""

    turn: ir.Ring
    axis: Frame

    @property
    def skip(self) -> tuple[Place, ...]:
        """The places without a copy; never the first one."""
        return self.turn.skip

    @property
    def places(self) -> list[Place]:
        """Every place with a copy, first the one of the first shape."""
        every = [(number,) for number in range(self.turn.count)]
        return [place for place in every if place not in self.skip]

    def put(self, frame: Frame, place: Place) -> Frame:
        """Return where a copy is of something with this frame."""
        (number,) = place
        return frame.turned((0.0, 0.0, number * self.turn.step), self.axis)


type Layout = Grid | Ring


def spread(layout: ir.Layout, frame: Frame) -> list[tuple[Frame, Layout]]:
    """Return the frame of the first shape, and the layout in the world.

    A CAD program cannot leave out the first place, because it copies what is there. So
    a layout begins at a place that is not left out. When a grid has no corner for that,
    every row becomes a layout of its own.

    ---
    architecture: [ARCH-PATTERN-01]
    """
    if isinstance(layout, ir.Ring):
        axis = frame.moved(layout.center).inside(_AXES[layout.axis])
        return [_begin_ring(Ring(layout, axis), frame)]
    ways = [ir.Way(way.count, frame.direction(way.step)) for way in layout.ways]
    if layout.centered:
        back = [-(way.count - 1) / 2 for way in layout.ways]
        frame = frame.moved(_far([way.step for way in layout.ways], back))
    return _begin_grid(ways, Grid(tuple(ways), layout.skip).places, frame)


def _begin_ring(ring: Ring, frame: Frame) -> tuple[Frame, Ring]:
    """Turn the first shape to the first place that has a copy."""
    turn = ring.turn
    if not turn.skip:
        return frame, ring
    there = [number for (number,) in ring.places]
    first, last = there[0], there[-1]
    if turn.is_full:
        count, angle = turn.count, turn.angle
    else:
        count = last - first + 1
        angle = turn.step * max(count - 1, 1)
    rest = {(number - first) % turn.count for number in there}
    skip = tuple((number,) for number in range(count) if number not in rest)
    begun = Ring(replace(turn, count=count, angle=angle, skip=skip), ring.axis)
    return ring.put(frame, (first,)), begun


def _begin_grid(
    ways: list[ir.Way], there: list[Place], frame: Frame
) -> list[tuple[Frame, Layout]]:
    """Begin in a corner that has a copy, without the empty rows at the outside."""
    ends = [(min(numbers), max(numbers)) for numbers in zip(*there, strict=True)]
    corner = next((place for place in product(*ends) if place in there), None)
    if corner is None:
        rows = [
            [place for place in there if place[0] == number]
            for number in sorted({place[0] for place in there})
        ]
        return [piece for row in rows for piece in _begin_grid(ways, row, frame)]
    kept, begun = [], []
    for axis, (way, (low, high)) in enumerate(zip(ways, ends, strict=True)):
        if low < high:
            x, y, z = way.step
            is_back = corner[axis] == high
            step = (0.0 - x, 0.0 - y, 0.0 - z) if is_back else way.step
            kept.append(axis)
            begun.append(ir.Way(high - low + 1, step))
    numbers = {tuple(abs(place[a] - corner[a]) for a in kept) for place in there}
    every = product(*(range(way.count) for way in begun))
    skip = tuple(place for place in every if place not in numbers)
    return [(Grid(tuple(ways)).put(frame, corner), Grid(tuple(begun), skip))]


def _far(steps: list[Vector], times: Place | list[float]) -> Vector:
    """Return how far that many steps are, all together."""
    x, y, z = (
        sum(step[axis] * time for step, time in zip(steps, times, strict=True))
        for axis in range(3)
    )
    return (x, y, z)
