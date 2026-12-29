"""A position with a direction, and the arithmetic to combine them.

---
architecture: [ARCH-PLAN-01]
"""

import math
from dataclasses import dataclass

from cbf.ir.values import Vector

type Matrix = tuple[Vector, Vector, Vector]

_IDENTITY: Matrix = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))


@dataclass(frozen=True)
class Frame:
    """Where a shape ends up: first rotated, then moved."""

    rotation: Matrix = _IDENTITY
    origin: Vector = (0.0, 0.0, 0.0)

    @property
    def is_rotated(self) -> bool:
        """Whether the shape is turned away from the world axes."""
        return self.rotation != _IDENTITY

    def direction(self, vector: Vector) -> Vector:
        """Turn a direction of the shape into a world direction."""
        x, y, z = vector
        return _clean(tuple(a * x + b * y + c * z for a, b, c in self.rotation))

    def point(self, point: Vector) -> Vector:
        """Turn a point of the shape into a world point."""
        turned = self.direction(point)
        return _clean(tuple(a + b for a, b in zip(turned, self.origin, strict=True)))

    def inside(self, inner: "Frame") -> "Frame":
        """Return the world frame of something that has a frame inside this one."""
        rotation = _multiply(self.rotation, inner.rotation)
        return Frame(rotation, self.point(inner.origin))

    def moved(self, offset: Vector) -> "Frame":
        """Return the frame of a child that is moved inside this frame."""
        return Frame(self.rotation, self.point(offset))

    def rotated(self, angles: Vector, pivot: Vector) -> "Frame":
        """Return the frame of a child that is rotated inside this frame."""
        turn = rotation_matrix(angles)
        x, y, z = Frame(turn).direction(pivot)
        rest = (pivot[0] - x, pivot[1] - y, pivot[2] - z)
        return Frame(_multiply(self.rotation, turn), self.point(rest))

    def turned(self, angles: Vector, about: "Frame") -> "Frame":
        """Return this frame after a turn around the axes of another frame."""
        back: Matrix = tuple(zip(*about.rotation, strict=True))
        turn = _multiply(about.rotation, _multiply(rotation_matrix(angles), back))
        away = tuple(a - b for a, b in zip(self.origin, about.origin, strict=True))
        origin = Frame(turn, about.origin).point(away)
        return Frame(_multiply(turn, self.rotation), origin)


def rotation_matrix(angles: Vector) -> Matrix:
    """Return the rotation around X, then Y, then Z, in degrees."""
    (cx, sx), (cy, sy), (cz, sz) = (_cos_sin(angle) for angle in angles)
    around_x: Matrix = ((1.0, 0.0, 0.0), (0.0, cx, -sx), (0.0, sx, cx))
    around_y: Matrix = ((cy, 0.0, sy), (0.0, 1.0, 0.0), (-sy, 0.0, cy))
    around_z: Matrix = ((cz, -sz, 0.0), (sz, cz, 0.0), (0.0, 0.0, 1.0))
    return _multiply(around_z, _multiply(around_y, around_x))


def _cos_sin(angle: float) -> Vector:
    radians = math.radians(angle)
    return _clean((math.cos(radians), math.sin(radians)))


def _multiply(left: Matrix, right: Matrix) -> Matrix:
    columns = tuple(zip(*right, strict=True))
    return tuple(
        _clean(
            tuple(
                sum(a * b for a, b in zip(row, column, strict=True))
                for column in columns
            )
        )
        for row in left
    )


def _clean(values: tuple[float, ...]) -> tuple[float, ...]:
    """Remove rounding noise, so that a quarter turn gives exact numbers."""
    rounded = (round(value, 12) for value in values)
    return tuple(value + 0.0 for value in rounded)
