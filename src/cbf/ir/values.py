"""Sizes, angles and points used by the nodes.

Every node takes its numbers through this module. Named parameters can later
be added here without changing the nodes.

---
architecture: [ARCH-IR-01, ARCH-ERROR-01]
"""

import math
from dataclasses import dataclass

from cbf.errors import InvalidModelError

type Length = float
type Angle = float
type Density = float
type Factor = float
type Vector = tuple[float, float, float]
type Point = tuple[float, float]


@dataclass(frozen=True)
class Source:
    """The place in a model file that made a node."""

    file: str
    line: int

    def __str__(self) -> str:
        return f"{self.file}:{self.line}"


UNKNOWN_SOURCE = Source("<unknown>", 0)


def number(value: object, name: str) -> float:
    """Return a finite number, or explain which input is wrong."""
    if isinstance(value, bool) or not isinstance(value, int | float):
        raise InvalidModelError(f"{name} must be a number, got {value!r}.")
    if not math.isfinite(value):
        raise InvalidModelError(f"{name} must be finite, got {value!r}.")
    return float(value)


def count(value: object, name: str) -> int:
    """Return how many there are, which must be at least one."""
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise InvalidModelError(
            f"{name} must be a whole number of 1 or more, got {value!r}."
        )
    return value


def size(value: object, name: str) -> Length:
    """Return a size, which must be greater than zero."""
    result = number(value, name)
    if result <= 0:
        raise InvalidModelError(f"{name} must be greater than 0, got {value!r}.")
    return result


def point(value: object, name: str) -> Point:
    """Return a point on a sketch: two finite numbers."""
    if not isinstance(value, tuple | list) or len(value) != 2:
        raise InvalidModelError(
            f"{name} must be a point, as in (10, 5), got {value!r}."
        )
    x, y = value
    return (number(x, f"{name} x"), number(y, f"{name} y"))


def vector(value: tuple[object, object, object], name: str) -> Vector:
    """Return three finite numbers."""
    x, y, z = value
    return (number(x, f"{name} x"), number(y, f"{name} y"), number(z, f"{name} z"))
