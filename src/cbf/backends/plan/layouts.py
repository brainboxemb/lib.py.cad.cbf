"""Calculate where the copies of a pattern are in the world.

---
architecture: [ARCH-PATTERN-01, ARCH-PLAN-01]
"""

from dataclasses import dataclass
from itertools import product

from cbf import ir
from cbf.ir import Frame
from cbf.ir.values import Vector

type Place = tuple[int, ...]
"""The number of a copy along each direction. The shape itself has only zeros."""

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

    @property
    def places(self) -> list[Place]:
        """Every place in the pattern, first the one of the shape itself."""
        return list(product(*(range(way.count) for way in self.ways)))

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
    def places(self) -> list[Place]:
        """Every place in the pattern, first the one of the shape itself."""
        return [(number,) for number in range(self.turn.count)]

    def put(self, frame: Frame, place: Place) -> Frame:
        """Return where a copy is of something with this frame."""
        (number,) = place
        return frame.turned((0.0, 0.0, number * self.turn.step), self.axis)


type Layout = Grid | Ring


def spread(layout: ir.Layout, frame: Frame) -> tuple[Frame, Layout]:
    """Return the frame of the first shape, and the layout in the world."""
    if isinstance(layout, ir.Ring):
        axis = frame.moved(layout.center).inside(_AXES[layout.axis])
        return frame, Ring(layout, axis)
    if layout.centered:
        back = [-(way.count - 1) / 2 for way in layout.ways]
        frame = frame.moved(_far([way.step for way in layout.ways], back))
    ways = (ir.Way(way.count, frame.direction(way.step)) for way in layout.ways)
    return frame, Grid(tuple(way for way in ways if way.count > 1))


def _far(steps: list[Vector], times: Place | list[float]) -> Vector:
    """Return how far that many steps are, all together."""
    x, y, z = (
        sum(step[axis] * time for step, time in zip(steps, times, strict=True))
        for axis in range(3)
    )
    return (x, y, z)
