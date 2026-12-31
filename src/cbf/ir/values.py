"""Sizes, angles and points used by the nodes.

Every node takes its numbers through this module. A number can follow from the
parameters of a model. Then it stays a number here, and remembers its formula.

---
architecture: [ARCH-IR-01, ARCH-ERROR-01, ARCH-PARAMETER-01]
"""

import math
from dataclasses import dataclass

from cbf.errors import InvalidModelError
from cbf.ir.linked import (
    Calculation,
    as_angle,
    as_count,
    as_length,
    as_ratio,
    is_number,
    value_of,
)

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


def number(value: object, name: str) -> Length:
    """Return a finite length or coordinate, or explain which input is wrong."""
    checked = _finite(value, name)
    if isinstance(checked, Calculation):
        return as_length(checked, name)
    return float(checked)


def angle(value: object, name: str) -> Angle:
    """Return a finite angle in degrees."""
    checked = _finite(value, name)
    if isinstance(checked, Calculation):
        return as_angle(checked, name)
    return float(checked)


def share(value: object, name: str) -> Factor:
    """Return a part of something, such as 0.005 of a size. It can be less than zero."""
    checked = _finite(value, name)
    return as_ratio(checked, name) if isinstance(checked, Calculation) else checked


def ratio(value: object, name: str) -> Factor:
    """Return how many times something is, which must be greater than zero."""
    checked = share(value, name)
    if checked <= 0:
        raise InvalidModelError(f"{name} must be greater than 0, got {value!r}.")
    return checked


def fixed(value: object, name: str) -> float:
    """Return a finite number that no parameter can change.

    ---
    rules: [PARAMETER-06]
    """
    checked = _finite(value, name)
    if isinstance(checked, Calculation):
        raise InvalidModelError(
            f"{name} cannot follow a parameter. Use cadmath.value(...) for the number "
            "that the parameter has now."
        )
    return float(checked)


def _finite(value: object, name: str) -> object:
    if not is_number(value):
        raise InvalidModelError(f"{name} must be a number, got {value!r}.")
    if not math.isfinite(value_of(value)):
        raise InvalidModelError(f"{name} must be finite, got {value!r}.")
    return value


def count(value: object, name: str) -> int:
    """Return how many there are, which must be at least one."""
    if isinstance(value, Calculation):
        value = as_count(value, name)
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
