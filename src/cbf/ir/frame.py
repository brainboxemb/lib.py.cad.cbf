"""A position with a direction, and the arithmetic to combine them.

---
architecture: [ARCH-PLAN-01]
complexity: medium
reason: All arithmetic with positions is in one place.
"""

import math
from dataclasses import dataclass
from typing import Literal

from cbf.ir.values import Vector

type Matrix = tuple[Vector, Vector, Vector]

_IDENTITY: Matrix = ((1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))

_SAME = 1e-9
"""Two directions that differ less than this are the same."""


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

    def seen_from(self, other: "Frame") -> "Frame":
        """Return this frame inside another one; the opposite of `inside`."""
        back = Frame(tuple(zip(*other.rotation, strict=True)))
        away = tuple(a - b for a, b in zip(self.origin, other.origin, strict=True))
        return Frame(_multiply(back.rotation, self.rotation), back.point(away))

    def is_parallel(self, other: "Frame") -> bool:
        """Tell whether the X and Y of two frames lie in planes that never meet."""
        x, y, _ = self.seen_from(other).direction((0.0, 0.0, 1.0))
        return max(abs(x), abs(y)) < _SAME

    def moved(self, offset: Vector) -> "Frame":
        """Return the frame of a child that is moved inside this frame."""
        return Frame(self.rotation, self.point(offset))

    def rotated(self, angles: Vector, pivot: Vector) -> "Frame":
        """Return the frame of a child that is rotated inside this frame."""
        turn = rotation_matrix(angles)
        x, y, z = Frame(turn).direction(pivot)
        rest = (pivot[0] - x, pivot[1] - y, pivot[2] - z)
        return Frame(_multiply(self.rotation, turn), self.point(rest))

    def mirrored(self, plane: "Frame") -> "Frame":
        """Return the frame of a child that is mirrored inside this frame.

        The mirror lies on the X and Y of the plane. The result is no real position: a
        program cannot turn a shape into its image. It tells where every point goes.
        """
        nx, ny, nz = plane.direction((0.0, 0.0, 1.0))
        flip: Matrix = (
            (1 - 2 * nx * nx, -2 * nx * ny, -2 * nx * nz),
            (-2 * ny * nx, 1 - 2 * ny * ny, -2 * ny * nz),
            (-2 * nz * nx, -2 * nz * ny, 1 - 2 * nz * nz),
        )
        x, y, z = plane.origin
        far = 2 * (nx * x + ny * y + nz * z)
        return self.inside(
            Frame(_multiply(flip, _IDENTITY), (far * nx, far * ny, far * nz))
        )

    @property
    def is_mirrored(self) -> bool:
        """Whether this is where a mirror image is, and not a real position."""
        (a, b, c), (d, e, f), (g, h, i) = self.rotation
        return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g) < 0

    def stretched(self, factors: Vector, about: Vector) -> "Frame":
        """Return where a plane on this frame is after everything was scaled.

        X stays in the plane, and Z stays square to it.
        """
        origin = tuple(
            fixed + (here - fixed) * factor
            for here, fixed, factor in zip(self.origin, about, factors, strict=True)
        )
        if len(set(factors)) == 1:
            return Frame(self.rotation, _clean(origin))
        x, y, z = (self.direction(axis) for axis in _IDENTITY)
        along = _unit(tuple(a * b for a, b in zip(x, factors, strict=True)))
        up = _unit(tuple(a / b for a, b in zip(z, factors, strict=True)))
        (a, b, c), (d, e, f) = up, along
        side = (b * f - c * e, c * d - a * f, a * e - b * d)
        if self.is_mirrored:
            side = tuple(-number for number in side)
        columns = (along, side, up)
        rows = (_clean(row) for row in zip(*columns, strict=True))
        return Frame(tuple(rows), _clean(origin))

    def flipped(self, axis: Literal["x", "y"]) -> "Frame":
        """Let X or Y point the other way. A frame of an image is a real one then."""
        sign = (-1.0, 1.0, 1.0) if axis == "x" else (1.0, -1.0, 1.0)
        rows = (
            tuple(a * b for a, b in zip(row, sign, strict=True))
            for row in self.rotation
        )
        return Frame(tuple(_clean(row) for row in rows), self.origin)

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


def _unit(vector: Vector) -> Vector:
    length = math.hypot(*vector)
    return tuple(number / length for number in vector)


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
